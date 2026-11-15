# Prompt: Tratamento de vídeo

## Regra de destino
- **NUNCA** colocar vídeo em `assets/` do Cloudflare Pages (limite 25 MiB).
- Vídeos grandes → R2 (link público) ou Cloudflare Stream (player embutido).

## Codec recomendado (Stream)
- MP4, H.264, AAC, ≤30 fps, Fast Start (moov atom no início).

## Passos
1. Verificar tamanho do vídeo local.
2. Se > 25 MiB: upload para R2 ou Stream.
3. Se Stream: usar embed oficial com `<iframe>` do Stream Player.
4. Se R2: configurar domínio customizado (r2.dev tem rate limit).

## Critérios de aceitação
- [ ] Nenhum vídeo > 25 MiB em `assets/`.
- [ ] Player de vídeo funcional em dispositivo móvel.
- [ ] Fallback textual se vídeo não carregar.

## Referências
- Cloudflare Pages limits: 25 MiB/arquivo.
- Cloudflare Stream: upload até 30 GB, codec H.264/AAC.
- Cloudflare R2: objeto até 5 TiB.
