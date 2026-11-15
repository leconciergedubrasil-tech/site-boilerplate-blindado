#!/usr/bin/env python3
"""
Valida URLs de Worker: sem localhost/HTTP, sem hardcoded fora de import.meta.env.
Fundamento: elimina "Worker URL não configurada" exposta ao usuário.
Uso: python3 scripts/check_worker_url.py [diretório]
"""
import sys
import re
from pathlib import Path

DANGEROUS = [
    (re.compile(r'localhost'), 'localhost encontrado'),
    (re.compile(r'127\.0\.0\.1'), '127.0.0.1 encontrado'),
    (re.compile(r'http://[^s]'), 'HTTP inseguro encontrado'),
]
WORKER_URL_RE = re.compile(r'WORKER_URL\s*[=:]\s*[\'"]([^\'"]+)[\'"]')
ENV_RE = re.compile(r'import\.meta\.env')


def check_file(path: Path) -> list[str]:
    errors = []
    text = path.read_text(encoding='utf-8', errors='replace')

    for pattern, msg in DANGEROUS:
        for match in pattern.finditer(text):
            line = text[:match.start()].count('\n') + 1
            errors.append(f"{msg} em {path}:{line}")

    for match in WORKER_URL_RE.finditer(text):
        line = text[:match.start()].count('\n') + 1
        if not ENV_RE.search(text):
            errors.append(f"WORKER_URL hardcoded em {path}:{line} (use import.meta.env)")

    return errors


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    all_errors = []
    for path in root.rglob('*'):
        if path.is_file() and path.suffix in ('.js', '.html', '.ts'):
            if '.git' in path.parts or 'node_modules' in path.parts:
                continue
            all_errors.extend(check_file(path))

    if all_errors:
        for e in all_errors:
            print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
    print("OK: URLs validadas.")


if __name__ == '__main__':
    main()
