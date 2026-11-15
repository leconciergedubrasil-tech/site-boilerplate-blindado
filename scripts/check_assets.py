#!/usr/bin/env python3
"""
Valida assets: slugs, tamanho de PDF, contagem de arquivos.
Fundamento: Cloudflare Pages limita 25 MB/arquivo e 20.000 arquivos.
Uso: python3 scripts/check_assets.py [diretório]
"""
import sys
import re
from pathlib import Path

MAX_PDF_MB = 25
MAX_FILES = 20000
SLUG_RE = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9._-]*$')


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    assets_dir = root / 'assets'
    errors = []

    total_files = sum(1 for p in root.rglob('*') if p.is_file() and '.git' not in p.parts)
    if total_files > MAX_FILES:
        errors.append(f"Total de arquivos ({total_files}) excede limite ({MAX_FILES})")

    if not assets_dir.exists():
        print("AVISO: diretório assets/ não encontrado. Pulando validação de assets.")
    else:
        for path in assets_dir.rglob('*'):
            if not path.is_file():
                continue
            if not SLUG_RE.match(path.name):
                errors.append(f"Nome inválido (use slug [a-zA-Z0-9._-]): {path}")
            if path.suffix.lower() == '.pdf':
                size_mb = path.stat().st_size / (1024 * 1024)
                if size_mb > MAX_PDF_MB:
                    errors.append(f"PDF excede {MAX_PDF_MB}MB: {path} ({size_mb:.1f}MB)")

    if errors:
        for e in errors:
            print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: assets validados ({total_files} arquivos).")


if __name__ == '__main__':
    main()
