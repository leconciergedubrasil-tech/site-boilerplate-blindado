# Prompt 10: PDF e conversão para JPG

## Objetivo
Publicar PDFs e gerar imagens das páginas quando preciso.

## Entrada que preciso
O PDF, o uso (leitura na web ou impressão) e quais páginas.

## Não fazer
Não colocar PDF acima de 25 MiB em `assets/`. Não apagar o PDF original.

## Passos
1. PDF até 25 MiB: pode ficar em `assets/` (nome em slug). Acima: R2 com link público.
2. Conversão (o `pdf2pixels` não tem extras; o backend se instala à parte):
   ```bash
   pip install pdf2pixels pypdfium2 pillow
   python3 scripts/pdf_to_jpg.py documento.pdf saida/ 150
   ```
   DPI 150 para web, 300 para impressão (aceito de 36 a 600). Saída: `page-001.jpg`, `page-002.jpg`...
3. Conferir tamanho das imagens geradas (cada uma ≤ 5 MiB).

## Se falhar
| Sintoma | Ação |
|---|---|
| `ModuleNotFoundError` | instalar os três pacotes acima |
| JPG pesado demais | reduzir o DPI |
| PDF protegido por senha | pedir a versão sem senha ao dono |

## Entrega
Lista de arquivos gerados e tamanhos.

## Verificação
Protocolo do `00`.
