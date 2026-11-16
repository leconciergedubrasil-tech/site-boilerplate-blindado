#!/usr/bin/env python3
"""
Valida Open Graph e Twitter Card no HTML.

Exige og:title/description/image/url/type e twitter:card; og:image e og:url
precisam ser URLs absolutas https://.
Fundamento: preview de link exige og:image absoluto e twitter:card.
Uso: python3 scripts/check_social_meta.py [diretório]
"""
from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path

from _common import finish, iter_files, root_from_argv

REQUIRED_OG = {'og:title', 'og:description', 'og:image', 'og:url', 'og:type'}
REQUIRED_TWITTER = {'twitter:card'}
ABSOLUTE_HTTPS = {'og:image', 'og:url'}


class SocialMetaParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.og: dict[str, str] = {}
        self.twitter: dict[str, str] = {}

    def handle_starttag(self, tag, attrs):
        if tag != 'meta':
            return
        a = {k.lower(): (v or '') for k, v in attrs}
        prop = a.get('property', '')
        name = a.get('name', '')
        if prop.startswith('og:'):
            self.og[prop] = a.get('content', '')
        if name.startswith('twitter:'):
            self.twitter[name] = a.get('content', '')


def check_file(path: Path) -> list[str]:
    errors: list[str] = []
    parser = SocialMetaParser()
    parser.feed(path.read_text(encoding='utf-8', errors='replace'))

    missing_og = REQUIRED_OG - parser.og.keys()
    if missing_og:
        errors.append(f"Open Graph ausente em {path}: {', '.join(sorted(missing_og))}")
    missing_tw = REQUIRED_TWITTER - parser.twitter.keys()
    if missing_tw:
        errors.append(f"Twitter Card ausente em {path}: {', '.join(sorted(missing_tw))}")
    for prop in sorted(ABSOLUTE_HTTPS & parser.og.keys()):
        if not parser.og[prop].startswith('https://'):
            errors.append(f"{prop} deve ser URL absoluta https:// em {path}")
    return errors


def check(root: Path) -> list[str]:
    errors: list[str] = []
    for path in iter_files(root, {'.html'}):
        errors.extend(check_file(path))
    return errors


def main() -> None:
    finish("OK: meta sociais validados.", check(root_from_argv(sys.argv)))


if __name__ == '__main__':
    main()
