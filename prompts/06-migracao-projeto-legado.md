# Prompt: Migrar projeto legado para o boilerplate

## Objetivo
Adotar o boilerplate em um site existente sem quebrar funcionalidade.

## Passos
1. **Backup**: branch `pre-migracao` no repositório antigo.
2. **Copiar infraestrutura**: `.gitattributes`, `.editorconfig`, `_headers`, `.python-version`, `scripts/`.
3. **Rodar validações no código antigo**:
   ```bash
   python3 scripts/check_encoding.py .
   python3 scripts/check_html.py .
   ```
4. Corrigir erros encontrados (encoding primeiro, depois HTML).
5. Adicionar fallback: substituir chamadas diretas ao Worker por `resilient-fetch.js` + `error-ui.js`.
6. Smoke test: configurar `scripts/smoke_test.py` com as rotas do projeto antigo.

## Critérios de aceitação
- [ ] Todas as validações Python passam no código legado.
- [ ] Nenhuma tela exibe erro técnico ao usuário.
- [ ] Deploy em preview testado antes de produção.

## Referências
- `docs/LICOES-APRENDIDAS.md`.
- `docs/CHECKLIST-DEPLOY.md`.
