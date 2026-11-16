# Política de Backup

## Camadas

| Camada | Destino | Automação | Confiabilidade |
|---|---|---|---|
| Primária | Backblaze B2 | GitHub Actions (semanal) | Alta — API estável, sem cookie |
| Secundária (offsite) | TeraBox | **Manual, na sua máquina** (`--terabox`) | Média — cookie expira |

## O que cada snapshot contém
`backups/<timestamp-UTC>/` (e a mesma pasta no bucket):
- `codigo.tar.gz` — código do projeto (sem `.git`, `node_modules`, `backups`, `dist`)
- `assets.tar.gz` — pasta `assets/`
- `repo.bundle` — **repositório Git completo** (`git bundle --all`; restaura com `git clone repo.bundle`)
- `<db>.sql` — export do D1 (quando `D1_DATABASE`/`--d1` é informado; aí passa a ser obrigatório)
- `CHECKSUMS.sha256` — SHA-256 de cada arquivo (base do restore drill)
- `midia/` — cópia do bucket R2 de mídia, se usar `--r2-midia <bucket>` (requer remote `r2` no rclone)

## Configuração no GitHub Actions
- Secrets: `B2_KEY_ID`, `B2_APP_KEY` (+ `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` se usar D1).
- Variables: `B2_BUCKET` (nome do bucket; **nomes de bucket B2 são globalmente únicos**, então o
  padrão `<repo>-backups` pode já estar ocupado) e `D1_DATABASE`.
- O workflow usa `fetch-depth: 0` (o bundle exige histórico completo).

## Por que B2 é primário
- API S3-compatível e nativa, funciona com `rclone` padrão
- Sem dependência de cookie que expira
- 10 GB gratuitos; ~US$ 6,95/TB/mês

## Por que o TeraBox é secundário e fora do CI
- Sem API oficial; depende de cookie de sessão e de um fork **não oficial** do rclone (`rclone-extra`)
  que, na verificação feita em 15/11/2026, não publica binários em Releases.
- Instale o fork localmente, configure o remote `terabox` e rode:
  `RCLONE_TERABOX_BIN=rclone-extra python3 scripts/backup_hibrido.py <projeto> --terabox`
  (use `TERABOX_RCLONE_CONF` se quiser um arquivo de configuração separado).
- Falha do TeraBox só gera aviso; o B2 continua sendo o backup válido.
- **Nunca** guarde o cookie do TeraBox como secret do GitHub.

## Segurança da chave B2 (verificada automaticamente)
`backup_hibrido.py` chama `b2_authorize_account` (API v3) e **recusa** a chave se ela:
- tiver `deleteFiles`, `deleteBuckets`, `writeKeys`, `deleteKeys` ou `bypassGovernance`;
- não tiver `listFiles`, `readFiles` e `writeFiles`;
- não for restrita a um bucket, ou for restrita a outro bucket.

Como criar a chave correta: Application Keys → bucket específico → `Read and Write` →
**Allow List All Bucket Names marcado** → prefixo e duração vazios. Guarde o `keyID` e a
`applicationKey` só no `rclone config` local e nos secrets do GitHub.

Se a chave for exposta (chat, commit, log): delete no painel, crie outra e atualize `rclone.conf`
e os secrets. Apagar a conversa **não** revoga a chave.

## ⚠️ Lifecycle obrigatório do B2
Sem lifecycle, o bucket acumula versões indefinidamente, degradando listagens e podendo levar a
erros 503 e bloqueio de uploads. No painel: Bucket → Lifecycle Settings →
**"Keep prior versions for [90] days"**.

## Recuperação rápida (últimos 30 dias) — D1 Time Travel
```bash
npx wrangler d1 time-travel restore <DB> --timestamp="2026-11-15T10:00:00Z" --config worker/wrangler.toml
```
Limite: 30 dias (plano pago) / 7 dias (plano free). Não substitui o backup offsite.

## Frequência
- B2: semanal, via GitHub Actions
- TeraBox: antes de cada deploy de produção e mensalmente (manual)

## Restore drill (trimestral, contra o B2)
```bash
python3 scripts/restore_drill.py <projeto> --bucket <bucket>            # lista snapshots
python3 scripts/restore_drill.py <projeto> <timestamp> --bucket <bucket>
python3 scripts/restore_drill.py --local backups/<timestamp>            # snapshot já local
```
PASS exige: manifesto de hashes completo e conferindo; `.tar.gz` extraíveis (extração com filtro
seguro, em pasta temporária); `repo.bundle` válido; `.sql` não vazio. A comparação com o
`assets/` atual é só informativa — o site muda depois do backup.

## Confiabilidade do agendamento (limite honesto)
O gatilho `schedule` do GitHub é *best-effort*: pode atrasar ou descartar execuções, e é pausado
após 60 dias sem atividade em repositórios públicos. O workflow detecta o atraso **quando roda**
(último sucesso há mais de 8 dias) e abre uma issue — sem bloquear o backup. Isso **não**
detecta o caso em que o workflow nunca dispara. Para um alerta de verdade, use um monitor
externo do tipo dead-man's-switch (ex.: Healthchecks.io) e dispare `workflow_dispatch` se necessário.
