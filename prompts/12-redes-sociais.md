# Prompt 12: Redes sociais e Open Graph

## Objetivo
Todo link compartilhado aparece com título, descrição e imagem.

## Entrada que preciso
Domínio final, título e descrição de cada página, imagem de preview.

## Não fazer
Não usar URL relativa em `og:image`/`og:url`. Não copiar a mesma descrição em todas as páginas.

## Passos
1. Em **cada página** (não só na inicial): `og:title`, `og:description`, `og:image`, `og:url`, `og:type`,
   `twitter:card` (`summary_large_image`) e `twitter:image`.
2. Imagem de 1200×630 px, URL absoluta https, nome em slug (`og-image.jpg`).
3. `og:url` igual à URL canônica da página.
4. Links externos com `rel="noopener noreferrer"` e `aria-label` quando só há ícone.
5. Conferir `python3 scripts/check_social_meta.py .`

## Se falhar
| Sintoma | Ação |
|---|---|
| Preview não atualiza no WhatsApp/Facebook | usar o depurador de compartilhamento da rede para limpar o cache |
| Imagem não aparece | URL não é pública ou é http |

## Exemplo
```html
<meta property="og:image" content="https://meusite.com.br/og-image.jpg">
<a href="https://instagram.com/perfil" target="_blank" rel="noopener noreferrer" aria-label="Instagram">Instagram</a>
```

## Entrega
Lista de páginas com as meta tags adicionadas.

## Verificação
Protocolo do `00` + colar a URL numa rede e ver o preview.
