#!/usr/bin/env python3
"""
Restore drill: baixa um snapshot do B2, verifica integridade e extrai em área
temporária. Nunca toca em produção nem sobrescreve arquivos do projeto.

PASS exige: CHECKSUMS.sha256 presente e todos os hashes conferindo; arquivos
.tar.gz legíveis e extraíveis (com filtro seguro contra path traversal);
repo.bundle válido (git bundle verify) quando existir; .sql não vazio.
A comparação com o assets/ atual é apenas informativa (o site muda depois do
backup, então diferenças são normais).

Uso:
  python3 scripts/restore_drill.py <projeto> [timestamp] [--bucket B] [--remote b2]
  python3 scripts/restore_drill.py --local <pasta-do-snapshot>
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from backup_hibrido import CHECKSUM_FILE, BackupError, run, sha256_file


def verify_checksums(snapshot: Path) -> list[str]:
    """Retorna a lista de problemas (vazia = íntegro)."""
    manifest = snapshot / CHECKSUM_FILE
    if not manifest.is_file():
        return [f"{CHECKSUM_FILE} ausente"]
    problems: list[str] = []
    entries = 0
    for line in manifest.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        expected, _, name = line.partition('  ')
        if not name or '..' in Path(name).parts or Path(name).is_absolute():
            problems.append(f"entrada inválida no manifesto: {line!r}")
            continue
        entries += 1
        path = snapshot / name
        if not path.is_file():
            problems.append(f"arquivo ausente: {name}")
        elif sha256_file(path) != expected:
            problems.append(f"hash divergente: {name}")
    if entries == 0:
        problems.append("manifesto vazio")
    return problems


def extract_archives(snapshot: Path, target: Path) -> dict[str, int]:
    """Extrai cada .tar.gz em target/<nome>; retorna nº de arquivos por pacote."""
    counts: dict[str, int] = {}
    for archive in sorted(snapshot.glob('*.tar.gz')):
        dest = target / archive.name.removesuffix('.tar.gz')
        dest.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive) as tar:
            tar.extractall(dest, filter='data')  # bloqueia traversal/links perigosos
        counts[archive.name] = sum(1 for p in dest.rglob('*') if p.is_file())
    return counts


def verify_extras(snapshot: Path) -> list[str]:
    problems: list[str] = []
    bundle = snapshot / 'repo.bundle'
    if bundle.is_file():
        result = subprocess.run(['git', 'bundle', 'verify', str(bundle)],
                                capture_output=True, text=True)
        if result.returncode != 0:
            problems.append("repo.bundle inválido")
    for sql in snapshot.glob('*.sql'):
        if sql.stat().st_size == 0:
            problems.append(f"{sql.name} vazio")
    return problems


def drill(snapshot: Path, live_assets: Path | None = None) -> tuple[bool, list[str]]:
    """Executa o drill sobre uma pasta local de snapshot. Retorna (pass, mensagens)."""
    messages: list[str] = []
    problems = verify_checksums(snapshot)
    problems += verify_extras(snapshot)
    if not problems:
        with tempfile.TemporaryDirectory(prefix='drill-') as tmp:
            try:
                counts = extract_archives(snapshot, Path(tmp))
            except (tarfile.TarError, OSError) as exc:
                problems.append(f"falha ao extrair: {exc}")
                counts = {}
            if not counts:
                problems.append("nenhum .tar.gz encontrado/extraído")
            for name, count in counts.items():
                messages.append(f"{name}: {count} arquivos extraídos")
                if count == 0:
                    problems.append(f"{name} está vazio")
            if live_assets and live_assets.is_dir() and 'assets.tar.gz' in counts:
                live = sum(1 for p in live_assets.rglob('*') if p.is_file())
                if live != counts['assets.tar.gz']:
                    messages.append(
                        f"AVISO (informativo): assets/ atual tem {live} arquivos; "
                        f"snapshot tem {counts['assets.tar.gz']}."
                    )
    return (not problems), messages + problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Restore drill')
    parser.add_argument('projeto', nargs='?')
    parser.add_argument('timestamp', nargs='?')
    parser.add_argument('--bucket')
    parser.add_argument('--remote', default='b2')
    parser.add_argument('--local', help='pasta de um snapshot já baixado')
    args = parser.parse_args(argv)

    try:
        if args.local:
            ok, messages = drill(Path(args.local), Path('assets'))
        else:
            if not args.projeto:
                parser.error('informe <projeto> ou --local')
            bucket = args.bucket or f"{args.projeto}-backups"
            if not args.timestamp:
                print("Backups disponíveis:")
                print(run(['rclone', 'lsf', f"{args.remote}:{bucket}/"]).stdout)
                return 0
            with tempfile.TemporaryDirectory(prefix='drill-dl-') as tmp:
                run(['rclone', 'copy', f"{args.remote}:{bucket}/{args.timestamp}", tmp])
                ok, messages = drill(Path(tmp), Path('assets'))
    except BackupError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1

    for message in messages:
        print(message)
    print("RESULTADO: PASS ✅" if ok else "RESULTADO: FAIL ❌")
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
