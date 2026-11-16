# Prompt 13: Segredos e vazamentos

## Objetivo
Achar e neutralizar chaves, senhas, tokens e dumps de banco que estejam no código, no histórico ou no navegador.

## Entrada que preciso
Repositório (local ou link) e se ele é público ou privado.

## Não fazer
- Não imprimir o valor do segredo no relatório: mostrar só arquivo, linha e os 4 primeiros caracteres.
- Não reescrever o histórico do git (`filter-repo`, `push --force`) sem aprovação explícita.
- Não considerar "resolvido" só porque o arquivo foi apagado: **o histórico continua com ele**.

## O que procurar
- Chaves e tokens: padrões como `AIza`, `sk-`, `ghp_`, `github_pat_`, `AKIA`, `Bearer `, `-----BEGIN`.
- Arquivos: `*.sql`, `*.sqlite`, `*.pem`, `*.key`, `.env*`, `rclone.conf`, pastas `backup/`.
- Tabelas de dump com e-mails, senhas, tokens ou pedidos de clientes.
- Segredo em `localStorage`/JS do navegador: o visitante vê tudo que está lá.
- `[vars]` do `wrangler.toml` com valores sensíveis.

## Passos
1. Buscar no código atual e no histórico (`git log -p -S 'AIza' --all`).
2. Classificar cada achado: **crítico** (credencial válida ou dado pessoal em repositório público),
   **alto** (credencial em repositório privado), **médio** (referência sem valor).
3. **Revogar primeiro**: apagar/rotacionar a credencial no serviço de origem. Isso é o que resolve.
4. Substituir por variável de ambiente / secret (`wrangler secret put`, GitHub Secrets).
5. Impedir que volte: `.gitignore` (`backup/`, `*.sql`, `.env*`) e check no CI.
6. Dados pessoais vazados: avisar o dono; avaliar obrigação de comunicar (LGPD).
7. Só depois, com aprovação, discutir limpeza de histórico.

## Se falhar
| Situação | Ação |
|---|---|
| Não consigo revogar (não tenho acesso ao serviço) | avisar o dono com a lista exata de credenciais |
| Segredo precisa estar no front | trocar por chave restrita (domínio/API) ou passar por um Worker |

## Exemplo (antes → depois)
`INSERT INTO settings VALUES('youtube_api_key','AIza...')` no repositório → chave revogada no Google, nova chave guardada como secret do Worker, `*.sql` no `.gitignore`.

## Entrega (formato fixo)
```
Crítico: <arquivo:linha — tipo — status: revogado? sim/não>
Alto: ...
Ações que só o dono pode fazer: ...
```

## Verificação
Protocolo do `00` + nova busca no histórico mostrando o que ainda existe lá.
