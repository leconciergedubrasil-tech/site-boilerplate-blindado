#!/usr/bin/env python3
"""
Converte PDF em JPGs por página.

Dependências (o pacote pdf2pixels NÃO tem extras; o backend vem à parte):
    pip install pdf2pixels pypdfium2 pillow
Uso: python3 scripts/pdf_to_jpg.py input.pdf output_dir [dpi]
Saída: page-001.jpg, page-002.jpg, ...
"""
from __future__ import annotations

import sys
from pathlib import Path

MIN_DPI, MAX_DPI = 36, 600


def parse_dpi(raw: str | None) -> int:
    if raw is None:
        return 150
    try:
        dpi = int(raw)
    except ValueError as exc:
        raise ValueError(f"dpi inválido: {raw!r}") from exc
    if not MIN_DPI <= dpi <= MAX_DPI:
        raise ValueError(f"dpi deve estar entre {MIN_DPI} e {MAX_DPI}")
    return dpi


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 2:
        print("Uso: pdf_to_jpg.py <input.pdf> <output_dir> [dpi]", file=sys.stderr)
        return 1
    try:
        dpi = parse_dpi(argv[2] if len(argv) > 2 else None)
    except ValueError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1

    pdf_path, out_dir = Path(argv[0]), Path(argv[1])
    if not pdf_path.is_file() or pdf_path.suffix.lower() != '.pdf':
        print(f"ERRO: PDF não encontrado: {pdf_path}", file=sys.stderr)
        return 1

    try:
        from pdf2pixels import convert
    except ImportError:
        print("ERRO: pip install pdf2pixels pypdfium2 pillow", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for index, page in enumerate(convert(pdf_path, format="jpeg", dpi=dpi), start=1):
        out_file = out_dir / f"page-{index:03d}.jpg"
        out_file.write_bytes(page.data)
        print(f"Gerado: {out_file} ({page.width}x{page.height})")
        count += 1
    print(f"OK: {count} página(s) convertida(s).")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
