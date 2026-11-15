# Checklist de Deploy — Cloudflare Pages

## Configuração do Pages (fazer uma vez por projeto)
No dashboard do Cloudflare Pages, ao importar o repositório:

| Campo | Valor |
|---|---|
| **Framework preset** | None |
| **Build command** | `exit 0` |
| **Build output directory** | `/` (raiz do projeto) |
| **Node version** | Definida pelo `.nvmrc` (ou `NODE_VERSION` nas env vars) |
| **Python version** | Definida pelo `.python-version` (ou `PYTHON_VERSION`) |

## Pré-PR (local)
- [ ] `bash scripts/run-checks.sh` → OK
- [ ] Testar no preview local (sem erros de console)
- [ ] `index.html` tem `<meta charset>` nos primeiros 1024 bytes

## PR
- [ ] CI (`validate.yml`) verde
- [ ] Preview do Cloudflare Pages acessível
- [ ] Smoke test no preview: `python3 scripts/smoke_test.py https://preview.pages.dev` (se houver Worker)

## Promoção para produção
- [ ] Merge na `main`
- [ ] Deploy automático concluído
- [ ] `python3 scripts/smoke_test.py https://SEU-SITE.pages.dev` → OK
- [ ] Se falhar: rollback imediato no dashboard do Pages

## Pós-deploy
- [ ] Verificar que headers de segurança estão ativos: `curl -I https://SEU-SITE.pages.dev`
- [ ] Confirmar `Content-Security-Policy` e `Strict-Transport-Security` na resposta
- [ ] Se o Worker servir conteúdo: confirmar que headers estão no código do Worker (não só no `_headers`)

## Referências
- Google SRE: canary + rollback por error rate
- OWASP ASVS V16.5.2: graceful degradation
- Cloudflare Pages: `_headers` só para assets estáticos
