# Prompt 02: Diagnosticar e corrigir encoding corrompido

## Objetivo
Eliminar acentos quebrados sem estragar texto que já está correto.

## Entrada que preciso
O arquivo (ou pasta) com o problema e, se souber, de onde veio (Windows, copiar/colar, ferramenta de exportação).

## Não fazer
Não converter em lote sem conferir uma amostra. Não sobrescrever o original antes de comparar.

## Sintomas
- Letra acentuada vira duas ou três letras estranhas (UTF-8 lido como Windows-1252/Latin-1).
  Descrito em escapes para este arquivo não ser acusado pelo validador: `U+00C3` seguido de
  `U+00A7` no lugar de "ç", ou `U+00C3` seguido de `U+00A3` no lugar de "ã".
- Caractere de substituição `U+FFFD` (losango com interrogação).
- `<meta charset>` ausente ou fora dos primeiros 1024 bytes.

## Passos
1. `python3 scripts/check_encoding.py .` (informa arquivo e linha).
2. Conferir `.gitattributes` e `.editorconfig` (devem forçar `eol=lf` e `charset=utf-8`).
3. Verificar BOM e CRLF (arquivo salvo no Windows).
4. Se o original está em Latin-1: `iconv -f ISO-8859-1 -t UTF-8`.
5. Se é mojibake gravado em UTF-8 ("convertido duas vezes"): reverter num arquivo novo e comparar:
   `python3 -c "import sys;print(open(sys.argv[1],encoding='utf-8').read().encode('cp1252').decode('utf-8'),end='')" arquivo > arquivo.novo`
6. Garantir `<meta charset="UTF-8">` como primeiro filho do `<head>`.

## Se falhar
| Sintoma | Ação |
|---|---|
| `UnicodeEncodeError` ao reverter | há mistura de texto bom e ruim; corrigir por trechos, não pelo arquivo todo |
| `U+FFFD` já gravado | a informação foi perdida; restaurar do backup ou digitar de novo |
| Voltou depois do commit | `.gitattributes` não está aplicado; rodar `git add --renormalize .` |

## Exemplo
Antes: `Informa` + `U+00C3` + `U+00A7` + `U+00C3` + `U+00A3` + `o` → Depois: "Informação".

## Entrega
Lista de arquivos corrigidos e quantos trechos mudaram em cada um.

## Verificação
Protocolo do `00` (o `check_encoding` precisa passar em todo o projeto, não só no arquivo editado).
