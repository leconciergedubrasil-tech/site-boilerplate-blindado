# Prompt 03: Revisão pré-deploy

## Objetivo
Decidir com evidência se o projeto pode ir para produção.

## Entrada que preciso
Branch/PR a revisar e a URL de preview (se existir).

## Não fazer
Não aprovar sem rodar os comandos. Não corrigir durante a revisão: só reportar (correção é outra tarefa).

## Passos
1. `bash scripts/run-checks.sh` e `STRICT_PLACEHOLDERS=1 bash scripts/run-checks.sh`.
2. `python3 -m unittest discover -s tests` e `node --test "tests/js/*.test.js"`.
3. `python3 scripts/build.py` e conferir que `dist/` não tem `scripts/`, `docs/`, `prompts/`, `tests/`, `worker/`.
4. Com preview: `python3 scripts/smoke_test.py <preview> [--worker <worker-url>]`.
5. Manual: nenhuma tela mostra URL de Worker, stack trace ou erro técnico; com o Worker fora do ar a UI mostra mensagem genérica.
6. Pontos de `docs/CHECKLIST-DEPLOY.md`.

## Se falhar
Qualquer item vermelho = **não promover**. Registrar no relatório e devolver para correção.

## Entrega (formato fixo)
```
Veredito: APROVADO | REPROVADO
Evidências: <saída resumida de cada comando>
Bloqueios: <lista, com arquivo:linha>
Avisos (não bloqueiam): <lista>
```

## Verificação
Cole a saída real do `run-checks.sh` no relatório.
