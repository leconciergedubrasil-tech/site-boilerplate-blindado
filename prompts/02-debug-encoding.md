# Prompt: Diagnosticar e corrigir encoding corrompido

## Sintomas
- Acentos aparecem como `Ã§`, `Ã©`, `Ã£` (mojibake).
- Caracteres invisíveis ou substituição (`�`) no conteúdo.
- `<meta charset>` ausente ou fora dos primeiros 1024 bytes.

## Diagnóstico
1. Rodar `python3 scripts/check_encoding.py` — identifica arquivo e byte problemático.
2. Verificar `.gitattributes` e `.editorconfig` — devem forçar `eol=lf` e `charset=utf-8`.
3. Verificar se o arquivo foi salvo no Windows com CRLF ou BOM.

## Correção
1. Converter o arquivo para UTF-8 sem BOM (use `iconv -f ISO-8859-1 -t UTF-8` se necessário).
2. Garantir que `<meta charset="UTF-8">` está na primeira linha do `<head>`.
3. Commitar e verificar que o CI passou.

## Referências
- Chrome/Lighthouse: charset nos primeiros 1024 bytes.
- `docs/LICOES-APRENDIDAS.md`: "Acentos corrompidos → falta de validação UTF-8 no build".
