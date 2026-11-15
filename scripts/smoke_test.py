#!/usr/bin/env python3
"""
Smoke test pós-deploy: status, content-type e corpo.
Fundamento: Google SRE — canary e rollback por error rate.
Uso: python3 scripts/smoke_test.py https://seu-site.pages.dev
"""
import sys
import json
import urllib.request
import urllib.error

ROUTES = [
    ('/api/ping', 'application/json', b'"ok"'),
    ('/api/articles', 'application/json', b'['),
    ('/api/videos', 'application/json', b'['),
]


def test_route(base_url: str, route: str, expected_ct: str, expected_body_prefix: bytes) -> bool:
    url = base_url.rstrip('/') + route
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'smoke-test/1.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            status = resp.status
            ct = resp.headers.get('Content-Type', '')
            body = resp.read(8192)
    except urllib.error.HTTPError as e:
        print(f"FALHA: {route} → HTTP {e.code}")
        return False
    except Exception as e:
        print(f"FALHA: {route} → {e}")
        return False

    if status != 200:
        print(f"FALHA: {route} → status {status}")
        return False
    if expected_ct not in ct:
        print(f"FALHA: {route} → content-type '{ct}' (esperado '{expected_ct}')")
        return False
    if expected_body_prefix not in body:
        print(f"FALHA: {route} → corpo não contém prefixo esperado")
        return False
    print(f"OK: {route} → 200, {ct}")
    return True


def main():
    base_url = sys.argv[1] if len(sys.argv) > 1 else 'https://SEU-SITE.pages.dev'
    results = [test_route(base_url, r, ct, body) for r, ct, body in ROUTES]
    if not all(results):
        sys.exit(1)
    print("OK: smoke test completo.")


if __name__ == '__main__':
    main()
