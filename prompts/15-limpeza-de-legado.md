# Prompt 15: Limpeza de legado

## Objetivo
Remover cópias antigas, scripts de conserto e lixo de um projeto, sem perder nada que ainda valha.

## Entrada que preciso
Repositório e **aprovação explícita** da lista de remoção (a IA propõe, o dono aprova).

## Não fazer
- Não apagar sem lista aprovada. Não usar `git rm -r` em pasta inteira sem listar o conteúdo antes.
- Não mexer no histórico do git.
- Não limpar e migrar na mesma etapa: faça em commits separados.

## Passos
1. Listar candidatos: `*.backup*`, `*.bak`, `*.old`, `index.html.FUNCIONAL-*`, scripts `fix*.ps1`, pastas `backup/`.
2. Para cada um, dizer o motivo ("o git já guarda essa versão", "script de conserto já aplicado"),
   e marcar os que contêm segredo ou dado pessoal (prompt 13).
3. Antes de apagar, confirmar que o conteúdo atual está commitado e que existe backup fora do repositório
   (`backup_hibrido.py`).
4. Aguardar a aprovação do dono; remover **só** o aprovado, num commit com mensagem clara.
5. Incluir no `.gitignore` os padrões que originaram a bagunça (`*.backup*`, `backup/`, `*.bak`).
6. Garantir que a raiz publicada contém só o que deve ir ao ar (`scripts/build.py` e `dist/`).

## Se falhar
| Situação | Ação |
|---|---|
| Não sei se um script ainda é usado | manter e perguntar |
| O site quebrou depois da limpeza | `git revert` do commit de limpeza; nada se perde |

## Exemplo
`index.html.backup-botao`, `index.html.backup-frases` e 8 outras cópias → removidas; histórico do git preservado; `*.backup*` no `.gitignore`.

## Entrega
Lista do que foi removido (com o motivo) e do que foi mantido.

## Verificação
Protocolo do `00` + o site continua abrindo no preview.
