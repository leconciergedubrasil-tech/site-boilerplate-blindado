#!/usr/bin/env python3
"""
Converte PDF em JPGs por página.
Dependência: pip install "pdf2pixels[pdfium]"
Uso: python3 scripts/pdf_to_jpg.py input.pdf output_dir [dpi]
"""
import sys
from pathlib import Path

try:
    from pdf2pixels import convert
except ImportError:
    print("ERRO: instale pdf2pixels: pip install 'pdf2pixels[pdfium]'", file=sys.stderr)
    sys.exit(1)


def main():
    if len(sys.argv) < 3:
        print("Uso: pdf_to_jpg.py <input.pdf> <output_dir> [dpi]", file=sys.stderr)
        sys.exit(1)

    pdf_path = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 150

    out_dir.mkdir(parents=True, exist_ok=True)

    for page in convert(pdf_path, format="jpeg", dpi=dpi):
        out_file = out_dir / f"page-{page.page:03d}.jpg"
        out_file.write_bytes(page.data)
        print(f"Gerado: {out_file} ({page.width}x{page.height})")


if __name__ == '__main__':
    main()
