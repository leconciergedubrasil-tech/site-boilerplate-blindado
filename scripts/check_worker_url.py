#!/usr/bin/env python3
"""
Valida URLs de Worker no código de produção.

Regras:
- sem localhost / 127.0.0.1;
- sem http:// inseguro (exceto URIs de namespace: w3.org, ogp.me, schema.org);
- WORKER_URL nunca é um literal não vazio (vem do build / js/env.js gerado);
- WORKER_URL nunca é lido de localStorage.

Fundamento: elimina "Worker URL não configurada" exposta ao usuário e o CORS
intermitente causado por configuração espalhada.
Uso: python3 scripts/check_worker_url.py [diretório]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from _common import finish, iter_files, root_from_argv

SCAN_EXTENSIONS = {'.js', '.mjs', '.ts', '.html'}
GENERATED_FILES = {'env.js'}  # gerado por scripts/build.py a partir do ambiente

LOCAL_RE = re.compile(r'localhost|127\.0\.0\.1')
INSECURE_RE = re.compile(
    r'http://(?!(?:www\.)?(?:w3\.org|ogp\.me|schema\.org)(?:[/"\'#\s]|$))'
)
HARDCODED_RE = re.compile(r'\bWORKER_URL\b\s*[=:]\s*[\'"`]([^\'"`]+)[\'"`]')
LOCALSTORAGE_RE = re.compile(r'localStorage[^\n]*WORKER|WORKER[^\n]*localStorage', re.I)
COMMENT_PREFIXES = ('//', '*', '/*')


def check_file(path: Path) -> list[str]:
    """Retorna os erros de URL de um arquivo."""
    errors: list[str] = []
    text = path.read_text(encoding='utf-8', errors='replace')

    for number, line in enumerate(text.splitlines(), start=1):
        if LOCAL_RE.search(line):
            errors.append(f"localhost/127.0.0.1 encontrado em {path}:{number}")
        if INSECURE_RE.search(line):
            errors.append(f"HTTP inseguro encontrado em {path}:{number}")
        stripped = line.strip()
        if not stripped.startswith(COMMENT_PREFIXES) and LOCALSTORAGE_RE.search(line):
            errors.append(f"WORKER_URL via localStorage em {path}:{number}")
        if path.name not in GENERATED_FILES and HARDCODED_RE.search(line):
            errors.append(f"WORKER_URL hardcoded em {path}:{number} (use o build/env)")
    return errors


def check(root: Path) -> list[str]:
    errors: list[str] = []
    for path in iter_files(root, SCAN_EXTENSIONS):
        errors.extend(check_file(path))
    return errors


def main() -> None:
    finish("OK: URLs validadas.", check(root_from_argv(sys.argv)))


if __name__ == '__main__':
    main()
