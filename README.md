# El Farolillo Rojo

Periódico digital de actualidad y contenidos de ciclismo.

## Estructura
- `index.html`: portada y estructura semántica.
- `styles.css` y `article.css`: diseño responsive de portada y páginas de noticia.
- `app.js`: noticias leídas desde el catálogo local `content/posts.json`; solo el bloque de YouTube mantiene conexión con su API.
- `scripts/import_wordpress.py`: importación de los tres artículos más recientes desde WordPress y descarga de imágenes a `assets/posts/`.
- `.github/workflows/sync-wordpress.yml`: ejecución horaria con filtro de horario local Madrid.
- `content/posts/`: una copia JSON completa por artículo.
- `content/posts.json`: catálogo local usado por portada.

## Arquitectura de noticias
El navegador no consulta WordPress para mostrar noticias. La Action recupera los tres posts más recientes de la API REST del CMS, descarga los recursos multimedia validados y almacena el contenido completo bajo `content/posts/`. Las imágenes se copian bajo `assets/posts/<id>/` y las URL de imagen del HTML se reescriben a rutas locales.

Los artículos se presentan con páginas estáticas generadas a partir de `templates/article.html` por el importador, bajo `noticias/<slug>/index.html`. La navegación de la web apunta a esas rutas propias; el enlace original del CMS se conserva como dato editorial, no como destino de lectura.

Cada post se identifica por el ID estable de WordPress. Una edición reemplaza su copia local, nunca genera un segundo artículo. Los artículos históricos que dejan de estar entre los tres últimos no se borran.

## Programación
El workflow se despierta cada hora en UTC y solo inicia la importación cuando el reloj local `Europe/Madrid` marca las 09:00, 12:00, 14:00 o 18:00. Esto evita fijar manualmente UTC+1/UTC+2 y mantiene las horas locales durante el horario de verano e invierno. También puede lanzarse manualmente desde Actions.

## Ejecución y pruebas
Requisitos: Python 3.12 y Node.js 20+ para las pruebas de contrato.

- Importación manual: `python scripts/import_wordpress.py`
- Pruebas: `npm test`

El importador aplica reintentos, valida el host y el MIME de las imágenes, limita cada descarga a 12 MiB, escribe archivos mediante reemplazo atómico y solo actualiza los archivos que han cambiado.

La Action necesita permiso `contents: write` para poder guardar los artículos en `main`. No requiere una clave WordPress para contenido público. Si la API pública pasa a requerir autenticación, se deberá configurar un secreto en GitHub y añadirlo como cabecera en el importador; nunca se debe escribir en el código fuente.

## YouTube
El bloque lateral sigue consultando YouTube Data API v3, identifica el canal por `@el_farolillo_rojo` y muestra los cuatro vídeos más recientes de más de 180 segundos (excluye Shorts). Para activarlo, crea y restringe una API key en Google Cloud y configúrala en `CONFIG.YOUTUBE_API_KEY` al principio de `app.js`. La clave será pública en el JavaScript, por lo que debe limitarse a YouTube Data API v3 y al dominio de la web.

## Publicación
Web estática sin framework. Para GitHub Pages: Settings → Pages → Build and deployment → Deploy from a branch → main → /(root).
