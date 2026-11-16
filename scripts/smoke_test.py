#!/usr/bin/env python3
"""
Smoke test pós-deploy.

Verifica no site: GET / → 200, text/html, charset UTF-8 e os headers de
segurança (CSP, HSTS, nosniff, Referrer-Policy). Se --worker for informado,
também GET <worker>/api/ping → 200 JSON com {"ok": true}.

Fundamento: Google SRE — verificação pós-deploy e rollback por error rate.
Uso: python3 scripts/smoke_test.py https://site.pages.dev [--worker https://w.workers.dev]
         [--api-path /api/ping]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

REQUIRED_HEADERS = (
    'content-security-policy', 'strict-transport-security',
    'x-content-type-options', 'referrer-policy',
)


def fetch(url: str, timeout: int = 10) -> tuple[int, dict[str, str], bytes]:
    """GET simples; devolve (status, headers_em_minúsculas, corpo<=64KiB)."""
    request = urllib.request.Request(url, headers={'User-Agent': 'smoke-test/2.0'})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            headers = {k.lower(): v for k, v in response.headers.items()}
            return response.status, headers, response.read(65536)
    except urllib.error.HTTPError as exc:
        return exc.code, {k.lower(): v for k, v in exc.headers.items()}, b''


def check_site(base_url: str, require_security_headers: bool = True) -> list[str]:
    problems: list[str] = []
    try:
        status, headers, _ = fetch(base_url.rstrip('/') + '/')
    except Exception as exc:  # rede/DNS/timeout
        return [f"/ inacessível: {exc}"]
    if status != 200:
        problems.append(f"/ retornou {status}")
    content_type = headers.get('content-type', '').lower()
    if 'text/html' not in content_type or 'utf-8' not in content_type:
        problems.append(f"/ com Content-Type inesperado: {content_type or '(vazio)'}")
    if require_security_headers:
        for name in REQUIRED_HEADERS:
            if name not in headers:
                problems.append(f"header ausente em /: {name}")
    return problems


def check_worker(worker_url: str, api_path: str = '/api/ping') -> list[str]:
    try:
        status, headers, body = fetch(worker_url.rstrip('/') + api_path)
    except Exception as exc:
        return [f"{api_path} inacessível: {exc}"]
    problems: list[str] = []
    if status != 200:
        problems.append(f"{api_path} retornou {status}")
        return problems
    if 'application/json' not in headers.get('content-type', ''):
        problems.append(f"{api_path} sem Content-Type JSON")
    try:
        if json.loads(body.decode('utf-8')).get('ok') is not True:
            problems.append(f"{api_path} não retornou ok=true")
    except (ValueError, AttributeError):
        problems.append(f"{api_path} retornou JSON inválido")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Smoke test pós-deploy')
    parser.add_argument('base_url')
    parser.add_argument('--worker')
    parser.add_argument('--api-path', default='/api/ping')
    args = parser.parse_args(argv)
    if not args.base_url.startswith(('http://', 'https://')):
        print("ERRO: base_url deve começar com http(s)://", file=sys.stderr)
        return 2

    problems = check_site(args.base_url)
    if args.worker:
        problems += check_worker(args.worker, args.api_path)
    for problem in problems:
        print(f"FALHA: {problem}")
    if problems:
        return 1
    print("OK: smoke test completo.")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
