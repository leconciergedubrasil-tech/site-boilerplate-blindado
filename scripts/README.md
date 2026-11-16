# scripts/

Validações que rodam no CI. Se um script falhar, o merge é bloqueado.
Todos usam apenas a stdlib do Python (exceto `pdf_to_jpg.py`: `pip install pdf2pixels pypdfium2 pillow`).

- `run-checks.sh` — roda todas as validações (`STRICT_PLACEHOLDERS=1` exige placeholders resolvidos)
- `check_*.py` — encoding, URLs do Worker, assets, HTML/SRI, vídeo, imagens, áudio, meta sociais, governança
- `build.py` — monta `dist/` (somente o publicável) e injeta `WORKER_URL`
- `backup_hibrido.py` / `restore_drill.py` — backup B2 (+ TeraBox local) e restore drill
- `smoke_test.py` — pós-deploy
- `generate-sri.sh` — hash SRI de recurso externo
- `_common.py` — utilitários compartilhados
