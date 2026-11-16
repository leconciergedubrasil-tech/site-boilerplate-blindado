# Prompt 01: Criar novo projeto a partir do boilerplate

## Objetivo
Inicializar um site novo sem reintroduzir os bugs clássicos.

## Entrada que preciso
Nome do projeto, domínio final (ou "ainda não"), título/descrição do site, se terá Worker/D1/R2.

## Não fazer
Não alterar `.gitattributes`, `.editorconfig`, `scripts/`, `.python-version`; no `_headers`, só o domínio do Worker na CSP.

## Passos
1. Criar o repositório a partir do template (`docs/CRIACAO-PROJETO.md`).
2. `index.html`: título, meta description, Open Graph com URLs absolutas https.
3. `css/variables.css`: cores e tipografia.
4. Se houver Worker: ajustar `ALLOWED_ORIGIN` em `worker/wrangler.toml` (por ambiente).
5. Preencher `docs/META-FINAL.md` e revisar os ADRs.
6. Rodar `STRICT_PLACEHOLDERS=1 bash scripts/run-checks.sh` (nenhum `SEU-`/`seudominio`/`SUBSTITUIR` pode restar).

## Se falhar
| Sintoma | Causa provável | Ação |
|---|---|---|
| `check_social_meta` reclama de `og:image` | URL relativa | trocar por `https://dominio/og-image.jpg` |
| `governance` lista placeholders | domínio ainda é de exemplo | substituir pelo domínio real |
| `build.py` recusa `WORKER_URL` | não é https | corrigir a variável |

## Exemplo (antes → depois)
`<meta property="og:image" content="/og-image.jpg">` → `<meta property="og:image" content="https://meusite.com.br/og-image.jpg">`

## Entrega
Lista de arquivos alterados + decisões pendentes (domínio, Worker, banco).

## Verificação
Protocolo do `00`. CI (`validate.yml`) verde no primeiro PR.
