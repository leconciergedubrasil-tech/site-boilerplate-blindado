# Prompt: Criar novo projeto a partir do boilerplate

## Objetivo
Inicializar um novo site usando este repositório como base, sem reintroduzir os bugs clássicos.

## Passos
1. Fork/clone do repositório.
2. Personalizar `index.html`: título, meta description, Open Graph.
3. Personalizar `css/variables.css`: cores e tipografia do projeto.
4. Criar páginas em `pages/` (se aplicável).
5. **NÃO alterar**: `.gitattributes`, `.editorconfig`, `_headers`, `scripts/`, `.python-version`.

## Critérios de aceitação
- [ ] `bash scripts/run-checks.sh` → OK
- [ ] CI (validate.yml) verde no primeiro PR

## Referências
- `docs/LICOES-APRENDIDAS.md` para o mapeamento bug → regra.
