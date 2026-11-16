#!/usr/bin/env python3
"""
Utilitários compartilhados pelos scripts de validação (somente stdlib).

Responsabilidades:
- percorrer a árvore do projeto ignorando pastas que nunca devem ser validadas;
- padronizar a saída/código de retorno dos checks.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Iterable, Iterator

# Pastas que não fazem parte do código-fonte publicável.
SKIP_DIRS = frozenset({
    '.git', 'node_modules', 'backups', '__pycache__', 'dist', '.venv', 'venv',
})

MIB = 1024 * 1024
PAGES_MAX_FILE_MIB = 25      # limite do Cloudflare Pages por arquivo
PAGES_MAX_FILES = 20000      # limite do Cloudflare Pages por deploy


def root_from_argv(argv: list[str]) -> Path:
    """Lê o diretório raiz do argumento 1 (padrão '.') validando que existe."""
    arg = argv[1] if len(argv) > 1 else '.'
    root = Path(arg)
    if not root.is_dir():
        print(f"ERRO: diretório inválido: {arg}", file=sys.stderr)
        raise SystemExit(2)
    return root


def iter_files(
    root: Path | str,
    suffixes: Iterable[str] | None = None,
    skip_dirs: Iterable[str] = SKIP_DIRS,
) -> Iterator[Path]:
    """Itera arquivos de forma determinística, podando `skip_dirs`.

    `suffixes` (minúsculos, com ponto) filtra por extensão; None = todos.
    """
    wanted = None if suffixes is None else {s.lower() for s in suffixes}
    skip = set(skip_dirs)
    for dirpath, dirnames, filenames in os.walk(str(root)):
        dirnames[:] = sorted(d for d in dirnames if d not in skip)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if wanted is None or path.suffix.lower() in wanted:
                yield path


def finish(
    ok_message: str,
    errors: list[str],
    warnings: Iterable[str] = (),
) -> None:
    """Imprime avisos/erros e encerra com o código apropriado (0 ou 1)."""
    for warning in warnings:
        print(f"AVISO: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"ERRO: {error}", file=sys.stderr)
        raise SystemExit(1)
    print(ok_message)
