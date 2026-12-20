# El Farolillo Rojo

Periódico digital de actualidad y contenidos de ciclismo.

## Estructura
- \`index.html\`: portada y estructura semántica.
- \`styles.css\`: diseño responsive.
- \`app.js\`: carga artículos desde WordPress y vídeos largos desde YouTube.
- \`assets/\`: marca y favicon SVG.
- \`tienda/\`: página inicial de la tienda.

## Noticias de WordPress
La portada consume directamente la API REST pública del WordPress editorial:
\`https://elfarolillorojo.com/wp-json/wp/v2/posts\`.

Se muestran la publicación más reciente como destacada, los cinco titulares más recientes en el ticker y el resto de artículos en la cuadrícula. La cuadrícula incluye paginación progresiva con «Cargar más noticias», para recorrer el archivo sin descargarlo entero al entrar.

Si la web se publica en un dominio distinto al WordPress y el navegador bloquea la petición, añade el dominio definitivo a los orígenes permitidos de WordPress mediante el filtro \`rest_allowed_cors_origins\` o un plugin de CORS. No se debe desactivar CORS globalmente.

Ejemplo para añadir al \`functions.php\` del tema hijo (sustituye el dominio):
\`\`\`php
add_filter('rest_allowed_cors_origins', function ($origins) {
    $origins[] = 'https://TU-DOMINIO-DE-LA-WEB';
    return $origins;
});
\`\`\`

## Vídeos largos de YouTube
El bloque lateral consulta YouTube Data API v3, identifica el canal por el handle \`@el_farolillo_rojo\` y muestra los cuatro vídeos más recientes de más de 180 segundos (excluye Shorts). La lista queda cacheada una hora en el navegador.

Para activarlo:
1. Crea una API key en Google Cloud y habilita YouTube Data API v3.
2. En Google Cloud restringe la clave a YouTube Data API v3 y a los dominios HTTP de la web (cuando se conozca el dominio final).
3. Copia la clave en \`CONFIG.YOUTUBE_API_KEY\` al principio de \`app.js\`.

La clave será visible en el JavaScript público, por lo que es imprescindible aplicar las restricciones anteriores. No uses una clave sin restricciones.

## Publicación
Es una web estática sin framework, proceso de build ni dependencias JavaScript. Se puede publicar desde GitHub Pages o cualquier alojamiento estático.

Para GitHub Pages: Settings → Pages → Build and deployment → Deploy from a branch → main → /(root).

## Rendimiento
- HTML, CSS y JavaScript nativos.
- Sin framework, gestor de paquetes ni bundle.
- Imágenes de noticias con carga diferida; la imagen principal se prioriza.
- La portada carga 24 noticias por petición y permite continuar bajo demanda.
- Datos procedentes de las API oficiales de WordPress y YouTube.
- Diseño responsive y soporte para \`prefers-reduced-motion\`.
