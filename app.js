// Conexión directa con el CMS WordPress y YouTube Data API.
// No se carga ningún framework ni dependencia de terceros.
const CONFIG = {
  WP_API_URL: "https://elfarolillorojo.com",
  YOUTUBE_HANDLE: "@el_farolillo_rojo",
  // Añade una clave de YouTube Data API v3 restringida al dominio de la web.
  YOUTUBE_API_KEY: ""
};
const $ = (selector) => document.querySelector(selector);
const PAGE_SIZE = 24;
let currentPage = 1;
let loadingMore = false;
let hasMorePosts = true;

const escapeHTML = (value = "") => String(value).replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const stripHTML = (value = "") => { const node=document.createElement("div"); node.innerHTML=value; return (node.textContent||"").trim(); };
const dateLabel = (value) => {
  if (!value) return "";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? "" : new Intl.DateTimeFormat("es-ES", {day:"2-digit",month:"short",year:"numeric"}).format(d);
};
const titleOf = (post) => stripHTML(post.title?.rendered || "Noticia");
const excerptOf = (post) => stripHTML(post.excerpt?.rendered || "").replace(/\s+/g," ").slice(0,230);
const imageOf = (post) => {
  const media = post._embedded?.["wp:featuredmedia"]?.[0];
  const sizes = media?.media_details?.sizes || {};
  return sizes.large?.source_url || sizes.medium_large?.source_url || media?.source_url || "";
};
const categoryOf = (post) => {
  const terms = post._embedded?.["wp:term"]?.flat() || [];
  return terms.find(term => term.taxonomy === "category")?.name || "Actualidad";
};
function articleCard(post) {
  const image = imageOf(post);
  return '<article class="article-card"><a href="' + escapeHTML(post.link || "#") + '">' +
    (image ? '<img class="article-image" src="' + escapeHTML(image) + '" alt="" loading="lazy" decoding="async">' : '<div class="article-image"></div>') +
    '<div class="article-copy"><span class="category">' + escapeHTML(categoryOf(post)) + '</span><h3>' + escapeHTML(titleOf(post)) +
    '</h3><p>' + escapeHTML(excerptOf(post)) + '</p><div class="article-meta small"><span>' + escapeHTML(dateLabel(post.date)) +
    '</span><span>Leer más ↗</span></div></div></a></article>';
}
function renderTicker(posts) {
  const titles = posts.slice(0,5).map(post => '<a class="ticker-item" href="' + escapeHTML(post.link || "#") + '">' + escapeHTML(titleOf(post)) + '</a>').join("");
  $("#ticker-track").innerHTML = titles ? titles + titles : '<span class="ticker-placeholder">No hay noticias recientes disponibles.</span>';
}
function renderFeatured(post) {
  const image = imageOf(post);
  $("#featured-article").innerHTML = '<a class="featured-link" href="' + escapeHTML(post.link || "#") + '">' +
    (image ? '<img class="featured-image" src="' + escapeHTML(image) + '" alt="" fetchpriority="high">' : '<div class="featured-image"></div>') +
    '<div class="featured-copy"><span class="category">' + escapeHTML(categoryOf(post)) + ' / DESTACADO</span><h1>' +
    escapeHTML(titleOf(post)) + '</h1><p>' + escapeHTML(excerptOf(post)) + '</p><div class="article-meta"><span>' +
    escapeHTML(dateLabel(post.date)) + '</span><span>Leer artículo ↗</span></div></div></a>';
}
function renderArticleBatch(posts, append=false) {
  const markup = posts.map(articleCard).join("");
  if (append) $("#articles-grid").insertAdjacentHTML("beforeend", markup);
  else $("#articles-grid").innerHTML = markup || '<p class="empty-message">Todavía no hay más artículos publicados.</p>';
}
async function fetchPostPage(page) {
  const params = new URLSearchParams({
    per_page: String(PAGE_SIZE),
    page: String(page),
    orderby: "date",
    order: "desc",
    _embed: "1"
  });
  const response = await fetch(CONFIG.WP_API_URL + "/wp-json/wp/v2/posts?" + params.toString(), {headers:{Accept:"application/json"}});
  if (!response.ok) throw new Error("WordPress respondió " + response.status);
  const posts = await response.json();
  if (!Array.isArray(posts)) throw new Error("La API de WordPress no devolvió una lista de artículos.");
  return posts;
}
async function loadArticles() {
  const button = $("#load-more");
  const status = $("#articles-status");
  try {
    const posts = await fetchPostPage(1);
    if (!posts.length) throw new Error("WordPress no ha devuelto artículos publicados.");
    renderTicker(posts);
    renderFeatured(posts[0]);
    renderArticleBatch(posts.slice(1));
    currentPage = 1;
    hasMorePosts = posts.length === PAGE_SIZE;
    button.hidden = !hasMorePosts;
    $("#content-updated").textContent = "Actualizado " + new Intl.DateTimeFormat("es-ES",{hour:"2-digit",minute:"2-digit"}).format(new Date());
    status.textContent = "";
  } catch (error) {
    console.error("No se pudieron cargar las noticias:", error);
    $("#ticker-track").innerHTML = '<span class="ticker-placeholder">No se pudo conectar con la actualidad.</span>';
    $("#featured-article").innerHTML = '<div class="empty-message">No se ha podido cargar el artículo destacado.</div>';
    $("#articles-grid").innerHTML = '<div class="empty-message">Comprueba que la API REST de WordPress esté disponible y permita este dominio.</div>';
    status.textContent = "Error al conectar con el periódico. Puede ser necesario habilitar CORS en WordPress.";
    button.hidden = true;
  }
}
async function loadMoreArticles() {
  if (loadingMore || !hasMorePosts) return;
  loadingMore = true;
  const button = $("#load-more");
  const status = $("#articles-status");
  button.disabled = true;
  button.textContent = "Cargando…";
  try {
    const posts = await fetchPostPage(currentPage + 1);
    if (posts.length) {
      renderArticleBatch(posts, true);
      currentPage += 1;
    }
    hasMorePosts = posts.length === PAGE_SIZE;
    button.hidden = !hasMorePosts;
    status.textContent = "";
  } catch (error) {
    console.error("No se pudieron cargar más artículos:", error);
    status.textContent = "No se han podido cargar más noticias. Inténtalo de nuevo.";
  } finally {
    loadingMore = false;
    button.disabled = false;
    button.innerHTML = 'Cargar más noticias <span aria-hidden="true">→</span>';
  }
}

function parseDuration(iso) {
  const match = (iso || "").match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/);
  if (!match) return 0;
  return Number(match[1]||0)*3600 + Number(match[2]||0)*60 + Number(match[3]||0);
}
function formatDuration(seconds) {
  const minutes = Math.floor(seconds/60);
  return minutes >= 60 ? Math.floor(minutes/60) + " h " + String(minutes%60).padStart(2,"0") + " min" : minutes + " min";
}
async function youtubeRequest(endpoint, params) {
  const url = new URL("https://www.googleapis.com/youtube/v3/" + endpoint);
  Object.entries({...params,key:CONFIG.YOUTUBE_API_KEY}).forEach(([key,value])=>url.searchParams.set(key,value));
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok || data.error) throw new Error(data.error?.message || "YouTube API error");
  return data;
}
function renderVideos(videos) {
  if (!videos.length) {
    $("#youtube-videos").innerHTML = '<p class="empty-message">Todavía no hay vídeos largos disponibles.</p>';
    return;
  }
  $("#youtube-videos").innerHTML = videos.slice(0,4).map(video => {
    const thumb = video.snippet.thumbnails.high?.url || video.snippet.thumbnails.medium?.url || "";
    const duration = parseDuration(video.contentDetails.duration);
    return '<a class="video-card" href="https://www.youtube.com/watch?v=' + encodeURIComponent(video.id) + '" target="_blank" rel="noopener noreferrer">' +
      '<span class="video-play"><img class="video-thumb" src="' + escapeHTML(thumb) + '" alt="" loading="lazy"></span>' +
      '<span class="video-copy"><h3>' + escapeHTML(video.snippet.title) + '</h3><span>' +
      escapeHTML(dateLabel(video.snippet.publishedAt)) + ' · ' + formatDuration(duration) + '</span></span></a>';
  }).join("");
}
async function loadVideos() {
  if (!CONFIG.YOUTUBE_API_KEY) {
    $("#youtube-videos").innerHTML = '<p class="empty-message">Falta configurar la clave de YouTube Data API v3 para mostrar automáticamente los últimos vídeos largos.</p>';
    return;
  }
  const cacheKey = "efr_youtube_long_videos_v1";
  try {
    const cached = JSON.parse(localStorage.getItem(cacheKey) || "null");
    if (cached && Date.now() - cached.savedAt < 60*60*1000 && Array.isArray(cached.items)) {
      renderVideos(cached.items);
      return;
    }
  } catch (_) {}
  try {
    const channelData = await youtubeRequest("channels", {part:"id,contentDetails",forHandle:CONFIG.YOUTUBE_HANDLE});
    const channel = channelData.items?.[0];
    const uploadsId = channel?.contentDetails?.relatedPlaylists?.uploads;
    if (!uploadsId) throw new Error("No se ha encontrado el canal de YouTube.");
    const playlistData = await youtubeRequest("playlistItems", {part:"contentDetails",playlistId:uploadsId,maxResults:"50"});
    const ids = (playlistData.items || []).map(item=>item.contentDetails?.videoId).filter(Boolean);
    if (!ids.length) { renderVideos([]); return; }
    const detailData = await youtubeRequest("videos", {part:"snippet,contentDetails",id:ids.join(","),maxResults:"50"});
    const longVideos = (detailData.items || [])
      .filter(video => parseDuration(video.contentDetails?.duration) > 180)
      .sort((a,b)=>new Date(b.snippet.publishedAt)-new Date(a.snippet.publishedAt))
      .slice(0,4);
    renderVideos(longVideos);
    try { localStorage.setItem(cacheKey,JSON.stringify({savedAt:Date.now(),items:longVideos})); } catch (_) {}
  } catch (error) {
    console.error("No se pudieron cargar los vídeos de YouTube:",error);
    $("#youtube-videos").innerHTML = '<p class="empty-message">No se han podido cargar los vídeos. Revisa la clave y las restricciones de YouTube Data API.</p>';
  }
}

const menuToggle = $(".menu-toggle");
menuToggle.addEventListener("click", () => {
  const nav = $("#main-nav");
  const expanded = menuToggle.getAttribute("aria-expanded") === "true";
  menuToggle.setAttribute("aria-expanded", String(!expanded));
  menuToggle.setAttribute("aria-label", expanded ? "Abrir menú" : "Cerrar menú");
  nav.classList.toggle("open", !expanded);
});
$("#main-nav").addEventListener("click", event => {
  if (event.target.closest("a")) {
    $("#main-nav").classList.remove("open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Abrir menú");
  }
});
$("#load-more").addEventListener("click",loadMoreArticles);
$("#year").textContent = new Date().getFullYear();
loadArticles();
loadVideos();