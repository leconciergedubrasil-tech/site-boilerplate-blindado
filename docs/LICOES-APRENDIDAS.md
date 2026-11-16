# Lições Aprendidas → Regras do Boilerplate

| Bug real | Causa raiz | Regra que previne | Implementação |
|---|---|---|---|
| Acentos corrompidos | Falta de validação UTF-8 no build | Todo build valida encoding | `scripts/check_encoding.py` + CI |
| "Worker URL não configurada" na tela | Acoplamento frontend/backend sem fallback | Frontend nunca mostra erro cru | `js/error-ui.js` + `resilient-fetch.js` |
| URLs quebradas com espaços/acentos | Nomes de arquivo sem slug | Assets exigem slug `[a-zA-Z0-9._-]` | `scripts/check_assets.py` |
| CORS intermitente | Configuração espalhada (localStorage + hardcoded) | WORKER_URL de variável de ambiente única | `js/config.js` + env do Pages |
| Deploy quebrou produção sem aviso | Sem smoke test pós-deploy | Todo deploy roda smoke test | `scripts/smoke_test.py` + checklist |
| Vídeo não toca | Arquivo >25 MiB no Pages | Vídeos vão para R2/Stream | `scripts/check_video.py` + `docs/MIDIA.md` |
| Áudio para após segundos | Cloudflare modifica byte stream / Content-Type errado | Headers explícitos para áudio | `_headers` + `scripts/check_audio.py` |
| PDF não sobe | Arquivo >25 MiB no Pages | PDFs grandes vão para R2 | `scripts/check_assets.py` + `docs/MIDIA.md` |
| Link social sem preview | Falta `og:image` absoluto | Open Graph completo obrigatório | `scripts/check_social_meta.py` |
| Backup agendado deixou de rodar sem ninguém perceber | `schedule` do GitHub é best-effort | Detectar atraso sem bloquear o backup + issue; monitor externo | `backup.yml` + `docs/BACKUP.md` |
| Backup com chave B2 que podia apagar tudo | Chave criada com permissões amplas | Script recusa chave com `deleteFiles` etc. | `backup_hibrido.py` (API B2 v3) |
| Restore drill "passando" sem provar nada | Comparava com o `assets/` atual, ignorando os hashes | PASS exige manifesto SHA-256 íntegro | `restore_drill.py` |
| Scripts/docs/prompts publicados no site | Pages publicando a raiz do repositório | Só `dist/` é publicado | `scripts/build.py` |
| `WORKER_URL` nunca chegava ao site estático | `import.meta.env` só existe com bundler | Build injeta `js/env.js` | `scripts/build.py` + `js/config.js` |
| Staging sem banco/vars | Bindings e `vars` do wrangler não são herdados | Redeclarar em cada `[env.*]` | `worker/wrangler.toml` |
| Mensagem de erro podia injetar HTML | `innerHTML` com texto variável | Montar DOM com `textContent` | `js/error-ui.js` |
| POST repetido em retry | Retry cego em qualquer método | Só GET/HEAD e erros transitórios | `js/resilient-fetch.js` |
| Teste JS não rodava no Node 22 | `node --test <diretório>` não é aceito | Usar glob `"tests/js/*.test.js"` | `validate.yml` + docs |

## ⚠️ Nota crítica: `_headers` não se aplica a Functions

O arquivo `_headers` do Cloudflare Pages **só é aplicado a assets estáticos**. Se o seu Worker (Pages Function) servir HTML ou JSON, os headers de segurança (CSP, HSTS, X-Frame-Options) **não serão aplicados automaticamente**.

**Regra:** se o Worker servir conteúdo, os headers de segurança devem ser definidos **dentro do código do Worker**, não no `_headers`.

Exemplo no Worker:

```javascript
export default {
  async fetch(request, env) {
    const response = new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
    response.headers.set('Content-Security-Policy', "default-src 'self'; ...");
    response.headers.set('Strict-Transport-Security', 'max-age=31536000; includeSubDomains');
    return response;
  }
}
```

Referência: Cloudflare Pages docs — `_headers` applies to static assets only.
