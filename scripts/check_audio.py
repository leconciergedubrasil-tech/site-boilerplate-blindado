#!/usr/bin/env python3
"""
Valida áudio: extensões, tamanho (≤25MiB para Pages) e presença de headers.
"""
import sys
from pathlib import Path

AUDIO_EXTS = {'.mp3', '.m4a', '.ogg', '.wav', '.flac', '.aac'}
MAX_PAGES_MB = 25


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    audio_dir = root / 'audio'
    errors = []

    if audio_dir.exists():
        for path in audio_dir.rglob('*'):
            if path.suffix.lower() not in AUDIO_EXTS:
                continue
            size_mb = path.stat().st_size / (1024 * 1024)
            if size_mb > MAX_PAGES_MB:
                errors.append(f"Áudio excede 25MiB: {path} ({size_mb:.1f}MB). Use R2.")

    # Verifica se _headers tem regras de áudio
    headers_file = root / '_headers'
    if headers_file.exists():
        content = headers_file.read_text()
        if 'audio/' not in content and '.mp3' not in content:
            errors.append("_headers não tem regras para áudio (Content-Type pode estar errado).")

    if errors:
        for e in errors:
            print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
    print("OK: áudio validado.")


if __name__ == '__main__':
    main()
