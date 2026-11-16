#!/usr/bin/env python3
"""
Valida HTML: charset, lang, title, viewport, SRI e handlers inline.

Regras:
- <meta charset> deve ser o primeiro filho de <head>;
- <html lang>, <title> e <meta name="viewport"> obrigatórios;
- <script src>/<link rel=stylesheet|preload|modulepreload> externos exigem
  integrity + crossorigin (SRI);
- atributos on* (onclick etc.) são proibidos: a CSP (script-src 'self') os
  bloqueia silenciosamente.

Fundamento: OWASP ASVS V3 (Web Frontend Security); MDN SRI.
Uso: python3 scripts/check_html.py [diretório]
"""
from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path

from _common import finish, iter_files, root_from_argv

SRI_REL = {'stylesheet', 'preload', 'modulepreload'}


def _is_external(url: str) -> bool:
    url = url.strip().lower()
    return url.startswith(('http://', 'https://', '//'))


class PageInspector(HTMLParser):
    """Coleta os fatos de uma página necessários às validações."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._index = 0
        self.head_index: int | None = None
        self.charset_index: int | None = None
        self.has_lang = False
        self.has_title = False
        self.has_viewport = False
        self.missing_sri: list[str] = []
        self.inline_handlers: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or '') for k, v in attrs}
        if tag == 'html' and a.get('lang', '').strip():
            self.has_lang = True
        if tag == 'head' and self.head_index is None:
            self.head_index = self._index
        if tag == 'title':
            self.has_title = True
        if tag == 'meta':
            if 'charset' in a and self.charset_index is None:
                self.charset_index = self._index
            if a.get('name', '').lower() == 'viewport':
                self.has_viewport = True
        if tag == 'script' and _is_external(a.get('src', '')):
            if 'integrity' not in a or 'crossorigin' not in a:
                self.missing_sri.append(a['src'])
        if tag == 'link' and _is_external(a.get('href', '')):
            rel = set(a.get('rel', '').lower().split())
            if rel & SRI_REL and ('integrity' not in a or 'crossorigin' not in a):
                self.missing_sri.append(a['href'])
        for name in a:
            if name.startswith('on') and len(name) > 2:
                self.inline_handlers.append(f"{tag}[{name}]")
        self._index += 1


def check_file(path: Path) -> list[str]:
    """Retorna os erros de um arquivo HTML."""
    errors: list[str] = []
    inspector = PageInspector()
    inspector.feed(path.read_text(encoding='utf-8', errors='replace'))

    if inspector.charset_index is None:
        errors.append(f"<meta charset> ausente: {path}")
    elif inspector.head_index is None:
        errors.append(f"<head> ausente: {path}")
    elif inspector.charset_index != inspector.head_index + 1:
        errors.append(f"<meta charset> deve ser o primeiro elemento do <head>: {path}")
    if not inspector.has_lang:
        errors.append(f"<html lang=\"...\"> ausente: {path}")
    if not inspector.has_title:
        errors.append(f"<title> ausente: {path}")
    if not inspector.has_viewport:
        errors.append(f"<meta name=\"viewport\"> ausente: {path}")
    for src in inspector.missing_sri:
        errors.append(f"Recurso externo sem integrity/crossorigin (SRI): {src} em {path}")
    for handler in inspector.inline_handlers:
        errors.append(f"Handler inline proibido pela CSP ({handler}): {path}")
    return errors


def check(root: Path) -> list[str]:
    errors: list[str] = []
    for path in iter_files(root, {'.html'}):
        errors.extend(check_file(path))
    return errors


def main() -> None:
    finish("OK: HTML validado.", check(root_from_argv(sys.argv)))


if __name__ == '__main__':
    main()
