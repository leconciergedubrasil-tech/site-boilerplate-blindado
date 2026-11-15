# Prompt: Links de redes sociais e Open Graph

## Meta obrigatórias
- `og:title`, `og:description`, `og:image`, `og:url`, `og:type`
- `twitter:card` (valor: `summary_large_image`)
- `twitter:image` (pode reaproveitar `og:image`)

## Imagem de preview
- Dimensão: **1200×630 px** (Open Graph) ou 1200×675 (Twitter).
- URL **absoluta** (começa com `https://`).
- Nome em slug: `og-image.jpg`.

## Links sociais no HTML
```html
<a href="https://instagram.com/seuperfil" target="_blank" rel="noopener noreferrer" aria-label="Instagram">
  Instagram
</a>
```

## Critérios de aceitação
- [ ] `og:image` acessível publicamente.
- [ ] `og:url` aponta para a URL canônica.
- [ ] Links sociais com `rel="noopener noreferrer"`.
- [ ] Ícones/links com `aria-label`.

## Referências
- Open Graph protocol (ogp.me).
- Dimensões recomendadas: 1200×630.
