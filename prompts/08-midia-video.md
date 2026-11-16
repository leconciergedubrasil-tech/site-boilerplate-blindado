# Prompt 08: Vídeo

## Objetivo
Publicar vídeo sem estourar o limite do Pages nem quebrar no celular.

## Entrada que preciso
Arquivo ou link do vídeo, duração, onde será exibido.

## Não fazer
Nunca colocar vídeo grande em `assets/`. Não usar `r2.dev` em produção (tem limite de requisições).

## Passos
1. Ver o tamanho. Até 25 MiB pode ir no Pages (evite); acima disso, R2 ou Cloudflare Stream.
2. Codec: MP4, H.264, AAC, até 30 fps, *fast start* (`ffmpeg -movflags +faststart`).
3. Stream: usar o player embutido oficial. R2: domínio customizado.
4. Player com `controls`, `preload="metadata"` e texto alternativo quando o vídeo não carrega.

## Se falhar
| Sintoma | Causa | Ação |
|---|---|---|
| Não toca no iPhone | codec/profile | reencodar em H.264 + AAC |
| Demora para começar | moov atom no fim | refazer com `+faststart` |
| `check_video` reprova | >25 MiB em `assets/` | mover para R2/Stream |

## Exemplo
`ffmpeg -i entrada.mov -c:v libx264 -preset veryfast -crf 23 -c:a aac -movflags +faststart saida.mp4`

## Entrega
Onde o vídeo ficou, link/embed usado e o fallback em texto.

## Verificação
Protocolo do `00` + abrir no celular e tocar até o fim.
