#!/usr/bin/env bash
# Uso: ./generate-sri.sh https://cdn.exemplo.com/lib.js
# Imprime o hash SHA-384 em base64 para usar no atributo integrity="sha384-<hash>".
set -euo pipefail
curl -s "$1" | openssl dgst -sha384 -binary | openssl base64 -A
