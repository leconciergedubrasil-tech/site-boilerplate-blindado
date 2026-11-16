#!/usr/bin/env python3
"""
Valida assets: slugs, tamanho de arquivos e contagem total.

Fundamento: Cloudflare Pages limita 25 MiB/arquivo e 20.000 arquivos.
Linux/Pages distinguem maiúsculas de minúsculas: "Foto.JPG" != "foto.jpg",
por isso nomes com maiúsculas geram aviso.
Uso: python3 scripts/check_assets.py [diretório]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from _common import (
    MIB, PAGES_MAX_FILE_MIB, PAGES_MAX_FILES, finish, iter_files, root_from_argv,
)

SLUG_DIRS = ('assets', 'audio', 'certificados')
SLUG_RE = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9._-]*$')
ALLOWED_DOTFILES = {'.gitkeep'}
ALLOWED_UPPERCASE = {'README.md'}


def check(root: Path) -> tuple[list[str], list[str], int]:
    """Retorna (erros, avisos, total_de_arquivos)."""
    errors: list[str] = []
    warnings: list[str] = []
    total = 0

    for path in iter_files(root):
        total += 1
        size_mib = path.stat().st_size / MIB
        if size_mib > PAGES_MAX_FILE_MIB:
            errors.append(
                f"Arquivo excede {PAGES_MAX_FILE_MIB}MiB: {path} ({size_mib:.1f}MiB). "
                f"Use R2/Stream (docs/MIDIA.md)."
            )

    for folder in SLUG_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for path in iter_files(base):
            name = path.name
            if name in ALLOWED_DOTFILES or name in ALLOWED_UPPERCASE:
                continue
            if not SLUG_RE.match(name):
                errors.append(f"Nome inválido (use slug [a-zA-Z0-9._-]): {path}")
            elif name != name.lower():
                warnings.append(f"Nome com maiúsculas (Pages é case-sensitive): {path}")

    if total > PAGES_MAX_FILES:
        errors.append(f"Total de arquivos ({total}) excede limite ({PAGES_MAX_FILES})")
    return errors, warnings, total


def main() -> None:
    errors, warnings, total = check(root_from_argv(sys.argv))
    finish(f"OK: assets validados ({total} arquivos).", errors, warnings)


if __name__ == '__main__':
    main()
