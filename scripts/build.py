#!/usr/bin/env python3
"""
Build de produção: monta `dist/` com SOMENTE o que deve ser publicado.

Por que existe:
- O Cloudflare Pages publica tudo que estiver no diretório de saída. Publicar a
  raiz exporia scripts/, docs/, prompts/, tests/ e worker/ na internet.
- Sites estáticos sem bundler não têm `import.meta.env`; este build injeta a
  WORKER_URL (variável de ambiente do Pages) em dist/js/env.js.

Configuração no Cloudflare Pages:
    Build command:           python3 scripts/build.py
    Build output directory:  dist

Uso: python3 scripts/build.py [--out dist] [--require-worker-url]
Variável de ambiente: WORKER_URL (https://...), opcional.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

from _common import MIB, PAGES_MAX_FILE_MIB, PAGES_MAX_FILES, iter_files

# Allowlist do que é publicado (relativo à raiz do repositório).
PUBLISH_FILES = ('index.html', '_headers', '_redirects', 'robots.txt')
PUBLISH_DIRS = ('css', 'js', 'pages', 'assets', 'audio', 'certificados', '.well-known')
SKIP_NAMES = {'README.md', '.gitkeep'}  # documentação de pasta não é publicada


class BuildError(Exception):
    """Falha de build com mensagem segura para exibir."""


def validate_worker_url(url: str) -> str:
    """Valida a URL do Worker: vazia (permitida) ou https:// sem aspas/espaços."""
    url = (url or '').strip()
    if not url:
        return ''
    parsed = urlparse(url)
    if parsed.scheme != 'https' or not parsed.netloc:
        raise BuildError("WORKER_URL deve começar com https:// e ter host válido.")
    if any(ch in url for ch in ('"', "'", '`', '\\', '<', '>', ' ', '\n', '\r')):
        raise BuildError("WORKER_URL contém caracteres inválidos.")
    return url.rstrip('/')


def render_env_js(worker_url: str) -> str:
    """Gera o conteúdo de js/env.js (json.dumps garante escape seguro)."""
    return (
        "// Gerado por scripts/build.py — NÃO editar manualmente.\n"
        f"globalThis.__WORKER_URL__ = {json.dumps(worker_url)};\n"
    )


def build(root: Path, out: Path, worker_url: str = '', require_worker_url: bool = False) -> int:
    """Monta `out` a partir de `root`. Retorna o número de arquivos publicados."""
    root = Path(root)
    out = Path(out)
    worker_url = validate_worker_url(worker_url)
    if require_worker_url and not worker_url:
        raise BuildError("WORKER_URL é obrigatória neste build (--require-worker-url).")
    if not (root / 'index.html').is_file():
        raise BuildError("index.html não encontrado na raiz.")

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    for name in PUBLISH_FILES:
        src = root / name
        if src.is_file():
            shutil.copy2(src, out / name)

    for folder in PUBLISH_DIRS:
        src_dir = root / folder
        if not src_dir.is_dir():
            continue
        for src in iter_files(src_dir):
            if src.name in SKIP_NAMES:
                continue
            dest = out / src.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)

    env_path = out / 'js' / 'env.js'
    env_path.parent.mkdir(parents=True, exist_ok=True)
    env_path.write_text(render_env_js(worker_url), encoding='utf-8')

    published = list(iter_files(out, skip_dirs=()))
    if len(published) > PAGES_MAX_FILES:
        raise BuildError(f"{len(published)} arquivos excedem o limite de {PAGES_MAX_FILES}.")
    for path in published:
        if path.stat().st_size / MIB > PAGES_MAX_FILE_MIB:
            raise BuildError(f"Arquivo acima de {PAGES_MAX_FILE_MIB}MiB: {path}")
    return len(published)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    parser.add_argument('--out', default='dist')
    parser.add_argument('--require-worker-url', action='store_true')
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parent.parent
    worker_url = os.environ.get('WORKER_URL') or os.environ.get('VITE_WORKER_URL') or ''
    try:
        count = build(root, root / args.out, worker_url, args.require_worker_url)
    except BuildError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    if not worker_url:
        print("AVISO: WORKER_URL não definida; o site usará o fallback estático.", file=sys.stderr)
    print(f"OK: build concluído ({count} arquivos em {args.out}/).")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
