# Prompt: Áudio / Podcast

## Headers obrigatórios (no `_headers`)
- `Content-Type: audio/mpeg` para `.mp3`
- `Cache-Control: public, max-age=31536000`

## Configuração Cloudflare (dashboard)
1. **Desabilitar Auto Minify** para áudio.
2. **Desabilitar Rocket Loader** para `/audio/*`.
3. **Cache Rule**: para `/audio/*`, usar "Standard" ou "No Cache" para teste.

## Validação
- Baixar o áudio deployado e comparar hash com o local:
  ```bash
  md5sum local.mp3 deployed.mp3
  ```
  Se diferente, Cloudflare modificou o arquivo — revisar configurações.

## Critérios de aceitação
- [ ] Áudio toca até o fim no navegador.
- [ ] `_headers` tem regras para `.mp3` / `.m4a`.
- [ ] Nenhum áudio > 25 MiB em `assets/` (usar R2 se necessário).

## Referências
- Cloudflare `_headers` docs.
- Relato de áudio interrompido por otimizações do Cloudflare.
