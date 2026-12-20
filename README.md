# El Farolillo Rojo

Periódico digital independiente especializado en ciclismo.

## Archivos
- `index.html`: portada y estructura semántica.
- `styles.css`: diseño responsive, sin framework.
- `app.js`: carga dinámica de artículos y feed de YouTube.
- `assets/`: marca y favicon SVG.

## Noticias dinámicas
La portada consume la API REST pública de WordPress: `/wp-json/wp/v2/posts?per_page=13&orderby=date&order=desc&_embed=1`.
En `app.js`, configura `CONFIG.WP_API_URL` con el dominio definitivo del WordPress editorial. El artículo más reciente se muestra como destacado; las cinco primeras entradas alimentan el ticker y el resto aparece en la cuadrícula.
El WordPress debe permitir CORS desde el dominio público de esta web. No se debe incluir ningún token privado en el navegador.

## YouTube
Configura `CONFIG.YOUTUBE_CHANNEL_ID` en `app.js` con el ID real del canal (no el @handle). Se consume el RSS público del canal y se muestran sus vídeos recientes.
Nota: el RSS no permite distinguir de forma fiable vídeos largos de Shorts. Para filtrar estrictamente por duración, completar con YouTube Data API y una clave restringida por dominio, o un feed editorial propio.

## Publicación
Web estática sin build ni dependencias. Se puede publicar desde GitHub Pages o cualquier hosting estático. Para GitHub Pages: Settings → Pages → Deploy from a branch → main → /(root).

## Rendimiento
HTML, CSS y JavaScript nativos; imágenes de artículos con lazy loading (salvo la destacada); diseño responsive; soporte para `prefers-reduced-motion`.
