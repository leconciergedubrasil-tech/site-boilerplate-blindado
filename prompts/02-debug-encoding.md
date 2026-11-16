# Prompt: Diagnosticar e corrigir encoding corrompido

## Sintomas
- Letras acentuadas aparecem como duas ou três letras estranhas (UTF-8 lido como Latin-1/Windows-1252).
  Exemplo descrito em escapes para este arquivo não ser acusado pelo próprio validador:
  `U+00C3` seguido de `U+00A7` no lugar de "ç", ou `U+00C3` seguido de `U+00A3` no lugar de "ã".
- Caractere de substituição `U+FFFD` (losango com interrogação) no conteúdo.
- `<meta charset>` ausente ou fora dos primeiros 1024 bytes.

## Diagnóstico
1. Rodar `python3 scripts/check_encoding.py` — informa arquivo e linha do problema.
2. Verificar `.gitattributes` e `.editorconfig` — devem forçar `eol=lf` e `charset=utf-8`.
3. Verificar se o arquivo foi salvo no Windows com CRLF ou BOM.

## Correção
1. Converter o arquivo para UTF-8 sem BOM (use `iconv -f ISO-8859-1 -t UTF-8` se o original estiver em Latin-1).
2. Se o texto já foi "convertido duas vezes" (mojibake gravado em UTF-8), reverter com
   `python3 -c "import sys;print(open(sys.argv[1],encoding='utf-8').read().encode('cp1252').decode('utf-8'))" arquivo`
   e conferir o resultado antes de sobrescrever.
3. Garantir que `<meta charset="UTF-8">` é o primeiro elemento do `<head>`.
4. Rodar `bash scripts/run-checks.sh` e commitar.

## Referências
- Chrome/Lighthouse: charset nos primeiros 1024 bytes.
- `docs/LICOES-APRENDIDAS.md`: "Acentos corrompidos → falta de validação UTF-8 no build".
