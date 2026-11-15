#!/usr/bin/env python3
"""
Valida vídeos: nenhum vídeo acima de 25 MiB em assets/ (Pages não suporta).
Fundamento: Cloudflare Pages limite 25 MiB; vídeos devem ir para R2/Stream.
"""
import sys
from pathlib import Path

VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv', '.m4v'}
MAX_PAGES_MB = 25


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    errors = []
    assets = root / 'assets'
    if assets.exists():
        for path in assets.rglob('*'):
            if path.suffix.lower() in VIDEO_EXTS:
                size_mb = path.stat().st_size / (1024 * 1024)
                if size_mb > MAX_PAGES_MB:
                    errors.append(
                        f"Vídeo excede {MAX_PAGES_MB}MiB em Pages: {path} ({size_mb:.1f}MB). "
                        f"Mova para R2 ou Stream."
                    )

    if errors:
        for e in errors:
            print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
    print("OK: vídeos validados (nenhum em assets/ acima do limite).")


if __name__ == '__main__':
    main()
