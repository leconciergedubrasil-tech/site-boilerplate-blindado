# ADR 0001: Stack inicial (Cloudflare Pages + Worker + D1 + R2)

## Status
Accepted

## Contexto
Sites estáticos com backend leve, baixo custo e egress previsível. Bugs recorrentes dos
projetos anteriores: encoding, CORS, URLs de backend expostas, mídia que não sobe.
(Este ADR é o ponto de partida; em cada projeto derivado, revise e registre desvios.)

## Alternativas consideradas
- Vercel/Netlify: ótimo DX, mas limites de banda/egress e funções mais caros em mídia pesada.
- Supabase/Firebase: backend pronto, porém acoplamento a um provedor e modelo de dados próprio.
- Cloudflare Pages + Worker + D1 + R2: egress zero no R2, edge global, tudo no mesmo painel.

## Decisão
Cloudflare Pages (estático, saída `dist/`), Worker em `worker/` (API), D1 (dados), R2 (mídia).

## Consequências
- Limite de 25 MiB por arquivo e 20.000 arquivos no Pages → mídia pesada vai para R2/Stream.
- `_headers` não vale para respostas do Worker → headers de segurança vivem em `worker/lib.js`.
- `vars` e bindings do `wrangler.toml` não são herdados entre ambientes → declarar em cada `[env.*]`.
- Node 22 sai de suporte em 30/04/2027 → planejar a migração do `.nvmrc` (prompts/07).

## Referências
- Cloudflare Pages: limits, build image, `_headers`.
- Cloudflare Workers: wrangler environments.
