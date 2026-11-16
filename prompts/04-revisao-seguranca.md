# Prompt 04: Revisão de segurança (CSP, SRI, headers, Worker)

## Objetivo
Encontrar falhas de segurança antes de publicar.

## Entrada que preciso
Código do projeto; URL publicada, se houver.

## Não fazer
Não relaxar uma regra (ex.: pôr `'unsafe-inline'` na CSP) para "fazer funcionar": corrija a origem do problema.

## Passos
1. **Pages (`_headers`)**: CSP com `default-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`;
   HSTS; `X-Content-Type-Options: nosniff`; `X-Frame-Options: DENY`; `Referrer-Policy`; `Permissions-Policy`.
2. **SRI** em todo recurso externo (`integrity` + `crossorigin="anonymous"`).
3. **Worker**: CORS por lista de origens (nunca `*` nem refletir qualquer `Origin`); erros genéricos com `errorId`;
   autenticação com comparação em tempo constante; limite de tentativas; sem segredo em `[vars]`.
4. **Segredos**: procurar chaves/tokens/dumps no código e no histórico (prompt 13).
5. **security.txt** com contato e `Expires` futuro.
6. Se houver URL publicada: `python3 scripts/smoke_test.py <url>`.

## Se falhar
| Achado | Gravidade | Ação |
|---|---|---|
| Chave/senha no repositório | crítica | prompt 13, hoje |
| CORS `*` ou reflete `Origin` | alta | usar `worker/lib.js` (`corsHeaders`) |
| Falta CSP/HSTS | média | acrescentar no `_headers` |
| Falta SRI | média | `scripts/generate-sri.sh <url>` ou hospedar local |

## Exemplo (antes → depois)
`'Access-Control-Allow-Origin': origin || '*'` → `corsHeaders(origin, allowedOrigins)` (devolve `{}` se a origem não está na lista).

## Entrega
Relatório ordenado por gravidade, cada item com arquivo:linha e correção sugerida.

## Verificação
Protocolo do `00`.
