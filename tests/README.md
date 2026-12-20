# Native WordPress content contract tests

These are fast checks that guard the integration boundaries. The full import run, including binary image downloads and generated article pages, is exercised by the first scheduled/manual GitHub Actions run.

```bash
npm test
python -m py_compile scripts/import_wordpress.py
```
