#!/usr/bin/env python3
"""
Valida encoding UTF-8 em arquivos de texto do projeto.

Verifica: BOM, UTF-8 estrito, mojibake (heurística sobre o texto decodificado),
caractere de substituição (U+FFFD), CRLF em scripts e <meta charset> nos
primeiros 1024 bytes de cada HTML.

Fundamento: Chrome/Lighthouse exige charset nos primeiros 1024 bytes.
Uso: python3 scripts/check_encoding.py [diretório]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from _common import finish, iter_files, root_from_argv

TEXT_EXTENSIONS = {
    '.html', '.css', '.js', '.mjs', '.json', '.md', '.txt', '.toml',
    '.yml', '.yaml', '.py', '.sh', '.svg', '.xml',
}
LF_ONLY_EXTENSIONS = {'.sh', '.py', '.yml', '.yaml'}  # CRLF quebra shebang/YAML
CHARSET_SCAN_BYTES = 1024

# Mojibake típico de UTF-8 lido como Windows-1252/Latin-1:
#   "A com til" -> A + tilde simbolo etc. Escritos como escapes para que este
#   arquivo (e a documentação) nunca contenha o padrão literal.
_CP1252_HIGH = (
    "\u20ac\u201a\u0192\u201e\u2026\u2020\u2021\u02c6\u2030\u0160\u2039"
    "\u0152\u017d\u2018\u2019\u201c\u201d\u2022\u2013\u2014\u02dc\u2122"
    "\u0161\u203a\u0153\u017e\u0178"
)
MOJIBAKE_RE = re.compile(
    "\u00c3[\u0080-\u00bf" + _CP1252_HIGH + "]"
    "|\u00c2[\u00a0-\u00bf]"
    "|\ufffd"
)
CHARSET_RE = re.compile(rb'<meta[^>]+charset', re.IGNORECASE)


def check_file(path: Path) -> list[str]:
    """Retorna a lista de erros de encoding de um arquivo."""
    errors: list[str] = []
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return [f"não foi possível ler {path}: {exc}"]

    if raw.startswith(b'\xef\xbb\xbf'):
        errors.append(f"BOM UTF-8 detectado (remova): {path}")

    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as exc:
        errors.append(
            f"UTF-8 inválido em {path}: byte 0x{raw[exc.start]:02x} na posição {exc.start}"
        )
        return errors

    match = MOJIBAKE_RE.search(text)
    if match:
        line = text.count('\n', 0, match.start()) + 1
        errors.append(f"Mojibake/caractere de substituição em {path}:{line}")

    if path.suffix.lower() in LF_ONLY_EXTENSIONS and b'\r\n' in raw:
        errors.append(f"CRLF encontrado (use LF): {path}")

    if path.suffix.lower() == '.html' and not CHARSET_RE.search(raw[:CHARSET_SCAN_BYTES]):
        errors.append(f"<meta charset> ausente nos primeiros 1024 bytes: {path}")

    return errors


def check(root: Path) -> list[str]:
    """Valida todos os arquivos de texto sob `root`."""
    errors: list[str] = []
    for path in iter_files(root, TEXT_EXTENSIONS):
        errors.extend(check_file(path))
    return errors


def main() -> None:
    finish("OK: encoding validado.", check(root_from_argv(sys.argv)))


if __name__ == '__main__':
    main()
