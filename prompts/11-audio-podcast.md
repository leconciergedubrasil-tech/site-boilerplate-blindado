# Prompt 11: Áudio / podcast

## Objetivo
Áudio que toca até o fim em qualquer navegador.

## Entrada que preciso
Arquivos de áudio, formato e tamanho, se a página usa player próprio ou embed.

## Não fazer
Não deixar áudio acima de 25 MiB em `assets/` (use R2). Não ativar minificação/otimização para `/audio/*`.

## Passos
1. `_headers` com regra para cada extensão usada (`.mp3` → `audio/mpeg`, `.m4a`, `.ogg`).
2. Cache: um ano só é seguro se o nome do arquivo mudar a cada versão (ex.: `episodio-12-v2.mp3`);
   se o nome não muda, usar um cache menor.
3. Cloudflare (painel): Auto Minify e Rocket Loader desligados para `/audio/*`.
4. Validar no ar: baixar o arquivo publicado e comparar o hash com o local (`sha256sum`).

## Se falhar
| Sintoma | Causa | Ação |
|---|---|---|
| Para após segundos | Content-Type errado ou arquivo alterado | conferir `_headers` e hash |
| Hash diferente | otimização do Cloudflare | rever as configurações acima |
| Não avança/volta no player | servidor sem suporte a Range | testar com `curl -I -H "Range: bytes=0-1"` |

## Entrega
Regras do `_headers` e resultado da comparação de hash.

## Verificação
Protocolo do `00` + tocar o áudio inteiro no navegador.
