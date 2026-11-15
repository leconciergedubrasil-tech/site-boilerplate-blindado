# Checklist de Segurança de Lançamento (Infraestrutura)

Itens que não são cobertos pelos scripts Python e precisam ser verificados manualmente antes de colocar o site no ar.

## DNS e domínio
- [ ] Registrar lock ativado (evita transferência não autorizada do domínio)
- [ ] MFA ativado na conta do registrar
- [ ] Registros DNS órfãos removidos (subdomínios antigos que apontam para serviços desativados)
- [ ] CAA record configurado (restringe quais CAs podem emitir certificado)
- [ ] DNSSEC ativado (se o registrar suportar)

## E-mail (se o domínio enviar e-mail)
- [ ] SPF configurado
- [ ] DKIM configurado
- [ ] DMARC configurado com política `p=quarantine` ou `p=reject`
- [ ] Registros MX apontando apenas para provedores ativos

## Cloudflare
- [ ] MFA ativado na conta Cloudflare
- [ ] API tokens com escopo mínimo (não usar Global API Key)
- [ ] `security.txt` em `/.well-known/security.txt` com contato e expiração
- [ ] WAF ativado (se plano suportar)
- [ ] Rate limiting configurado para rotas críticas (se aplicável)

## Monitoramento
- [ ] Uptime monitor configurado (ex: UptimeRobot, Better Stack)
- [ ] Alerta de falha de deploy configurado (GitHub Actions envia e-mail)
- [ ] Alerta de falha de backup configurado (workflow `backup.yml` falha → e-mail)

## Backup
- [ ] Lifecycle do B2 configurado (90 dias)
- [ ] Chave B2 sem `deleteFiles`
- [ ] Restore drill rodado com PASS ✅
- [ ] TeraBox configurado como cópia offsite (se aplicável)

## Referências
- OWASP ASVS V3 (Web Frontend Security)
- Cloudflare Security Best Practices
- Google SRE: monitoramento e alertas
