# Prompt 05: Criar ou evoluir o Worker (API)

## Objetivo
Evoluir `worker/` (já tem `/api/ping`, CORS por lista, headers de segurança e erro genérico).

## Entrada que preciso
Rotas desejadas, quais precisam de login, se usam D1/R2, origens permitidas por ambiente.

## Não fazer
Não usar `*` no CORS; não devolver `err.message` ao cliente; não pôr segredo em `[vars]`.

## Passos
1. Configuração em `worker/wrangler.toml`. `vars` e bindings (D1/R2) **não são herdados**: declarar em
   `[env.staging]` e `[env.production]`. Segredos: `wrangler secret put`.
2. Lógica nova em `worker/lib.js` (testável sem runtime); `worker/index.js` só liga o handler global.
3. Toda rota: validar método, validar entrada, resposta via `jsonResponse` (traz headers de segurança).
4. Consultas D1 sempre com `.bind()`; nunca concatenar texto do usuário em SQL.
5. Rotas protegidas: comparação de segredo em tempo constante e limite de tentativas.
6. Um teste em `tests/js/worker.test.js` para cada rota: caminho feliz, método errado, origem não permitida, erro forçado.
7. `python3 scripts/smoke_test.py <site> --worker <worker-url>` após o deploy.

## Se falhar
| Sintoma | Causa | Ação |
|---|---|---|
| Staging sem banco | binding não repetido no `[env.*]` | redeclarar |
| CORS bloqueia no navegador | origem fora de `ALLOWED_ORIGIN` | incluir a origem exata (sem barra final) |
| Resposta sem CSP/HSTS | usou `new Response` direto | usar `jsonResponse` |

## Exemplo (antes → depois)
`catch (e) { return new Response(e.stack) }` → `catch (e) { console.error(id, e.message); return genericErrorResponse(id) }`

## Entrega
Arquivos alterados, rotas novas com exemplo de `curl`, segredos que o dono precisa cadastrar.

## Verificação
Protocolo do `00` + `npx wrangler deploy --config worker/wrangler.toml --env staging` e erro forçado devolve mensagem genérica.
