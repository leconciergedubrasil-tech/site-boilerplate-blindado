# Prompt 06: Migrar projeto legado para o boilerplate

## Objetivo
Adotar o boilerplate em um site existente sem quebrar o que funciona.

## Entrada que preciso
Repositório/pasta do site, como ele é publicado hoje, se há Worker/banco, o que NÃO pode mudar (URLs, textos, design).

## Não fazer
Não apagar nada nesta etapa. Não mudar o visual. Não trabalhar na branch principal.

## Passos
1. **Segurança primeiro**: branch `pre-migracao`; procurar segredos (prompt 13) e tratá-los antes de qualquer coisa.
2. **Linha de base**: copiar `scripts/` para uma pasta de apoio e rodar `bash scripts/run-checks.sh <pasta-do-site>`.
   Guardar a lista completa de falhas (é o "antes").
3. Copiar infraestrutura: `.gitattributes`, `.editorconfig`, `_headers`, `.python-version`, `.nvmrc`, `scripts/`, `tests/`.
4. Corrigir na ordem: encoding → HTML (charset, lang, SRI) → handlers inline → `WORKER_URL` (sair do localStorage) → meta sociais → `_headers`.
5. Trocar chamadas diretas ao Worker por `resilient-fetch.js` + `error-ui.js`.
6. Passar a publicar só `dist/` (`scripts/build.py`); mover o que não é do site para fora da raiz publicada.
7. Limpeza de legado: prompt 15 (separado, com aprovação).
8. Preview, `smoke_test.py`, e só então produção.

## Se falhar
| Sintoma | Ação |
|---|---|
| Muitas falhas de uma vez | corrigir por categoria, um commit por categoria |
| Página depende de `onclick` inline | trocar por `data-action` + `addEventListener`, página por página |
| Site deixa de funcionar após o build | conferir `PUBLISH_FILES`/`PUBLISH_DIRS` em `scripts/build.py` |

## Entrega
Tabela "antes → depois" das validações, lista de arquivos alterados e o que ficou pendente.

## Verificação
Protocolo do `00` + preview testado manualmente nas páginas principais.
