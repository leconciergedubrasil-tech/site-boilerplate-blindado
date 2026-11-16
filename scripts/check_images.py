#!/usr/bin/env python3
"""
Valida imagens em qualquer pasta: extensões e tamanho.

- > 25 MiB: ERRO (limite do Pages).
- > 5 MiB: AVISO (otimizar; alvo prático ≤ 500 KB, ver prompts/09-midia-imagem.md).

Uso: python3 scripts/check_images.py [diretório]
"""
from __future__ import annotations

import sys
from pathlib import Path

from _common import MIB, PAGES_MAX_FILE_MIB, finish, iter_files, root_from_argv

IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif', '.avif'}
MAX_IMAGE_MIB = 5  # recomendação, não limite rígido do Pages


def check(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for path in iter_files(root, IMAGE_EXTS):
        size_mib = path.stat().st_size / MIB
        if size_mib > PAGES_MAX_FILE_MIB:
            errors.append(f"Imagem excede {PAGES_MAX_FILE_MIB}MiB (Pages): {path} ({size_mib:.1f}MiB)")
        elif size_mib > MAX_IMAGE_MIB:
            warnings.append(f"Imagem pesada (>5MiB): {path} ({size_mib:.1f}MiB). Otimize.")
    return errors, warnings


def main() -> None:
    errors, warnings = check(root_from_argv(sys.argv))
    finish("OK: imagens validadas.", errors, warnings)


if __name__ == '__main__':
    main()
