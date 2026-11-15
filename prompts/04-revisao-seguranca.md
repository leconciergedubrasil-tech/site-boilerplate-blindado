# Prompt: Revisão de segurança (CSP, SRI, headers)

## Checklist
1. **CSP** presente no `_headers` com `default-src 'self'`, `script-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`.
2. **HSTS** presente: `Strict-Transport-Security: max-age=31536000; includeSubDomains`.
3. **SRI**: todo `<script src="https://...">` ou `<link href="https://...">` tem `integrity` e `crossorigin="anonymous"`.
4. **X-Content-Type-Options**: `nosniff` presente.
5. **X-Frame-Options**: `DENY` presente.
6. **Referrer-Policy**: `strict-origin-when-cross-origin` presente.
7. **security.txt** em `/.well-known/security.txt` com contato e expiração.

## Se faltar algum
Adicionar ao `_headers` (CSP, HSTS, headers) ou ao HTML (SRI). Commitar e validar.

## Referências
- OWASP ASVS V3 (Web Frontend Security).
- MDN SRI.
- Cloudflare `_headers`.
