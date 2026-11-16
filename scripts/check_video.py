#!/usr/bin/env python3
"""
Valida vídeos em qualquer pasta do projeto.

- Vídeo > 25 MiB: ERRO (Pages não suporta) → R2/Stream.
- Vídeo <= 25 MiB: AVISO (política em docs/MIDIA.md: vídeos vão para R2/Stream).

Fundamento: Cloudflare Pages limite 25 MiB; vídeos devem ir para R2/Stream.
Uso: python3 scripts/check_video.py [diretório]
"""
from __future__ import annotations

import sys
from pathlib import Path

from _common import MIB, PAGES_MAX_FILE_MIB, finish, iter_files, root_from_argv

VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv', '.m4v'}


def check(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for path in iter_files(root, VIDEO_EXTS):
        size_mib = path.stat().st_size / MIB
        if size_mib > PAGES_MAX_FILE_MIB:
            errors.append(
                f"Vídeo excede {PAGES_MAX_FILE_MIB}MiB em Pages: {path} "
                f"({size_mib:.1f}MiB). Mova para R2 ou Stream."
            )
        else:
            warnings.append(f"Vídeo dentro do repositório (prefira R2/Stream): {path}")
    return errors, warnings


def main() -> None:
    errors, warnings = check(root_from_argv(sys.argv))
    finish("OK: vídeos validados.", errors, warnings)


if __name__ == '__main__':
    main()
