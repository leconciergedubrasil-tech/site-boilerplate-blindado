# site-boilerplate

Repositório base para criar sites/plataformas blindados contra os bugs recorrentes:
encoding corrompido, CORS, URLs quebradas, PDFs/vídeos/áudios que não sobem,
erros técnicos expostos, links sociais sem preview e falta de backup.

## Como usar
1. No GitHub: **Use this template** → criar novo repositório privado.
2. Clone e personalize `index.html` e `css/variables.css`.
3. Rode `bash scripts/run-checks.sh` antes do primeiro commit.
4. Siga `docs/CRIACAO-PROJETO.md` e `docs/CHECKLIST-DEPLOY.md`.
5. Com IA (Claude, DeepSeek etc.): aponte para `prompts/00-contexto-do-repositorio.md`.

## O que NÃO editar
- `.gitattributes`, `.editorconfig` (encoding na origem)
- `_headers` (charset + security headers)
- `scripts/` (validações de CI)

## Estrutura
- `scripts/` — validações Python (stdlib), backup, restore drill
- `prompts/` — instruções versionadas para IA (00 a 12)
- `docs/` — operação, backup, mídia, segurança, ADRs
- `.github/workflows/` — `validate.yml` (CI) e `backup.yml` (backup semanal)

## Fundamentação
- ISO/IEC 25010: Reliability, Security, Maintainability
- OWASP ASVS V16.5: error handling e graceful degradation
- Google SRE: canary e rollback
- Chrome/Lighthouse: charset nos primeiros 1024 bytes
- Cloudflare Pages: `_headers`, `_redirects`, `wrangler.toml`

## Limites Cloudflare Pages
- 25 MB por arquivo
- 20.000 arquivos por site
- 2.000 redirects estáticos / 100 dinâmicos

## Runtime
Nunca dependa da versão padrão do build image. Fixe via `.nvmrc` e `.python-version` (ou `NODE_VERSION` / `PYTHON_VERSION`).

## SRI
Todo `<script>` ou `<link rel="stylesheet">` externo DEVE ter `integrity` + `crossorigin="anonymous"`. Use `scripts/generate-sri.sh <url>`.

## Segurança de lançamento
Antes de colocar o site no ar, siga `docs/CHECKLIST-SEGURANCA-LANCAMENTO.md`
(DNS, MFA, SPF/DKIM/DMARC, monitoramento).

## Nota sobre headers
O `_headers` só se aplica a assets estáticos. Se o Worker servir conteúdo,
os headers de segurança devem ser definidos no código do Worker.
Ver `docs/LICOES-APRENDIDAS.md`.

## Backup
B2 (primário, semanal, automático) + TeraBox (secundário, manual). Ver `docs/BACKUP.md`.
**Nunca** commitar chaves, cookies ou tokens.
