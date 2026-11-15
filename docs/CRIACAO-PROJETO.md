# Criação de Projeto — Passo a Passo com Raciocínio

## Passo 1: Criar repositório no GitHub a partir do template
1. No GitHub, acesse o repositório `site-boilerplate`.
2. Clique em **"Use this template"** → **"Create a new repository"**.
3. Nome do projeto, **Private**, **Create repository from template**.

Alternativa via CLI:

```bash
gh repo create <projeto> --private --clone
cd <projeto>
```

## Passo 2: Clonar e personalizar
```bash
git clone <url-do-novo-repo>
cd <nome-do-novo-repo>
```

Personalizar apenas:
- `index.html` (título, meta description, Open Graph)
- `css/variables.css` (cores, tipografia)

**NÃO alterar:** `.gitattributes`, `.editorconfig`, `_headers`, `scripts/`, `.python-version`.

## Passo 3: Registrar decisões iniciais (ADR)
Criar `docs/adr/0001-stack-inicial.md` seguindo `docs/adr/0000-template.md`, com:
- Contexto do projeto (o que é, para quem)
- Decisões tomadas (Cloudflare Pages + R2 + D1?)
- Alternativas consideradas (Vercel? Netlify? Supabase?)
- Justificativa (custo, egress, familiaridade)
- Consequências (limites de 25 MiB, necessidade de R2 para mídia)

ADR é append-only: se uma decisão mudar, cria-se um novo ADR e marca-se o antigo como `Superseded`.

## Passo 4: Configurar serviços externos

### 4.1 Cloudflare Pages
- Workers & Pages → Create application → Pages → Import Git repository
- Build command: `exit 0`
- Build output directory: `/` (raiz do projeto)
- Framework preset: None

### 4.2 Backblaze B2 (backup)
- Criar bucket: `<projeto>-backups`
- Criar Application Key restrita ao bucket:
  - Allow List All Bucket Names: ✅ marcado (obrigatório para rclone)
  - Type of Access: Read and Write
  - File name prefix: vazio
  - Duration: vazio
- Anotar keyID e applicationKey (aparece uma vez). **Nunca colar em chat ou commitar.**

### 4.3 rclone local
```bash
rclone config
# n → nome: b2 → storage: b2 → account: keyID → key: applicationKey
rclone lsd b2:   # deve listar o bucket
```

### 4.4 R2 (mídia e backups opcionais)
```bash
npx wrangler r2 bucket create <projeto>-midia
```

## Passo 5: Entender a diferença entre vars, secrets e build vars

| Tipo | Onde fica | Para quê | Exemplo |
|---|---|---|---|
| `[vars]` | `wrangler.toml` | Configuração pública, não sensível | `ENVIRONMENT=production` |
| Secrets | `wrangler secret put` ou dashboard | Dados sensíveis usados pelo Worker em runtime | Chave de API externa |
| Build vars | Dashboard do Pages → Settings → Environment variables | Valores usados no momento do build | `WORKER_URL` |

**Regra:** nunca colocar secrets em `[vars]` do `wrangler.toml`. O arquivo vai para o Git e a chave vaza.

## Passo 6: Configurar secrets no GitHub (para backup)
Settings → Secrets and variables → Actions:
- `B2_KEY_ID` = keyID do Backblaze
- `B2_APP_KEY` = applicationKey do Backblaze
- `TERABOX_COOKIE` = cookie de sessão (somente se usar TeraBox no workflow)

## Passo 7: Primeiro commit e deploy
```bash
bash scripts/run-checks.sh   # validações locais
git add .
git commit -m "feat: projeto inicial + ADR 0001"
git push -u origin main
```
O Cloudflare Pages faz deploy automático. O GitHub Actions roda `validate.yml`.

## Passo 8: Validar backup
```bash
python3 scripts/backup_hibrido.py <projeto>
python3 scripts/restore_drill.py <projeto> <timestamp>
```
Resultado esperado: PASS ✅

## Passo 9: Documentar o norte do projeto
- Preencher `docs/META-FINAL.md` (propósito, fora de escopo, critérios de sucesso).
- Garantir que todas as decisões relevantes tenham ADR.
