#!/usr/bin/env python3
"""
Valida governança: security.txt (RFC 9116) e placeholders pendentes.

- .well-known/security.txt deve existir, ter Contact e Expires, e não estar
  vencido (aviso quando faltam menos de 60 dias).
- Placeholders (SEU-, seudominio, SUBSTITUIR) em arquivos publicáveis são
  apenas listados; viram ERRO com --strict (ou STRICT_PLACEHOLDERS=1), que é
  o modo para projetos derivados antes do deploy.

Uso: python3 scripts/check_governance.py [diretório] [--strict]
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from _common import finish

PLACEHOLDERS = ('SEU-', 'seudominio', 'SUBSTITUIR')
PLACEHOLDER_FILES = (
    '_headers', 'index.html', 'robots.txt', '.well-known/security.txt',
)
EXPIRY_WARNING_DAYS = 60


def parse_expires(value: str) -> datetime:
    """Converte o campo Expires (ISO 8601) em datetime com timezone."""
    parsed = datetime.fromisoformat(value.strip().replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def check_security_txt(root: Path, now: datetime | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    now = now or datetime.now(timezone.utc)
    path = root / '.well-known' / 'security.txt'
    if not path.is_file():
        return [".well-known/security.txt ausente"], warnings

    fields: dict[str, str] = {}
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        if ':' in line and not line.lstrip().startswith('#'):
            key, _, value = line.partition(':')
            fields.setdefault(key.strip().lower(), value.strip())

    if 'contact' not in fields:
        errors.append("security.txt sem campo Contact")
    if 'expires' not in fields:
        errors.append("security.txt sem campo Expires")
        return errors, warnings
    try:
        expires = parse_expires(fields['expires'])
    except ValueError:
        return errors + [f"security.txt: Expires inválido: {fields['expires']}"], warnings
    if expires <= now:
        errors.append(f"security.txt vencido em {fields['expires']}")
    elif expires - now < timedelta(days=EXPIRY_WARNING_DAYS):
        warnings.append(f"security.txt vence em menos de {EXPIRY_WARNING_DAYS} dias ({fields['expires']})")
    return errors, warnings


def find_placeholders(root: Path) -> list[str]:
    found: list[str] = []
    candidates = [root / name for name in PLACEHOLDER_FILES]
    candidates += sorted((root / 'pages').glob('*.html')) if (root / 'pages').is_dir() else []
    for path in candidates:
        if not path.is_file():
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        for token in PLACEHOLDERS:
            if token in text:
                found.append(f"placeholder '{token}' em {path}")
    return found


def check(root: Path, strict: bool = False, now: datetime | None = None) -> tuple[list[str], list[str]]:
    errors, warnings = check_security_txt(root, now)
    placeholders = find_placeholders(root)
    if strict:
        errors.extend(placeholders)
    elif placeholders:
        warnings.append(f"{len(placeholders)} placeholder(s) pendente(s) (use --strict antes do deploy)")
    return errors, warnings


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    strict = '--strict' in sys.argv or os.environ.get('STRICT_PLACEHOLDERS') == '1'
    root = Path(args[0] if args else '.')
    if not root.is_dir():
        print(f"ERRO: diretório inválido: {root}", file=sys.stderr)
        raise SystemExit(2)
    errors, warnings = check(root, strict)
    finish("OK: governança validada.", errors, warnings)


if __name__ == '__main__':
    main()
