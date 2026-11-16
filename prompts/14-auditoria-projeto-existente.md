# Prompt 14: Auditoria de projeto existente (somente leitura)

## Objetivo
Dizer o que precisa ser ajustado em um site/repositório que já existe, sem tocar nele.

## Entrada que preciso
Link do repositório público (ou os arquivos) e, se houver, o endereço publicado.

## Não fazer
**Nada de escrita**: não editar, não commitar, não abrir PR, não apagar. Trabalhar numa cópia temporária.
Não repetir segredos encontrados no relatório (prompt 13).

## Passos
1. Clonar (`--depth 1`) numa pasta temporária. Se o acesso falhar, o repositório é privado: pedir o ZIP.
2. Rodar cada check do boilerplate **apontando para a pasta**: `python3 scripts/check_<nome>.py <pasta>`.
3. Ler à mão o que os scripts não cobrem: `worker.js` (CORS, autenticação, SQL), `wrangler.toml`
   (bindings, segredos em `vars`), workflows, `.gitignore`, dumps/backups versionados.
4. Se houver URL no ar: `python3 scripts/smoke_test.py <url>`.
5. Classificar por gravidade (crítico, alto, médio, baixo) e separar **erro** de **sugestão**.

## Se falhar
| Situação | Ação |
|---|---|
| Os checks acusam coisas que são decisão do projeto | listar como "decisão do dono", não como erro |
| Repositório enorme | amostrar por tipo de arquivo e dizer que foi amostra |

## Entrega (formato fixo)
```
Resumo: <3 linhas>
Urgente (hoje): ...
Erros dos checks: <arquivo:linha>
Organização/dívida técnica: ...
O que está bom: ...
Decisões que cabem ao dono: ...
```

## Verificação
Todo achado tem arquivo:linha. Nada no repositório auditado foi modificado (`git status` limpo).
