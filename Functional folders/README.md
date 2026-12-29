# Functional folders

Esta carpeta contiene los recursos internos que permiten mantener y generar el sitio.

- `content/`: registros JSON de artículos, catálogo de portada, manifiesto de sincronización y catálogo de vídeos.
- `data/`: catálogos de datos usados por las páginas, como el calendario de cicloturismo.
- `frontend/`: CSS y JavaScript compartidos que el build publica en la raíz del sitio.
- `partials/`: fragmentos HTML reutilizables.
- `scripts/`: importadores, sincronizadores, build y validadores.
- `templates/`: plantillas de páginas generadas.
- `tests/`: pruebas Node y Python.

Los archivos de esta carpeta no se publican directamente. `scripts/build_site.py` copia únicamente los recursos públicos necesarios a `dist/` y conserva las rutas públicas de la web.
