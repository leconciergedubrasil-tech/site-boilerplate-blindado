# Política de Mídia — Separação Pages vs R2

## Pages (`assets/`)
- Imagens ≤ 5 MiB
- PDFs ≤ 25 MiB
- SVGs, ícones, fontes

## R2 (`r2:{projeto}-midia`)
- Vídeos (qualquer tamanho)
- Áudios > 25 MiB (podcasts, música)
- PDFs > 25 MiB
- Qualquer arquivo que exceda 25 MiB

## Tabela de destino

| Tipo de mídia | Destino | Limite Pages | Limite R2 |
|---|---|---|---|
| Vídeo | R2 (link público) ou Stream | 25 MiB | 5 TiB |
| PDF > 25 MiB | R2 | 25 MiB | 5 TiB |
| Áudio > 25 MiB | R2 | 25 MiB | 5 TiB |
| Imagem | `assets/` (Pages) se ≤ 5 MiB; senão R2 | 25 MiB | 5 TiB |
| PDF ≤ 25 MiB | `assets/` | 25 MiB | — |

## Configuração R2
1. Criar bucket: `<projeto>-midia`
2. Configurar domínio customizado (r2.dev tem rate limit)
3. Ativar versionamento (recomendado)
4. Configurar CORS se o frontend consumir diretamente

## Links no HTML
- Mídia em R2: URL absoluta (`https://midia.seudominio.com/video.mp4`)
- Mídia em Pages: caminho relativo (`/assets/imagem.jpg`)
