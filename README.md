# El Farolillo Rojo

Periódico digital de actualidad y contenidos de ciclismo.

## Estructura
- \`index.html\`: portada y estructura semántica.
- \`styles.css\`: diseño responsive.
- \`app.js\`: renderiza el contenido recibido en JSON.
- \`data/content.json\`: snapshot público de noticias y vídeos.
- \`scripts/refresh_content.py\`: sincroniza las publicaciones de WordPress y los vídeos largos.
- \`.github/workflows/refresh-content.yml\`: ejecuta la sincronización cada hora.

## Contenido dinámico
La web utiliza un JSON propio para no depender de llamadas externas desde el navegador ni de CORS.
GitHub Actions consulta la API REST de WordPress en \`https://elfarolillorojo.com/wp-json/wp/v2/posts\`, obtiene las 100 publicaciones más recientes y actualiza \`data/content.json\`. La noticia más reciente aparece como destacada; las cinco primeras alimentan el ribete de actualidad y las demás aparecen en la cuadrícula.

## Vídeos largos de YouTube
El workflow usa YouTube Data API v3 y filtra vídeos de más de 180 segundos para evitar mezclar Shorts con vídeos largos. El identificador de canal se resuelve a partir del handle \`@el_farolillo_rojo\`.

Para activar el bloque:
1. Crea una API key en Google Cloud con YouTube Data API v3 habilitada.
2. En GitHub, abre Settings → Secrets and variables → Actions → New repository secret.
3. Crea el secret \`YOUTUBE_API_KEY\` con esa clave.
4. En Actions, ejecuta manualmente **Refresh homepage content** una vez (o espera a la siguiente ejecución horaria).

La clave permanece en GitHub Actions y nunca se publica en el JavaScript del navegador. La sincronización recupera los cuatro vídeos largos más recientes.

## Publicación
Es una web estática sin framework, proceso de build ni dependencias JavaScript. Se puede publicar desde GitHub Pages o cualquier alojamiento estático. Para GitHub Pages: Settings → Pages → Build and deployment → Deploy from a branch → main → /(root).

El primer flujo de actualización se activa cuando se incorpora el workflow. Las siguientes sincronizaciones se ejecutan cada hora.

## Rendimiento
- HTML, CSS y JavaScript nativos.
- El navegador descarga un único JSON propio.
- Imágenes de artículos con carga diferida; la imagen principal se prioriza.
- Sin framework, gestor de paquetes ni bundle.
- Diseño responsive y soporte para \`prefers-reduced-motion\`.
