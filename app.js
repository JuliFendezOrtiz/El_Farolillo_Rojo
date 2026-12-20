// La web lee un JSON estático actualizado automáticamente por GitHub Actions.
// Así no necesita llamadas externas desde el navegador ni dependencias JavaScript.
const $ = (selector) => document.querySelector(selector);
const escapeHTML = (value = "") => String(value).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const dateLabel = (value) => {
  if (!value) return "";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? "" : new Intl.DateTimeFormat("es-ES", {day:"2-digit", month:"short", year:"numeric"}).format(d);
};
function renderTicker(posts) {
  const headlines = posts.slice(0, 5).map(p => '<a class="ticker-item" href="' + escapeHTML(p.url || "#") + '">' + escapeHTML(p.title) + '</a>').join("");
  $("#ticker-track").innerHTML = headlines ? headlines + headlines : '<span class="ticker-placeholder">No hay noticias recientes disponibles.</span>';
}
function renderFeatured(post) {
  const image = post.image ? '<img class="featured-image" src="' + escapeHTML(post.image) + '" alt="" fetchpriority="high">' : '<div class="featured-image"></div>';
  $("#featured-article").innerHTML = '<a class="featured-link" href="' + escapeHTML(post.url || "#") + '">' + image +
    '<div class="featured-copy"><span class="category">' + escapeHTML(post.category || "Actualidad") + ' / DESTACADO</span>' +
    '<h1>' + escapeHTML(post.title) + '</h1><p>' + escapeHTML(post.excerpt || "") + '</p>' +
    '<div class="article-meta"><span>' + escapeHTML(dateLabel(post.date)) + '</span><span>Leer artículo ↗</span></div></div></a>';
}
function renderArticles(posts) {
  const articles = posts.slice(1);
  $("#articles-grid").innerHTML = articles.length ? articles.map(post => {
    const image = post.image ? '<img class="article-image" src="' + escapeHTML(post.image) + '" alt="" loading="lazy" decoding="async">' : '<div class="article-image"></div>';
    return '<article class="article-card"><a href="' + escapeHTML(post.url || "#") + '">' + image +
      '<div class="article-copy"><span class="category">' + escapeHTML(post.category || "Actualidad") + '</span>' +
      '<h3>' + escapeHTML(post.title) + '</h3><p>' + escapeHTML(post.excerpt || "") + '</p>' +
      '<div class="article-meta small"><span>' + escapeHTML(dateLabel(post.date)) + '</span><span>Leer más ↗</span></div></div></a></article>';
  }).join("") : '<p class="empty-message">Todavía no hay más artículos publicados.</p>';
}
function renderVideos(videos, configured) {
  const list = videos.slice(0, 4);
  if (!list.length) {
    $("#youtube-videos").innerHTML = configured
      ? '<p class="empty-message">No hay vídeos largos recientes disponibles.</p>'
      : '<p class="empty-message">El feed de vídeos se activará al configurar la clave de YouTube en GitHub.</p>';
    return;
  }
  $("#youtube-videos").innerHTML = list.map(video => {
    const thumbnail = video.thumbnail ? '<img class="video-thumb" src="' + escapeHTML(video.thumbnail) + '" alt="" loading="lazy">' : '<span class="video-thumb"></span>';
    return '<a class="video-card" href="' + escapeHTML(video.url) + '" target="_blank" rel="noopener noreferrer">' +
      '<span class="video-play">' + thumbnail + '</span><span class="video-copy"><h3>' + escapeHTML(video.title) +
      '</h3><span>' + escapeHTML(dateLabel(video.publishedAt)) + ' · ' + escapeHTML(video.durationLabel || "YouTube") + '</span></span></a>';
  }).join("");
}
async function loadContent() {
  try {
    const response = await fetch("data/content.json", {cache:"no-cache"});
    if (!response.ok) throw new Error("No se pudo leer el contenido publicado");
    const content = await response.json();
    const posts = Array.isArray(content.posts) ? content.posts : [];
    if (posts.length) {
      renderTicker(posts);
      renderFeatured(posts[0]);
      renderArticles(posts);
    } else {
      $("#ticker-track").innerHTML = '<span class="ticker-placeholder">La actualidad estará disponible tras la primera sincronización.</span>';
      $("#featured-article").innerHTML = '<div class="empty-message">La portada mostrará aquí la última noticia publicada.</div>';
      $("#articles-grid").innerHTML = '<div class="empty-message">Los artículos aparecerán automáticamente al sincronizar el periódico.</div>';
    }
    renderVideos(Array.isArray(content.videos) ? content.videos : [], Boolean(content.youtube_configured));
    if (content.updated_at) $("#content-updated").textContent = "Actualizado " + dateLabel(content.updated_at);
  } catch (error) {
    console.warn("No se pudo cargar el contenido:", error);
    $("#ticker-track").innerHTML = '<span class="ticker-placeholder">No se pudo actualizar la actualidad.</span>';
    $("#featured-article").innerHTML = '<div class="empty-message">No se ha podido cargar el artículo destacado.</div>';
    $("#articles-grid").innerHTML = '<div class="empty-message">No se han podido cargar los artículos.</div>';
    $("#youtube-videos").innerHTML = '<p class="empty-message">No se han podido cargar los vídeos.</p>';
  }
}
const menuToggle = $(".menu-toggle");
menuToggle.addEventListener("click", () => {
  const nav = $("#main-nav");
  const isOpen = menuToggle.getAttribute("aria-expanded") === "true";
  menuToggle.setAttribute("aria-expanded", String(!isOpen));
  menuToggle.setAttribute("aria-label", isOpen ? "Abrir menú" : "Cerrar menú");
  nav.classList.toggle("open", !isOpen);
});
$("#main-nav").addEventListener("click", event => {
  if (event.target.closest("a")) {
    $("#main-nav").classList.remove("open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Abrir menú");
  }
});
$("#year").textContent = new Date().getFullYear();
loadContent();