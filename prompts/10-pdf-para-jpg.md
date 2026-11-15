# Prompt: PDF e conversão para JPG

## Upload de PDF
- PDF ≤ 25 MiB → pode ir em `assets/` (Pages).
- PDF > 25 MiB → R2 (link público) ou Worker que serve o arquivo.

## Conversão PDF → JPG
Comando:
```bash
python3 scripts/pdf_to_jpg.py documento.pdf saida/ 150
```
- DPI 150 para web; 300 para impressão.
- Saída: `page-001.jpg`, `page-002.jpg`, etc.

## Critérios de aceitação
- [ ] PDF em `assets/` ≤ 25 MiB.
- [ ] Imagens geradas nomeadas com slug.
- [ ] Nenhuma imagem gerada excede 5 MiB.

## Referências
- Cloudflare Pages limits.
- pdf2pixels (PyPI): conversão PDF→JPEG/PNG com DPI configurável.
