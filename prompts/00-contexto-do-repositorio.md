# Contexto do Repositório — Leia antes de qualquer tarefa

Este repositório é um **boilerplate blindado** para criação de sites/plataformas
(Cloudflare Pages + Worker + D1 + R2). Ele existe para prevenir os bugs recorrentes:
encoding corrompido, CORS, URLs quebradas, exposição de erros técnicos, PDFs/vídeos/áudio
que não sobem.

## Regras invioláveis

1. `<meta charset="UTF-8">` deve ser o primeiro elemento do `<head>`, nos primeiros 1024 bytes.
2. Nunca exibir stack trace, URL de backend ou mensagem técnica ao usuário final.
3. Todo asset deve ter slug (`[a-zA-Z0-9._-]`), sem espaços ou acentos.
4. `WORKER_URL` vem de `import.meta.env`, nunca de localStorage ou hardcoded.
5. Todo recurso externo (script/style CDN) deve ter `integrity` (SRI).
6. PDFs ≤ 25 MiB. Total de arquivos ≤ 20.000.

## Validação obrigatória antes de qualquer commit

```bash
bash scripts/run-checks.sh
```

## Referências

- OWASP ASVS 5.0 (V16.5.1, V16.5.4)
- Cloudflare Pages limits (25 MiB/arquivo)
- WCAG 2.2 AA
