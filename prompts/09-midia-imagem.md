# Prompt 09: Imagem

## Objetivo
Imagens leves, com nome válido e sem perder qualidade visível.

## Entrada que preciso
As imagens e onde serão exibidas (largura máxima na tela).

## Não fazer
Não converter tudo cegamente para WebP; não sobrescrever o original.

## Regras
- Extensões: `.jpg`, `.png`, `.webp`, `.svg`, `.gif`, `.avif`. Nome em slug.
- Alvo: até 500 KB para fotos; 5 MiB é o limite prático (o check avisa); 25 MiB é limite duro do Pages.
- Redimensionar para a maior largura realmente exibida (ex.: 1920 px).

## Passos
1. `python3 scripts/check_images.py .` para listar as pesadas.
2. Redimensionar e converter com qualidade 80–85, comparando antes/depois.
3. Renomear para slug e atualizar as referências no HTML/CSS.
4. Sempre `width`, `height` e `alt` nas imagens (evita salto de layout e atende acessibilidade).

## Se falhar
| Sintoma | Ação |
|---|---|
| Imagem quebrou após renomear | procurar a referência antiga (`grep -rn "nome-antigo" .`) |
| WebP ficou pior | manter JPG/PNG; reduzir só dimensão |

## Exemplo
`<img src="/assets/foto.webp" width="1200" height="800" alt="Equipe na reunião">`

## Entrega
Tabela nome, tamanho antes → depois.

## Verificação
Protocolo do `00`.
