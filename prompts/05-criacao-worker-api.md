# Prompt: Criar Worker/API para o projeto

## Objetivo
Criar um Cloudflare Worker que sirva como backend, seguindo o padrão do boilerplate.

## Requisitos
1. **Configuração**: `wrangler.toml` com `[env.staging]` e `[env.production]`, bindings D1/R2 separados.
2. **CORS**: configurar `Access-Control-Allow-Origin` explicitamente (não usar `*` em produção).
3. **Erros**: handler global que retorna `{ error: "Algo deu errado.", errorId: "uuid" }` — nunca stack trace (OWASP ASVS V16.5.1).
4. **Handler de último recurso**: registrar `process.on('uncaughtException')` ou equivalente para Workers (ASVS V16.5.4).
5. **Smoke test**: adicionar rotas testáveis (`/api/ping`) ao `scripts/smoke_test.py`.

## Critérios de aceitação
- [ ] `wrangler deploy --env staging` funciona.
- [ ] `python3 scripts/smoke_test.py https://staging.workers.dev` → OK.
- [ ] Erro forçado retorna mensagem genérica (não stack trace).

## Referências
- Cloudflare Workers docs: `wrangler.toml`, D1, R2.
- OWASP ASVS V16.5.1 e V16.5.4.
