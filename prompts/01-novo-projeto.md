# Prompt: Criar novo projeto a partir do boilerplate

## Objetivo
Inicializar um novo site usando este repositório como base, sem reintroduzir os bugs clássicos.

## Passos
1. Criar o repositório a partir do template (ver `docs/CRIACAO-PROJETO.md`).
2. Personalizar `index.html`: título, meta description, Open Graph (URLs absolutas https).
3. Personalizar `css/variables.css`: cores e tipografia do projeto.
4. Criar páginas em `pages/` (se aplicável).
5. **NÃO alterar**: `.gitattributes`, `.editorconfig`, `_headers` (exceto o domínio do Worker na CSP),
   `scripts/`, `.python-version`.
6. Antes do deploy, rodar `STRICT_PLACEHOLDERS=1 bash scripts/run-checks.sh` (nenhum `SEU-`/`seudominio` pode restar).

## Critérios de aceitação
- [ ] `python3 -m unittest discover -s tests` e `node --test "tests/js/*.test.js"` → OK
- [ ] `bash scripts/run-checks.sh` → OK
- [ ] CI (validate.yml) verde no primeiro PR

## Referências
- `docs/LICOES-APRENDIDAS.md` para o mapeamento bug → regra.
