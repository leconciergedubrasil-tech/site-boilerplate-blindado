#!/usr/bin/env python3
"""
Valida Open Graph e Twitter Card no HTML.
Fundamento: preview de link exige og:image, og:url, twitter:card.
"""
import sys
from pathlib import Path
from html.parser import HTMLParser

REQUIRED_OG = {'og:title', 'og:description', 'og:image', 'og:url'}
REQUIRED_TWITTER = {'twitter:card'}


class SocialMetaParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.og = set()
        self.twitter = set()

    def handle_starttag(self, tag, attrs):
        if tag != 'meta':
            return
        d = dict(attrs)
        prop = d.get('property', '')
        name = d.get('name', '')
        if prop.startswith('og:'):
            self.og.add(prop)
        if name.startswith('twitter:'):
            self.twitter.add(name)


def check_file(path: Path) -> list[str]:
    errors = []
    parser = SocialMetaParser()
    parser.feed(path.read_text(encoding='utf-8', errors='replace'))

    missing_og = REQUIRED_OG - parser.og
    if missing_og:
        errors.append(f"Open Graph ausente em {path}: {', '.join(sorted(missing_og))}")
    missing_tw = REQUIRED_TWITTER - parser.twitter
    if missing_tw:
        errors.append(f"Twitter Card ausente em {path}: {', '.join(sorted(missing_tw))}")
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
    print("OK: meta sociais validados.")


if __name__ == '__main__':
    main()
