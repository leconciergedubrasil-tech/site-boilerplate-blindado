# ADR 0003: Estratégia de backup (B2 primário + TeraBox secundário)

## Status
Accepted

## Contexto
Backup precisa ser offsite de verdade (fora da conta Cloudflare), automatizável e restaurável.
O TeraBox não tem API oficial: só funciona com cookie de sessão e um fork não oficial do rclone,
sem releases publicadas; o cookie expira.

## Alternativas consideradas
- Só TeraBox: grátis, mas quebra silenciosamente quando o cookie expira.
- R2 na mesma conta: não é offsite (perda da conta derruba produção e backup).
- Backblaze B2 (escolhido): API S3/nativa estável, 10 GB grátis, funciona com rclone oficial.

## Decisão
B2 é o primário (GitHub Actions semanal). TeraBox é cópia extra manual/local
(`--terabox`), nunca rodada no CI. O script recusa chaves B2 com permissões destrutivas ou sem
restrição de bucket. Cada snapshot tem `CHECKSUMS.sha256` e o restore drill valida os hashes.

## Consequências
- O `schedule` do GitHub é best-effort: um alerta real de "backup não rodou" exige monitor externo.
- Lifecycle do bucket B2 deve ser configurado (90 dias) para evitar acúmulo de versões.
- Rodar o restore drill trimestralmente.

## Referências
- `docs/BACKUP.md`, `scripts/backup_hibrido.py`, `scripts/restore_drill.py`.
