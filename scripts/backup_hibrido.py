#!/usr/bin/env python3
"""
Backup híbrido: B2 (primário, automatizável) + TeraBox (secundário, manual/local).

Conteúdo de cada snapshot (backups/<timestamp-UTC>/):
  codigo.tar.gz     código do projeto (sem .git/node_modules/backups/dist)
  assets.tar.gz     assets/ (se existir)
  repo.bundle       repositório Git completo (git bundle --all)
  <db>.sql          export do D1 (se --d1/D1_DATABASE informado — então é obrigatório)
  CHECKSUMS.sha256  SHA-256 relativo de cada arquivo (usado pelo restore drill)

Segurança: antes de enviar, consulta a API nativa do B2 e FALHA se a chave tiver
permissões destrutivas (deleteFiles, deleteBuckets, writeKeys, deleteKeys,
bypassGovernance), se não for restrita a um bucket, ou se o bucket divergir.

Uso: python3 scripts/backup_hibrido.py <projeto> [--bucket B] [--d1 NOME]
         [--r2-midia BUCKET] [--terabox] [--dry-run]
Variáveis: BACKUP_BUCKET, D1_DATABASE, B2_KEY_ID/B2_APP_KEY (senão lê do rclone),
           RCLONE_TERABOX_BIN (padrão rclone-extra), TERABOX_RCLONE_CONF.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

B2_AUTH_URL = 'https://api.backblazeb2.com/b2api/v3/b2_authorize_account'
FORBIDDEN_CAPABILITIES = frozenset({
    'deleteFiles', 'deleteBuckets', 'writeKeys', 'deleteKeys', 'bypassGovernance',
})
REQUIRED_CAPABILITIES = frozenset({'listFiles', 'readFiles', 'writeFiles'})
TAR_EXCLUDES = ('.git', 'node_modules', 'backups', 'dist', '__pycache__')
D1_CONFIG = 'worker/wrangler.toml'
CHECKSUM_FILE = 'CHECKSUMS.sha256'

Runner = Callable[..., subprocess.CompletedProcess]


class BackupError(Exception):
    """Erro fatal de backup, com mensagem segura (sem segredos)."""


def utc_timestamp(now: datetime | None = None) -> str:
    return (now or datetime.now(timezone.utc)).strftime('%Y%m%d-%H%M%S')


def run(cmd: list[str], check: bool = True, env: dict | None = None) -> subprocess.CompletedProcess:
    """Executa um comando capturando saída. Nunca imprime variáveis de ambiente."""
    print(f"$ {' '.join(cmd)}")
    try:
        return subprocess.run(cmd, check=check, capture_output=True, text=True, env=env)
    except FileNotFoundError as exc:
        raise BackupError(f"comando não encontrado: {cmd[0]}") from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or '').strip()[-500:]
        raise BackupError(f"falha em '{cmd[0]} {cmd[1] if len(cmd) > 1 else ''}': {detail}") from exc


# ---------------------------------------------------------------- chave B2 ----
def get_b2_credentials(runner: Runner = run) -> tuple[str, str]:
    """Credenciais B2 de B2_KEY_ID/B2_APP_KEY ou do remote 'b2' do rclone."""
    key_id, app_key = os.environ.get('B2_KEY_ID'), os.environ.get('B2_APP_KEY')
    if key_id and app_key:
        return key_id, app_key
    result = runner(['rclone', 'config', 'dump'])
    try:
        remote = json.loads(result.stdout).get('b2', {})
    except (json.JSONDecodeError, AttributeError) as exc:
        raise BackupError("não foi possível ler a configuração do rclone") from exc
    key_id, app_key = remote.get('account'), remote.get('key')
    if not key_id or not app_key:
        raise BackupError("remote 'b2' ausente/incompleto no rclone (rode rclone config)")
    return key_id, app_key


def fetch_b2_key_info(key_id: str, app_key: str, opener=urllib.request.urlopen) -> dict:
    """Chama b2_authorize_account (v3) e devolve apiInfo.storageApi."""
    token = base64.b64encode(f"{key_id}:{app_key}".encode()).decode()
    request = urllib.request.Request(B2_AUTH_URL, headers={'Authorization': f"Basic {token}"})
    try:
        with opener(request, timeout=20) as response:
            payload = json.load(response)
        return payload['apiInfo']['storageApi']
    except urllib.error.HTTPError as exc:
        raise BackupError(f"B2 recusou a chave (HTTP {exc.code}).") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise BackupError("não foi possível contatar a API do B2.") from exc
    except (KeyError, TypeError, json.JSONDecodeError) as exc:
        raise BackupError("resposta inesperada da API do B2.") from exc


def assert_key_is_safe(storage_api: dict, bucket: str) -> None:
    """Levanta BackupError se a chave for perigosa ou insuficiente."""
    capabilities = set(storage_api.get('capabilities') or [])
    forbidden = sorted(capabilities & FORBIDDEN_CAPABILITIES)
    if forbidden:
        raise BackupError(
            f"chave B2 com permissões perigosas: {', '.join(forbidden)}. "
            "Crie outra chave Read and Write restrita ao bucket."
        )
    missing = sorted(REQUIRED_CAPABILITIES - capabilities)
    if missing:
        raise BackupError(f"chave B2 sem permissões necessárias: {', '.join(missing)}")
    key_bucket = storage_api.get('bucketName')
    if not key_bucket:
        raise BackupError("chave B2 não é restrita a um bucket (restrinja ao bucket de backup).")
    if key_bucket != bucket:
        raise BackupError(f"chave B2 restrita ao bucket '{key_bucket}', esperado '{bucket}'.")


# ---------------------------------------------------------------- artefatos ---
def make_tar(archive: Path, source: Path, only: str | None = None) -> None:
    cmd = ['tar', '-czf', str(archive)]
    if only is None:
        cmd += [f"--exclude={name}" for name in TAR_EXCLUDES]
    cmd += ['-C', str(source), only or '.']
    run(cmd)


def make_git_bundle(source: Path, backup_dir: Path, runner: Runner = run) -> bool:
    """Cria repo.bundle; retorna False se não houver .git."""
    if not (source / '.git').exists():
        print("AVISO: sem .git; repo.bundle não gerado.", file=sys.stderr)
        return False
    shallow = runner(['git', '-C', str(source), 'rev-parse', '--is-shallow-repository'])
    if shallow.stdout.strip() == 'true':
        raise BackupError("clone raso (shallow): use fetch-depth: 0 no checkout.")
    runner(['git', '-C', str(source), 'bundle', 'create', str(backup_dir / 'repo.bundle'), '--all'])
    return True


def export_d1(database: str, backup_dir: Path, source: Path, runner: Runner = run) -> None:
    config = source / D1_CONFIG
    cmd = ['npx', 'wrangler', 'd1', 'export', database, '--remote',
           f"--output={backup_dir / (database + '.sql')}"]
    if config.is_file():
        cmd += ['--config', str(config)]
    runner(cmd)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def write_checksums(backup_dir: Path) -> int:
    """Escreve CHECKSUMS.sha256 com caminhos relativos; retorna nº de arquivos."""
    lines = []
    for path in sorted(p for p in backup_dir.rglob('*') if p.is_file() and p.name != CHECKSUM_FILE):
        lines.append(f"{sha256_file(path)}  {path.relative_to(backup_dir).as_posix()}")
    (backup_dir / CHECKSUM_FILE).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return len(lines)


# ---------------------------------------------------------------- envio -------
def upload_and_verify(backup_dir: Path, remote: str, rclone: str = 'rclone',
                      conf: str | None = None, runner: Runner = run) -> None:
    base = [rclone] + (['--config', conf] if conf else [])
    runner(base + ['copy', str(backup_dir), remote])
    runner(base + ['check', str(backup_dir), remote])  # confere hashes/tamanhos


def create_backup(
    projeto: str,
    source: Path,
    bucket: str,
    d1: str | None = None,
    r2_midia: str | None = None,
    terabox: bool = False,
    dry_run: bool = False,
    runner: Runner = run,
    now: datetime | None = None,
) -> Path:
    """Fluxo completo. Retorna a pasta local do snapshot."""
    if not projeto or any(c in projeto for c in '/\\ '):
        raise BackupError("nome de projeto inválido.")
    source = Path(source)
    stamp = utc_timestamp(now)
    backup_dir = source / 'backups' / stamp

    if not dry_run:
        key_id, app_key = get_b2_credentials(runner)
        assert_key_is_safe(fetch_b2_key_info(key_id, app_key), bucket)
        runner(['rclone', 'lsd', f"b2:{bucket}"])
        print(f"OK: chave B2 segura e bucket acessível ({bucket}).")

    backup_dir.mkdir(parents=True, exist_ok=False)
    if d1:
        export_d1(d1, backup_dir, source, runner)
    if (source / 'assets').is_dir():
        make_tar(backup_dir / 'assets.tar.gz', source, only='assets')
    make_tar(backup_dir / 'codigo.tar.gz', source)
    make_git_bundle(source, backup_dir, runner)
    total = write_checksums(backup_dir)
    print(f"OK: snapshot local com {total} arquivos em {backup_dir}")

    if dry_run:
        print("DRY-RUN: nada foi enviado.")
        return backup_dir

    upload_and_verify(backup_dir, f"b2:{bucket}/{stamp}", runner=runner)
    print(f"B2 OK: b2:{bucket}/{stamp}")
    if r2_midia:
        runner(['rclone', 'copy', f"r2:{r2_midia}", f"b2:{bucket}/{stamp}/midia"])
        print(f"B2 OK (mídia R2): b2:{bucket}/{stamp}/midia")
    if terabox:
        try:
            upload_and_verify(
                backup_dir, f"terabox:{bucket}/{stamp}",
                rclone=os.environ.get('RCLONE_TERABOX_BIN', 'rclone-extra'),
                conf=os.environ.get('TERABOX_RCLONE_CONF'), runner=runner,
            )
            print(f"TeraBox OK: terabox:{bucket}/{stamp}")
        except BackupError as exc:
            print(f"AVISO: TeraBox falhou (cookie expirado?). B2 continua válido. {exc}",
                  file=sys.stderr)
    return backup_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Backup híbrido B2 + TeraBox')
    parser.add_argument('projeto')
    parser.add_argument('--bucket', default=os.environ.get('BACKUP_BUCKET') or None)
    parser.add_argument('--d1', default=os.environ.get('D1_DATABASE') or None)
    parser.add_argument('--r2-midia', default=None)
    parser.add_argument('--terabox', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)

    bucket = args.bucket or f"{args.projeto}-backups"
    try:
        create_backup(args.projeto, Path.cwd(), bucket, args.d1, args.r2_midia,
                      args.terabox, args.dry_run)
    except BackupError as exc:
        print(f"ERRO CRÍTICO: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
