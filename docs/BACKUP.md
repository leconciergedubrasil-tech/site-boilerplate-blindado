# Política de Backup

## Camadas

| Camada | Destino | Automação | Confiabilidade |
|---|---|---|---|
| Primária | Backblaze B2 | GitHub Actions (semanal) | Alta — API S3 estável |
| Secundária (offsite) | TeraBox | Manual (antes de deploys críticos) | Média — cookie expira |

## Por que B2 é primário
- API S3-compatível, funciona com `rclone` padrão
- Sem dependência de cookie que expira
- 10 GB gratuitos; ~US$ 6,95/TB/mês

## Por que TeraBox é secundário
- Sem API oficial; depende de cookie de sessão (rclone-extra)
- Cookie expira em semanas/meses; exige renovação manual
- Usar apenas como cópia extra, nunca como único backup

## ⚠️ Lifecycle obrigatório do B2
Sem lifecycle, o bucket acumula versões indefinidamente. O Backblaze documenta que isso **degrada a performance de listagem/deleção, aumenta erros HTTP 503 e, eventualmente, bloqueia a conta para novos uploads**.

**Configuração (uma vez por bucket):**
1. Painel do B2 → Bucket → **Lifecycle Settings**
2. Selecionar: **"Keep prior versions for [90] days"**
3. Salvar

## Segurança da chave B2

### Regra obrigatória
A chave usada pelo rclone **não deve ter permissão de `deleteFiles`**. Se tiver, um script comprometido pode apagar backups.

### Como verificar no painel
1. Application Keys → localizar a chave usada pelo rclone
2. Verificar em "capabilities" se `deleteFiles` está presente
3. Se estiver: deletar a chave e criar uma nova com Read and Write apenas

### Como criar a chave correta
- Bucket: `<projeto>-backups` (específico)
- Type of Access: `Read and Write`
- **Allow List All Bucket Names: marcado** (obrigatório para rclone)
- File name prefix: vazio
- Duration: vazio (sem expiração)

### O que fazer se a chave for exposta
1. Deletar imediatamente no painel
2. Criar nova chave
3. Atualizar `rclone.conf` ou secrets do GitHub
4. Testar com `rclone lsd b2:`

## Recuperação rápida (últimos 30 dias) — D1 Time Travel
Antes de recorrer ao backup offsite, use D1 Time Travel:

```bash
wrangler d1 time-travel restore <DB> --timestamp="2026-11-15T10:00:00Z"
```

Limite: 30 dias (plano pago) / 7 dias (plano free). Não substitui o backup offsite — protege apenas contra erro humano recente.

## Frequência
- B2: toda semana, automático via GitHub Actions
- TeraBox: antes de cada deploy de produção (manual) e mensalmente

## Restore drill
Rodar trimestralmente contra o B2:

```bash
python3 scripts/restore_drill.py <projeto> <timestamp>
```

- Resultado esperado: PASS ✅
- Se falhar: investigar antes de considerar o backup válido

## Confiabilidade do agendamento (GitHub Actions)
O gatilho `schedule` do GitHub é *best-effort*: em períodos de alta carga, execuções podem ser atrasadas ou descartadas sem aviso. O workflow `backup.yml` falha se o último backup bem-sucedido tiver mais de 8 dias, e o GitHub envia e-mail de falha.

**Plano B:** se falhar de forma recorrente, rodar manualmente (`workflow_dispatch`) ou usar um gatilho externo que chame a API do GitHub.
