# worker/

Backend opcional (Cloudflare Worker). Rotas: `GET /api/ping` → `{ "ok": true, "environment": "..." }`.

- `lib.js` — lógica pura e testada (CORS por allowlist, headers de segurança, erro genérico).
- `index.js` — entrada; captura qualquer exceção e responde só com `errorId`.
- `wrangler.toml` — `vars` e bindings precisam ser repetidos em cada `[env.*]`.

Os headers do `_headers` do Pages **não** valem para respostas do Worker; eles estão em `lib.js`.
Backup automático **não** roda aqui: é feito pelo GitHub Actions (`.github/workflows/backup.yml`).
