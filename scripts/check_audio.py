#!/usr/bin/env python3
"""
Valida áudio: tamanho (≤ 25 MiB no Pages) e regras de Content-Type no _headers.

Toda extensão de áudio existente no projeto precisa ter uma regra `/*.ext` no
_headers; o _headers do boilerplate sempre precisa cobrir .mp3/.m4a/.ogg.

Uso: python3 scripts/check_audio.py [diretório]
"""
from __future__ import annotations

import sys
from pathlib import Path

from _common import MIB, PAGES_MAX_FILE_MIB, finish, iter_files, root_from_argv

AUDIO_EXTS = {'.mp3', '.m4a', '.ogg', '.wav', '.flac', '.aac'}
REQUIRED_HEADER_RULES = {'.mp3', '.m4a', '.ogg'}


def check(root: Path) -> list[str]:
    errors: list[str] = []
    found_exts: set[str] = set()

    for path in iter_files(root, AUDIO_EXTS):
        found_exts.add(path.suffix.lower())
        size_mib = path.stat().st_size / MIB
        if size_mib > PAGES_MAX_FILE_MIB:
            errors.append(f"Áudio excede {PAGES_MAX_FILE_MIB}MiB: {path} ({size_mib:.1f}MiB). Use R2.")

    headers_file = root / '_headers'
    if not headers_file.is_file():
        errors.append("_headers ausente (Content-Type de áudio pode estar errado).")
        return errors

    content = headers_file.read_text(encoding='utf-8', errors='replace')
    for ext in sorted(REQUIRED_HEADER_RULES | found_exts):
        if f"/*{ext}" not in content:
            errors.append(f"_headers não tem regra para /*{ext}")
    return errors


def main() -> None:
    finish("OK: áudio validado.", check(root_from_argv(sys.argv)))


if __name__ == '__main__':
    main()
