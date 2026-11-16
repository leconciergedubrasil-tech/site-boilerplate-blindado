# Contexto do Repositório — Leia antes de qualquer tarefa

Este repositório é um **boilerplate blindado** para criação de sites/plataformas
(Cloudflare Pages + Worker + D1 + R2). Ele existe para prevenir os bugs recorrentes:
encoding corrompido, CORS, URLs quebradas, exposição de erros técnicos, PDFs/vídeos/áudio
que não sobem.

## Regras invioláveis

1. `<meta charset="UTF-8">` deve ser o primeiro elemento do `<head>`, nos primeiros 1024 bytes.
2. Nunca exibir stack trace, URL de backend ou mensagem técnica ao usuário final.
3. Todo asset deve ter slug (`[a-zA-Z0-9._-]`, preferencialmente minúsculo), sem espaços ou acentos.
4. `WORKER_URL` nunca é literal no código nem vem de localStorage: vem da variável de ambiente
   `WORKER_URL`, injetada por `scripts/build.py` em `js/env.js` (ou `import.meta.env` se houver bundler).
5. Todo recurso externo (script/style CDN) deve ter `integrity` + `crossorigin` (SRI).
6. Nenhum atributo `on*=` inline (a CSP bloqueia); use `addEventListener` / `data-*`.
7. PDFs ≤ 25 MiB. Total de arquivos ≤ 20.000. Vídeos grandes vão para R2/Stream.
8. Só `dist/` é publicado (`python3 scripts/build.py`); `scripts/`, `docs/`, `prompts/`, `tests/`
   e `worker/` nunca vão para o site.
9. Nunca commitar chaves, cookies ou tokens; nunca colá-los em chats.

## Validação obrigatória antes de qualquer commit

```bash
python3 -m unittest discover -s tests
node --test "tests/js/*.test.js"
bash scripts/run-checks.sh
```

## Referências

- OWASP ASVS 5.0 (V16.5.1, V16.5.4)
- Cloudflare Pages limits (25 MiB/arquivo)
- WCAG 2.2 AA
