# Prompt: Manter e atualizar o boilerplate

## Objetivo
Manter o repositório base atualizado e seguro.

## Tarefas periódicas (trimestral)
1. **`.python-version` e `.nvmrc`**: conferir o build image do Cloudflare Pages
   (hoje: Node 22.23.4 e Python 3.13.3). **Node 22 sai de suporte em 30/04/2027** — migrar para o LTS vigente (24 ou superior).
2. **`worker/wrangler.toml`**: revisar `compatibility_date`.
3. **`_headers`**: verificar novos headers recomendados; conferir CSP e a regra `connect-src`.
4. **`.well-known/security.txt`**: renovar `Expires` (o `check_governance.py` avisa 60 dias antes).
5. **`scripts/`**: adicionar validações para bugs novos encontrados em projetos derivados.
6. **`docs/LICOES-APRENDIDAS.md`**: toda vez que um bug novo for corrigido em um projeto filho, adicionar linha.
7. **Restore drill** contra o B2 (`docs/BACKUP.md`).

## Como validar a atualização
- `python3 -m unittest discover -s tests`, `node --test "tests/js/*.test.js"` e `bash scripts/run-checks.sh` devem passar.
- Criar um PR de teste com um erro proposital (ex.: remover `meta charset`) e confirmar que o CI falha.

## Referências
- Cloudflare build image changelog.
- `docs/LICOES-APRENDIDAS.md`.
