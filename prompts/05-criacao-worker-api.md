# Prompt: Criar Worker/API para o projeto

## Objetivo
Evoluir o Worker em `worker/` (já inclui `/api/ping`, CORS por allowlist, headers de segurança
e erro genérico), seguindo o padrão do boilerplate.

## Requisitos
1. **Configuração**: `worker/wrangler.toml`. `vars` e bindings (D1/R2) NÃO são herdados:
   declarar em cada `[env.staging]` e `[env.production]`. Segredos via `wrangler secret put`.
2. **CORS**: `ALLOWED_ORIGIN` explícito por ambiente (nunca `*`); lógica em `worker/lib.js`.
3. **Erros**: handler global em `worker/index.js` retorna `{ error: "Algo deu errado.", errorId }`
   — nunca stack trace (OWASP ASVS V16.5.1).
4. **Headers de segurança**: definidos no código (`SECURITY_HEADERS`); o `_headers` do Pages não
   se aplica a respostas do Worker.
5. **Testes**: adicionar casos em `tests/js/worker.test.js` para cada rota nova.
6. **Smoke test**: `python3 scripts/smoke_test.py <site> --worker <worker-url>`.

## Critérios de aceitação
- [ ] `node --test "tests/js/*.test.js"` passa.
- [ ] `npx wrangler deploy --config worker/wrangler.toml --env staging` funciona.
- [ ] Erro forçado retorna mensagem genérica (não stack trace).

## Referências
- Cloudflare Workers: wrangler environments, D1, R2.
- OWASP ASVS V16.5.1 e V16.5.4.
