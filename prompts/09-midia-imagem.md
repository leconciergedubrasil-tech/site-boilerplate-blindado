# Prompt: Tratamento de imagem

## Regras
- Extensões permitidas: `.jpg`, `.png`, `.webp`, `.svg`, `.gif`, `.avif`.
- Nome em slug (sem espaços/acentos).
- Tamanho alvo: ≤ 500 KB para fotos em `assets/`; ≤ 5 MiB como limite prático.

## Otimização
- Converter para WebP **com ajuste de qualidade** (qualidade 80-85). Não converter cegamente.
- Redimensionar para dimensão máxima de exibição (ex.: 1920px largura).

## Critérios de aceitação
- [ ] Nenhuma imagem > 25 MiB em `assets/`.
- [ ] Imagens > 5 MiB marcadas para otimização.
- [ ] Slugs válidos.

## Referências
- Cloudflare Pages limits.
