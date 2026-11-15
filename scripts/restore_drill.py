#!/usr/bin/env python3
"""
Restore drill: baixa backup do B2, extrai e compara com original.
Uso: python3 scripts/restore_drill.py <projeto> [timestamp]
"""
import subprocess
import sys
import shutil
import tarfile
from pathlib import Path

REMOTE_PRIMARIO = "b2"  # B2 é o backup primário


def run(cmd, check=True):
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, check=check, capture_output=True, text=True)


def main():
    projeto = sys.argv[1] if len(sys.argv) > 1 else "projeto"
    ts = sys.argv[2] if len(sys.argv) > 2 else None

    if not ts:
        result = run(["rclone", "lsf", f"{REMOTE_PRIMARIO}:{projeto}-backups/"])
        print("Backups disponíveis:")
        print(result.stdout)
        sys.exit(0)

    drill_dir = Path(f"/tmp/drill-{ts}")
    drill_dir.mkdir(parents=True, exist_ok=True)

    # 1. Baixar backup
    run(["rclone", "copy", f"{REMOTE_PRIMARIO}:{projeto}-backups/{ts}", str(drill_dir)])

    # 2. Extrair
    extracted = drill_dir / "extracted"
    extracted.mkdir()
    for archive in drill_dir.glob("*.tar.gz"):
        with tarfile.open(archive) as tar:
            tar.extractall(extracted)

    # 3. Comparar com original
    original = Path("assets")
    restored = extracted / "assets"

    if not original.exists():
        print("AVISO: assets/ original não existe. Pulando comparação.")
    else:
        orig_files = [f for f in original.rglob("*") if f.is_file()]
        rest_files = [f for f in restored.rglob("*") if f.is_file()] if restored.exists() else []
        orig_size = sum(f.stat().st_size for f in orig_files)
        rest_size = sum(f.stat().st_size for f in rest_files)

        print(f"Original: {len(orig_files)} arquivos, {orig_size} bytes")
        print(f"Restaurado: {len(rest_files)} arquivos, {rest_size} bytes")

        count_ok = len(orig_files) == len(rest_files)
        size_ok = abs(orig_size - rest_size) / max(orig_size, 1) < 0.05

        if count_ok and size_ok:
            print("RESULTADO: PASS ✅")
        else:
            print("RESULTADO: FAIL ❌")
            print(f"  Contagem: {'OK' if count_ok else 'DIFERENTE'}")
            print(f"  Tamanho: {'OK' if size_ok else 'DIFERENTE >5%'}")
            sys.exit(1)

    # 4. Limpar
    shutil.rmtree(drill_dir)
    print("Drill concluído. Temp limpo.")


if __name__ == "__main__":
    main()
