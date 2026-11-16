# Prompt 07: Manter e atualizar o boilerplate

## Objetivo
Manter o repositório base atualizado e seguro (trimestral).

## Entrada que preciso
Data da última manutenção e lista de bugs encontrados em projetos derivados desde então.

## Não fazer
Não subir versão de Node/Python sem conferir o build image do Cloudflare. Não afrouxar um check para "passar".

## Passos
1. `.nvmrc` e `.python-version` contra o build image do Pages (hoje Node 22.23.4 e Python 3.13.3).
   **Node 22 sai de suporte em 30/04/2027**: migrar para o LTS vigente antes disso.
2. `worker/wrangler.toml`: revisar `compatibility_date`.
3. `_headers`: novos headers recomendados; CSP e `connect-src`.
4. `.well-known/security.txt`: renovar `Expires`.
5. `scripts/`: transformar cada bug novo de projeto filho em um check + teste.
6. `docs/LICOES-APRENDIDAS.md`: uma linha por bug corrigido.
7. Restore drill contra o B2 (`docs/BACKUP.md`) e conferir se o último backup automático rodou.
8. Dependabot: revisar PRs abertos.

## Se falhar
| Sintoma | Ação |
|---|---|
| Build do Pages quebra após subir versão | voltar a versão anterior e abrir issue |
| Restore drill reprova | tratar como incidente: o backup não é confiável até corrigir |

## Entrega
Lista do que foi atualizado, o que foi adiado e por quê.

## Verificação
Protocolo do `00` + PR de teste com erro proposital (remover `meta charset`) deve fazer o CI falhar.
