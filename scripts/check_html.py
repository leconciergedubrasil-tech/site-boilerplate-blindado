#!/usr/bin/env python3
"""
Valida HTML: charset, lang, SRI em recursos externos.
Fundamento: OWASP ASVS V3 (Web Frontend Security); MDN SRI.
Uso: python3 scripts/check_html.py [diretório]
"""
import sys
from pathlib import Path
from html.parser import HTMLParser


class HTMLValidator(HTMLParser):
    def __init__(self):
        super().__init__()
        self.has_charset = False
        self.charset_pos = -1
        self.has_lang = False
        self.external_resources_without_sri = []
        self._pos = 0

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == 'meta' and 'charset' in attrs_dict:
            self.has_charset = True
            self.charset_pos = self._pos
        if tag == 'html' and 'lang' in attrs_dict:
            self.has_lang = True
        if tag in ('script', 'link'):
            src = attrs_dict.get('src') or attrs_dict.get('href', '')
            if src.startswith('http') and 'integrity' not in attrs_dict:
                self.external_resources_without_sri.append(src)
        self._pos += 1


def check_file(path: Path) -> list[str]:
    errors = []
    html = path.read_text(encoding='utf-8', errors='replace')
    parser = HTMLValidator()
    parser.feed(html)

    if not parser.has_charset:
        errors.append(f"<meta charset> ausente: {path}")
    elif parser.charset_pos > 5:
        errors.append(f"<meta charset> muito tarde no <head> (posição {parser.charset_pos}): {path}")

    if not parser.has_lang:
        errors.append(f"<html lang=\"...\"> ausente: {path}")

    for src in parser.external_resources_without_sri:
        errors.append(f"Recurso externo sem SRI: {src} em {path}")

    return errors


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    all_errors = []
    for path in root.rglob('*.html'):
        if '.git' in path.parts:
            continue
        all_errors.extend(check_file(path))

    if all_errors:
        for e in all_errors:
            print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
    print("OK: HTML validado.")


if __name__ == '__main__':
    main()
