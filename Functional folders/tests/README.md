# Pruebas del contrato de contenido y de las páginas

Las pruebas rápidas comprueban los límites de integración de las páginas y los importadores. El workflow de CI ejecuta las pruebas Node y Python, valida el contenido editorial y construye el sitio completo.

```bash
npm test
python -m unittest discover -s "Functional folders/tests" -v
python "Functional folders/scripts/validate_native_content.py"
python "Functional folders/scripts/build_site.py"
python "Functional folders/scripts/validate_site_build.py"
```
