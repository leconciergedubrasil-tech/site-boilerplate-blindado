# scripts/

Validações que rodam no CI. Se um script falhar, o merge é bloqueado.
Todos usam apenas a stdlib do Python (exceto `pdf_to_jpg.py`, que exige `pdf2pixels`).

- `run-checks.sh` — roda todas as validações
- `backup_hibrido.py` / `restore_drill.py` — backup B2 + TeraBox e restore drill
- `smoke_test.py` — pós-deploy
- `generate-sri.sh` — hash SRI de recurso externo
