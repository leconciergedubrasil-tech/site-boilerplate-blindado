# Prompt: Manter e atualizar o boilerplate

## Objetivo
Manter o repositório base atualizado e seguro.

## Tarefas periódicas (trimestral)
1. **Atualizar `.python-version`**: verificar versão LTS mais recente no Cloudflare build image.
2. **Atualizar `.nvmrc`** (se usar Node): mesma lógica.
3. **Revisar `_headers`**: verificar se novos headers de segurança são recomendados (ex.: `Permissions-Policy`).
4. **Atualizar `scripts/`**: adicionar validações para novos bugs encontrados em projetos derivados.
5. **Atualizar `docs/LICOES-APRENDIDAS.md`**: toda vez que um bug novo for corrigido em um projeto filho, adicionar linha à tabela.

## Como validar a atualização
- Rodar `bash scripts/run-checks.sh` no boilerplate — deve passar.
- Criar um PR de teste com um erro proposital (ex.: remover `meta charset`) e confirmar que o CI falha.

## Referências
- Cloudflare build image changelog.
- `docs/LICOES-APRENDIDAS.md`.
