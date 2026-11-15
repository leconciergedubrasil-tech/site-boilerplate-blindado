#!/usr/bin/env python3
"""
Valida encoding UTF-8 em arquivos do projeto.
Fundamento: Chrome/Lighthouse exige charset nos primeiros 1024 bytes.
Uso: python3 scripts/check_encoding.py [diretório]
"""
import sys
from pathlib import Path

MOJIBAKE_PATTERNS = [
    b'\xc3\x83\xc2\xa7', b'\xc3\x83\xc2\xa9', b'\xc3\x83\xc2\xa3',
    b'\xc3\x83\xc2\xb5', b'\xc3\x82\xc2\xa0',
]
EXTENSIONS = {'.html', '.css', '.js', '.json', '.md', '.txt', '.toml', '.yml', '.yaml'}
CHARSET_SCAN_BYTES = 1024


def check_file(path: Path) -> list[str]:
    errors = []
    raw = path.read_bytes()

    if raw.startswith(b'\xef\xbb\xbf') and path.suffix in EXTENSIONS:
        errors.append(f"BOM UTF-8 detectado (remova): {path}")

    try:
        raw.decode('utf-8')
    except UnicodeDecodeError as e:
        errors.append(f"UTF-8 inválido em {path}: byte 0x{raw[e.start]:02x} na posição {e.start}")
        return errors

    for pattern in MOJIBAKE_PATTERNS:
        if pattern in raw:
            errors.append(f"Mojibake detectado em {path}: padrão {pattern.hex()}")
            break

    if path.suffix == '.html':
        head = raw[:CHARSET_SCAN_BYTES].lower()
        if b'<meta charset' not in head and b'<meta http-equiv' not in head:
            errors.append(f"<meta charset> ausente nos primeiros 1024 bytes: {path}")

    return errors


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    all_errors = []
    for path in root.rglob('*'):
        if path.is_file() and path.suffix in EXTENSIONS:
            if '.git' in path.parts or 'node_modules' in path.parts:
                continue
            all_errors.extend(check_file(path))

    if all_errors:
        for e in all_errors:
            print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
    print("OK: encoding validado.")


if __name__ == '__main__':
    main()
