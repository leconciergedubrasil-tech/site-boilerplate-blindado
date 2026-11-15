# Meta Final do Projeto

## O que este projeto se propõe a fazer
[Descrever em 2-3 frases o propósito do site/plataforma.]

## O que NÃO é escopo
[Listar explicitamente o que está fora do escopo para evitar expansão descontrolada.]

## Critérios de sucesso
- [ ] Site no ar em produção, com HTTPS e CSP ativo
- [ ] Backup funcionando (B2 primário + TeraBox offsite secundário)
- [ ] CI verde em todo PR
- [ ] Nenhum erro técnico exposto ao usuário
- [ ] ADRs atualizados para todas as decisões arquiteturais

## Mapa de decisões (links para ADRs)
- [ADR 0001: Stack inicial](adr/0001-stack-inicial.md)
- [ADR 0002: Estratégia de mídia (Pages vs R2)](adr/0002-midia.md)
- [ADR 0003: Estratégia de backup](adr/0003-backup.md)

## Como herdar este projeto
1. Ler `README.md`
2. Ler `docs/META-FINAL.md` (este arquivo)
3. Ler `docs/adr/` em ordem cronológica
4. Rodar `bash scripts/run-checks.sh` para validar o ambiente
5. Ler `docs/CHECKLIST-DEPLOY.md` antes de qualquer alteração em produção
