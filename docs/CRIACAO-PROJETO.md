# Criação de Projeto — Passo a Passo com Raciocínio

## Passo 0 (uma vez): publicar o boilerplate como template
No GitHub, no repositório `site-boilerplate`: Settings → marcar **Template repository**.
Sem isso o botão "Use this template" não aparece.

## Passo 1: Criar o repositório do projeto a partir do template
1. No `site-boilerplate`, clique em **"Use this template"** → **"Create a new repository"**.
2. Nome do projeto, **Private**, **Create repository from template**.

Alternativa via CLI:
```bash
gh repo create <projeto> --private --template <usuario>/site-boilerplate --clone
cd <projeto>
```

## Passo 2: Clonar e personalizar
Personalizar apenas:
- `index.html` (título, meta description, Open Graph com URLs absolutas https)
- `css/variables.css` (cores, tipografia)
- Domínio do Worker em `connect-src` do `_headers`; `ALLOWED_ORIGIN` em `worker/wrangler.toml`

**NÃO alterar:** `.gitattributes`, `.editorconfig`, `scripts/`, `.python-version`.

## Passo 3: Registrar decisões iniciais (ADR)
Revisar `docs/adr/0001` a `0003` e criar novos ADRs a partir de `docs/adr/0000-template.md`.
ADR é append-only: se uma decisão mudar, cria-se um novo ADR e marca-se o antigo como `Superseded`.

## Passo 4: Configurar serviços externos

### 4.1 Cloudflare Pages
Workers & Pages → Create application → Pages → Import Git repository:

| Campo | Valor |
|---|---|
| Framework preset | None |
| Build command | `python3 scripts/build.py` |
| Build output directory | `dist` |
| Variável de ambiente | `WORKER_URL` = `https://seu-worker.workers.dev` (https obrigatório) |

O build publica **somente** `dist/` (sem `scripts/`, `docs/`, `prompts/`, `tests/`, `worker/`) e
gera `dist/js/env.js` com a `WORKER_URL`. Node/Python vêm do `.nvmrc` e `.python-version`.

### 4.2 Backblaze B2 (backup)
- Criar bucket (nome globalmente único) e a Application Key restrita (ver `docs/BACKUP.md`).
- **Nunca colar a chave em chat ou commitar.**

### 4.3 rclone local
```bash
rclone config      # n → nome: b2 → storage: b2 → account: keyID → key: applicationKey
rclone lsd b2:     # deve listar o bucket
```

### 4.4 R2 (mídia)
```bash
npx wrangler r2 bucket create <projeto>-midia
```

## Passo 5: vars, secrets e build vars

| Tipo | Onde fica | Para quê | Exemplo |
|---|---|---|---|
| `[vars]` | `worker/wrangler.toml` (repetido em cada `[env.*]`) | Configuração pública | `ENVIRONMENT`, `ALLOWED_ORIGIN` |
| Secrets | `wrangler secret put` ou dashboard | Dados sensíveis do Worker em runtime | Chave de API externa |
| Build vars | Pages → Settings → Environment variables | Valores usados no build do site | `WORKER_URL` |

**Regra:** nunca colocar secrets em `[vars]`. O arquivo vai para o Git e a chave vaza.

## Passo 6: Secrets/variables no GitHub (backup)
Settings → Secrets and variables → Actions:
- Secrets: `B2_KEY_ID`, `B2_APP_KEY` (+ `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` se usar D1)
- Variables: `B2_BUCKET`, `D1_DATABASE` (opcional)

## Passo 7: Validar e fazer o primeiro deploy
```bash
python3 -m unittest discover -s tests
node --test "tests/js/*.test.js"
STRICT_PLACEHOLDERS=1 bash scripts/run-checks.sh   # nenhum placeholder pode restar
git add . && git commit -m "feat: projeto inicial" && git push -u origin main
```
O Cloudflare Pages faz o deploy; o GitHub Actions roda `validate.yml`.

## Passo 8: Validar backup
```bash
python3 scripts/backup_hibrido.py <projeto> --bucket <bucket> --dry-run   # só local
python3 scripts/backup_hibrido.py <projeto> --bucket <bucket>             # envia ao B2
python3 scripts/restore_drill.py <projeto> <timestamp> --bucket <bucket>  # PASS ✅
```

## Passo 9: Documentar o norte do projeto
Preencher `docs/META-FINAL.md` (propósito, fora de escopo, critérios de sucesso) e manter os ADRs em dia.
