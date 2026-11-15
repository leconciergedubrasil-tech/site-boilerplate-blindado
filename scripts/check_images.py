#!/usr/bin/env python3
"""
Valida imagens: tamanho máximo 5 MiB (recomendado) e extensões permitidas.
Fundamento: Cloudflare Pages limite 25 MiB, mas imagens devem ser otimizadas.
"""
import sys
from pathlib import Path

IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.svg', '.gif', '.avif'}
MAX_IMAGE_MB = 5  # recomendação, não limite rígido do Pages


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    assets = root / 'assets'
    warnings, errors = [], []

    if assets.exists():
        for path in assets.rglob('*'):
            if path.suffix.lower() not in IMAGE_EXTS:
                continue
            size_mb = path.stat().st_size / (1024 * 1024)
            if size_mb > 25:
                errors.append(f"Imagem excede 25MiB (Pages): {path} ({size_mb:.1f}MB)")
            elif size_mb > MAX_IMAGE_MB:
                warnings.append(f"Imagem pesada (>5MiB): {path} ({size_mb:.1f}MB). Otimize.")

    for w in warnings:
        print(f"AVISO: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
    print("OK: imagens validadas.")


if __name__ == '__main__':
    main()
