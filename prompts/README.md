# prompts/

Instruções para IA durante criação, revisão e manutenção. Versionados como código.

**Sempre comece por `00-contexto-do-repositorio.md`** (regras e protocolo comum). Cada prompt abaixo
segue a mesma estrutura: Objetivo → Entrada → Não fazer → Passos → Se falhar → Exemplo → Entrega → Verificação.

| # | Quando usar |
|---|---|
| 00 | Sempre primeiro: regras invioláveis + protocolo de trabalho |
| 01 | Criar projeto novo a partir do template |
| 02 | Acentos corrompidos / encoding |
| 03 | Revisão antes de publicar |
| 04 | Revisão de segurança (CSP, SRI, headers) |
| 05 | Criar/evoluir o Worker (API) |
| 06 | Migrar projeto legado para o boilerplate |
| 07 | Manutenção trimestral do boilerplate |
| 08 | Vídeo |
| 09 | Imagem |
| 10 | PDF e conversão PDF → JPG |
| 11 | Áudio / podcast |
| 12 | Redes sociais e Open Graph |
| 13 | Segredos e vazamentos (chave, dump, token no código) |
| 14 | Auditoria de projeto existente (somente leitura) |
| 15 | Limpeza de legado (cópias `.backup`, scripts de conserto) |

Regra de manutenção: as regras vivem só no `00`. Os demais prompts apontam para ele em vez de repeti-las.
