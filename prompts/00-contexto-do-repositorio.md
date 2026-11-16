# Contexto do Repositório — leia antes de qualquer tarefa

Este repositório é um **boilerplate blindado** para sites/plataformas
(Cloudflare Pages + Worker + D1 + R2). Existe para prevenir bugs recorrentes:
encoding corrompido, CORS, URLs quebradas, erros técnicos expostos, PDFs/vídeos/áudio que não sobem,
segredos vazados e falta de backup.

## Regras invioláveis (fonte única — os outros prompts só apontam para cá)

1. `<meta charset="UTF-8">` é o primeiro elemento do `<head>`, nos primeiros 1024 bytes.
2. Nunca exibir stack trace, URL de backend ou mensagem técnica ao usuário final.
3. Todo asset tem slug (`[a-zA-Z0-9._-]`, preferencialmente minúsculo), sem espaços ou acentos.
4. `WORKER_URL` nunca é literal no código nem vem de localStorage: vem da variável de ambiente
   `WORKER_URL`, injetada por `scripts/build.py` em `js/env.js` (ou `import.meta.env` com bundler).
5. Todo recurso externo (script/style CDN) tem `integrity` + `crossorigin` (SRI).
6. Nenhum atributo `on*=` inline (a CSP bloqueia); use `addEventListener` / `data-*`.
7. PDFs, imagens, áudio e vídeo ≤ 25 MiB por arquivo; ≤ 20.000 arquivos. Vídeos grandes vão para R2/Stream.
8. Só `dist/` é publicado (`python3 scripts/build.py`); `scripts/`, `docs/`, `prompts/`, `tests/`
   e `worker/` nunca vão para o site.
9. Nunca commitar nem colar em chats chaves, cookies, tokens, senhas ou dumps de banco.
10. CORS por lista de origens permitidas; nunca `*`.

## Protocolo de trabalho (vale para todos os prompts)

1. **Entender antes de mexer**: leia os arquivos envolvidos e rode `bash scripts/run-checks.sh` para
   ter a linha de base (o que já falhava antes de você tocar).
2. **Mudança mínima**: altere só o necessário para a tarefa. Não reformate, não renomeie, não apague
   arquivos que ninguém pediu. Nunca edite `scripts/`, `.gitattributes` ou `.editorconfig` sem pedido explícito.
3. **Inconsistência ou dúvida**: não "conserte por conta própria" — descreva e proponha, e espere a decisão.
4. **Verificar com evidência**: rode os comandos abaixo e cole a saída real. Não escreva "deve funcionar".
5. **Entregar** no formato do prompt (patch, lista de arquivos alterados ou relatório) com o que
   mudou, o que ficou pendente e o que precisa de decisão humana.

## Verificação padrão (rodar antes de dizer "concluído")

```bash
python3 -m unittest discover -s tests
node --test "tests/js/*.test.js"
bash scripts/run-checks.sh
```
Só está concluído quando os três passam. Se algo falhar por motivo que você não pode resolver, diga qual e por quê.

## Referências
- OWASP ASVS 5.0 (V16.5.1, V16.5.4) · Cloudflare Pages limits · WCAG 2.2 AA
- `docs/LICOES-APRENDIDAS.md`
