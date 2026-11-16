# ADR 0002: Estratégia de mídia (Pages vs R2/Stream)

## Status
Accepted

## Contexto
Vídeos, podcasts e PDFs grandes quebravam o deploy (limite de 25 MiB por arquivo no Pages) ou
tocavam só alguns segundos (Content-Type/otimizações da Cloudflare alterando o stream).

## Alternativas consideradas
- Tudo no Pages: simples, mas inviável acima de 25 MiB.
- Tudo no R2: uniforme, porém perde a conveniência do deploy atômico para arquivos pequenos.
- Híbrido (escolhido): pequeno no Pages, pesado no R2/Stream.

## Decisão
Imagens ≤ 5 MiB e PDFs ≤ 25 MiB em `assets/`; vídeos, áudios e PDFs > 25 MiB em R2 (domínio
próprio) ou Stream. Headers de áudio explícitos no `_headers`. Validação por
`check_video.py`, `check_audio.py`, `check_images.py` e `check_assets.py`.

## Consequências
- Mídia no R2 não entra no `git bundle`; o backup deve copiá-la (`--r2-midia`).
- Links de mídia no R2 são absolutos; é preciso configurar CORS e domínio customizado.

## Referências
- `docs/MIDIA.md`, `prompts/08` a `11`.
