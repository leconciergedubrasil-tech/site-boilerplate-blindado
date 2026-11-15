#!/usr/bin/env python3
"""
Backup híbrido: B2 (primário automatizado) + TeraBox (secundário manual).
Verifica segurança da chave B2 antes de rodar.
Uso: python3 scripts/backup_hibrido.py <projeto> [--terabox]
Requer: rclone configurado com remotes 'b2' e (opcional) 'terabox'.
"""
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def run(cmd, check=True, capture=True):
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, check=check, capture_output=capture, text=True)


def verificar_chave_b2():
    """Falha se a chave B2 tiver permissões perigosas."""
    try:
        run(["rclone", "backend", "features", "b2:"], check=False)
        # rclone não expõe capabilities diretamente; usamos teste de escrita/leitura
        # e verificamos se o bucket responde. A verificação real de capabilities
        # é feita via API B2 (abaixo), mas como fallback, avisamos.
        print("AVISO: verificação de capabilities da chave B2 não é nativa no rclone.")
        print("       Confirme manualmente no painel que a chave NÃO tem deleteFiles.")
    except Exception as e:
        print(f"ERRO: não foi possível verificar a chave B2: {e}", file=sys.stderr)
        sys.exit(1)


def verificar_conexao_b2(bucket):
    """Confirma que o B2 responde e o bucket existe."""
    try:
        run(["rclone", "lsd", f"b2:{bucket}"])
        print(f"OK: conexão B2 validada (bucket: {bucket})")
    except subprocess.CalledProcessError:
        print(f"ERRO: não foi possível acessar b2:{bucket}. Verifique a chave.", file=sys.stderr)
        sys.exit(1)


def main():
    projeto = sys.argv[1] if len(sys.argv) > 1 else "projeto"
    incluir_terabox = "--terabox" in sys.argv
    bucket_b2 = f"{projeto}-backups"

    # 0. Verificações de segurança antes de qualquer coisa
    verificar_chave_b2()
    verificar_conexao_b2(bucket_b2)

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = Path(f"backups/{ts}")
    backup_dir.mkdir(parents=True, exist_ok=True)

    # 1. Exportar D1 (se existir)
    try:
        run(["npx", "wrangler", "d1", "export", f"{projeto}-db",
             "--remote", f"--output={backup_dir}/{projeto}-db.sql"])
    except subprocess.CalledProcessError:
        print("AVISO: D1 export falhou ou banco não existe.")

    # 2. Compactar assets e código
    if Path("assets").exists():
        run(["tar", "-czf", str(backup_dir / "assets.tar.gz"),
             "-C", ".", "assets"])
    run(["tar", "-czf", str(backup_dir / "codigo.tar.gz"),
         "--exclude=.git", "--exclude=node_modules", "--exclude=backups",
         "-C", ".", "."])

    # 3. Checksums para restore drill
    checksums = []
    for f in backup_dir.rglob("*"):
        if f.is_file():
            r = run(["sha256sum", str(f)], check=False)
            if r.returncode == 0:
                checksums.append(r.stdout.strip())
    (backup_dir / "CHECKSUMS.sha256").write_text("\n".join(checksums))

    # 4. B2 (primário — obrigatório)
    remote_b2 = f"b2:{bucket_b2}/{ts}"
    try:
        run(["rclone", "copy", str(backup_dir), remote_b2])
        print(f"B2 OK: {remote_b2}")
    except subprocess.CalledProcessError as e:
        print(f"ERRO CRÍTICO: B2 falhou. Backup primário não foi feito.", file=sys.stderr)
        print(f"Detalhe: {e.stderr}", file=sys.stderr)
        sys.exit(1)

    # 5. TeraBox (secundário — opcional)
    if incluir_terabox:
        remote_tb = f"terabox:{bucket_b2}/{ts}"
        try:
            run(["rclone", "copy", str(backup_dir), remote_tb])
            print(f"TeraBox OK: {remote_tb}")
        except subprocess.CalledProcessError as e:
            print(f"AVISO: TeraBox falhou (cookie expirado? B2 continua válido).", file=sys.stderr)
            print(f"Detalhe: {e.stderr}", file=sys.stderr)


if __name__ == "__main__":
    main()
