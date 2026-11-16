# Checklist de Deploy — Cloudflare Pages

## Configuração do Pages (uma vez por projeto)

| Campo | Valor |
|---|---|
| **Framework preset** | None |
| **Build command** | `python3 scripts/build.py` |
| **Build output directory** | `dist` |
| **Variável** | `WORKER_URL` (https://…) — opcional se o site for 100% estático |
| **Node / Python** | Definidos por `.nvmrc` / `.python-version` (ou `NODE_VERSION` / `PYTHON_VERSION`) |

## Pré-PR (local)
- [ ] `python3 -m unittest discover -s tests` → OK
- [ ] `node --test "tests/js/*.test.js"` → OK
- [ ] `bash scripts/run-checks.sh` → OK (`STRICT_PLACEHOLDERS=1` antes do primeiro deploy)
- [ ] `python3 scripts/build.py` → OK e `dist/` não contém `scripts/`, `docs/`, `prompts/`, `tests/`, `worker/`

## PR
- [ ] CI (`validate.yml`) verde
- [ ] Preview do Cloudflare Pages acessível
- [ ] `python3 scripts/smoke_test.py https://<preview>.pages.dev [--worker https://<worker>.workers.dev]`

## Promoção para produção
- [ ] Merge na `main`; deploy automático concluído
- [ ] `python3 scripts/smoke_test.py https://SEU-SITE.pages.dev --worker https://SEU-WORKER.workers.dev` → OK
- [ ] Se falhar: rollback imediato no dashboard do Pages

## Pós-deploy
- [ ] `curl -I https://SEU-SITE.pages.dev` mostra CSP, HSTS, nosniff e Referrer-Policy
      (o smoke test já verifica; confira também o `Content-Type` com charset)
- [ ] Headers de segurança das respostas do Worker vêm do código (`worker/lib.js`), não do `_headers`
- [ ] Verificar um áudio e um PDF reais no site publicado

## Referências
- Google SRE: canary + rollback por error rate
- OWASP ASVS V16.5.2: graceful degradation
- Cloudflare Pages: `_headers` só vale para assets estáticos (máx. 100 regras, 2.000 caracteres por linha)
