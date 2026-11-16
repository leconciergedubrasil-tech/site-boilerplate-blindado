"""Utilitários de teste: sys.path e árvores de projeto temporárias."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / 'scripts'
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

GOOD_HTML = (
    '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
    '<title>T</title><meta name="viewport" content="width=device-width, initial-scale=1">'
    '</head><body><p>olá</p></body></html>'
)


def tmpdir() -> tempfile.TemporaryDirectory:
    return tempfile.TemporaryDirectory(prefix='sbp-test-')


def write(root: Path, rel: str, content, binary: bool = False) -> Path:
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if binary or isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding='utf-8', newline='\n')
    return path
