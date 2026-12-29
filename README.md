> **Web pública:** [https://julifendezortiz.github.io/El_Farolillo_Rojo/](https://julifendezortiz.github.io/El_Farolillo_Rojo/).  
> Este repositorio contiene el código fuente y su documentación. Si entras en `github.com/JuliFendezOrtiz/El_Farolillo_Rojo`, GitHub muestra este README: esa página no es la web publicada.

# El Farolillo Rojo

Periódico digital de actualidad y contenidos de ciclismo.

## Organización del repositorio

El código fuente se agrupa en cuatro áreas. La publicación genera una copia estática en `dist/`, que conserva las rutas públicas actuales de la web. `dist/` se despliega como artefacto de GitHub Pages y no se copia ni se versiona en la raíz del repositorio.

- `Pages/`: portada y páginas estáticas (Comunidad, Cicloturismo, Tienda, Contacta, Colabora y Sobre nosotros).
- `Articles/`: páginas HTML de artículos, generadas a partir de la plantilla editorial compartida.
- `Assets/`: imágenes, logos, favicons y demás recursos multimedia.
- `Functional folders/`: contenido y datos JSON, código compartido, scripts, plantillas, parciales y pruebas.
- `.github/`: workflows e instrucciones de GitHub. Debe permanecer en la raíz para que GitHub Actions los detecte.
- `package.json`: permanece en la raíz para que `npm test` funcione de forma estándar.

## Cómo funciona la publicación

La web es estática y no utiliza un framework. El script `Functional folders/scripts/build_site.py` construye `dist/` combinando las cuatro áreas:

- `Pages/` se copia a la raíz del sitio publicado.
- `Articles/` se publica bajo `noticias/`.
- `Assets/` se publica bajo `assets/`.
- `Functional folders/content/` se publica bajo `content/`.
- `Functional folders/data/` se publica bajo `data/`.
- Los CSS y JavaScript compartidos de `Functional folders/frontend/` se publican en la raíz.

Así se mantienen las URL actuales de portada, páginas y artículos, así como las rutas relativas de los recursos que utiliza el navegador.

## Arquitectura de noticias

El navegador no consulta WordPress para mostrar noticias. La Action recupera los tres posts más recientes de la API REST del CMS, descarga los recursos multimedia validados y almacena el contenido completo bajo `Functional folders/content/posts/`. Las imágenes se copian bajo `Assets/posts/<id>/` y las URL públicas se mantienen bajo `assets/posts/`.

Los artículos se presentan con páginas estáticas generadas a partir de `Functional folders/templates/article.html` por el importador, bajo `Articles/<slug>/index.html`. El proceso de build las publica en `noticias/<slug>/index.html`. La navegación de la web mantiene esas rutas propias; el enlace original del CMS se conserva como dato editorial, no como destino de lectura.

Cada post se identifica por el ID estable de WordPress. Una edición reemplaza su copia local, nunca genera un segundo artículo. Los artículos históricos que dejan de estar entre los tres últimos no se borran.

## Programación

El workflow se despierta cada hora en UTC y solo inicia la importación cuando el reloj local `Europe/Madrid` marca las 09:00, 12:00, 14:00 o 18:00. Esto evita fijar manualmente UTC+1/UTC+2 y mantiene las horas locales durante el horario de verano e invierno. También puede lanzarse manualmente desde Actions.

## Ejecución y pruebas

Requisitos: Python 3.12 y Node.js 20+.

- Importación manual: `python "Functional folders/scripts/import_wordpress.py"`
- Pruebas JavaScript: `npm test`
- Pruebas Python: `python -m unittest discover -s "Functional folders/tests" -v`
- Validación editorial: `python "Functional folders/scripts/validate_native_content.py"`
- Build: `python "Functional folders/scripts/build_site.py"`
- Validación de la salida: `python "Functional folders/scripts/validate_site_build.py"`

El importador aplica reintentos, valida el host y el MIME de las imágenes, limita cada descarga a 12 MiB, escribe archivos mediante reemplazo atómico y solo actualiza los archivos que han cambiado.

La Action necesita permiso `contents: write` para poder guardar los artículos en la rama que ejecuta la sincronización. No requiere una clave WordPress para contenido público. Si la API pública pasa a requerir autenticación, se deberá configurar un secreto en GitHub y añadirlo como cabecera en el importador; nunca se debe escribir en el código fuente.

## YouTube

El bloque lateral sigue consultando YouTube Data API v3, identifica el canal por `@el_farolillo_rojo` y muestra los cuatro vídeos más recientes de más de 180 segundos (excluye Shorts). La API key se configura como secreto `YOUTUBE_API_KEY` de GitHub Actions; el catálogo generado se guarda en `Functional folders/content/youtube-videos.json` y se publica en `content/youtube-videos.json`.

## GitHub Pages

La publicación se realiza mediante GitHub Actions a partir de `dist/` usando `actions/upload-pages-artifact` y `actions/deploy-pages`; no se publica desde `main / (root)`. En GitHub, configura **Settings → Pages → Build and deployment → Source → GitHub Actions**. El workflow construye, valida y despliega el sitio, y comprueba la URL pública `https://julifendezortiz.github.io/El_Farolillo_Rojo/`.

Los archivos HTML, CSS, JavaScript, imágenes y datos generados no se versionan en la raíz: permanecen agrupados en `Pages/`, `Articles/`, `Assets/` y `Functional folders/`. La salida de build se genera de forma reproducible en cada ejecución.
