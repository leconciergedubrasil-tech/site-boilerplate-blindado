#!/usr/bin/env bash
set -euo pipefail
DIR="${1:-.}"
python3 scripts/check_encoding.py "$DIR"
python3 scripts/check_worker_url.py "$DIR"
python3 scripts/check_assets.py "$DIR"
python3 scripts/check_html.py "$DIR"
python3 scripts/check_video.py "$DIR"
python3 scripts/check_images.py "$DIR"
python3 scripts/check_audio.py "$DIR"
python3 scripts/check_social_meta.py "$DIR"
echo "OK: todas as validações passaram."
