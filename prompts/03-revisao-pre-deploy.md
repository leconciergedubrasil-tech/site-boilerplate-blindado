# Prompt: Revisão pré-deploy

## Checklist
1. **Encoding**: `python3 scripts/check_encoding.py` → OK.
2. **HTML**: `python3 scripts/check_html.py` → OK (charset, lang, SRI).
3. **URLs**: `python3 scripts/check_worker_url.py` → OK (sem localhost/HTTP/hardcoded).
4. **Assets**: `python3 scripts/check_assets.py` → OK (slugs, PDFs ≤ 25 MB).
5. **Erros ao usuário**: Nenhuma tela exibe URL de Worker, stack trace ou mensagem técnica.
6. **Fallback**: Se o Worker falhar, a UI mostra skeleton ou "Conteúdo temporariamente indisponível" (OWASP ASVS V16.5.1).
7. **CI verde** no PR.

## Se qualquer item falhar
Não promover para produção. Corrigir, commitar, aguardar CI verde novamente.

## Referências
- OWASP ASVS V16.5.1 (erros genéricos).
- `docs/CHECKLIST-DEPLOY.md`.
