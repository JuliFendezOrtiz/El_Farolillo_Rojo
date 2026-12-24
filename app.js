const $ = (selector) => document.querySelector(selector);
const escapeHTML = (value = "") => String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const stripHTML = (value = "") => { const node=document.createElement("div"); node.innerHTML=value; return (node.textContent||"").trim(); };
const dateLabel = value => {
  if (!value) return "";
  const d=new Date(value);
  return Number.isNaN(d.getTime()) ? "" : new Intl.DateTimeFormat("es-ES",{day:"2-digit",month:"short",year:"numeric"}).format(d);
};
const titleOf = post => post.title || "Noticia";
const excerptOf = post => stripHTML(post.excerpt || "").replace(/\s+/g," ").slice(0,230);
const categoryOf = post => post.categories?.[0]?.name || "Actualidad";
const sitePath = path => "./" + String(path).replace(/^\/+/, "");
const articleUrl = post => sitePath("noticias/" + encodeURIComponent(post.slug) + "/");
function articleCard(post) {
  return '<article class="article-card"><a href="'+escapeHTML(articleUrl(post))+'">'+
    (post.featured_image?'<img class="article-image" src="'+escapeHTML(sitePath(post.featured_image))+'" alt="" loading="lazy" decoding="async">':'<div class="article-image"></div>')+
    '<div class="article-copy"><span class="category">'+escapeHTML(categoryOf(post))+'</span><h3>'+escapeHTML(titleOf(post))+'</h3><p>'+
    escapeHTML(excerptOf(post))+'</p><div class="article-meta small"><span>'+escapeHTML(dateLabel(post.date))+'</span><span>Leer más ↗</span></div></div></a></article>';
}
function renderTicker(posts) {
  const links=posts.slice(0,5).map(post=>'<a class="ticker-item" href="'+escapeHTML(articleUrl(post))+'">'+escapeHTML(titleOf(post))+'</a>').join("");
  $("#ticker-track").innerHTML=links?links+links:'<span class="ticker-placeholder">No hay noticias recientes disponibles.</span>';
}
function renderFeatured(post) {
  $("#featured-article").innerHTML='<a class="comic-feature" href="'+escapeHTML(articleUrl(post))+'" aria-label="'+escapeHTML(titleOf(post))+'">'+
    '<span class="comic-image-wrap">'+(post.featured_image?'<img class="comic-image" src="'+escapeHTML(sitePath(post.featured_image))+'" alt="" fetchpriority="high" decoding="async">':'<span class="comic-image comic-placeholder"></span>')+'<span class="comic-burst">ÚLTIMA<br>HORA</span></span>'+
    '<span class="comic-caption"><span class="category">'+escapeHTML(categoryOf(post))+' / ARTÍCULO PRINCIPAL</span><span class="comic-title">'+escapeHTML(titleOf(post))+'</span><span class="comic-excerpt">'+escapeHTML(excerptOf(post))+'</span><span class="comic-meta">'+escapeHTML(dateLabel(post.date))+' · LEER ARTÍCULO ↗</span></span></a>';
}
function renderLatestStories(posts) {
  const stories=posts.slice(1);
  $("#articles-grid").innerHTML=stories.map(post=>
    '<a class="lead-story" href="'+escapeHTML(articleUrl(post))+'" aria-label="'+escapeHTML(titleOf(post))+'">'+
    '<span class="lead-story-image-wrap">'+(post.featured_image?'<img class="lead-story-image" src="'+escapeHTML(sitePath(post.featured_image))+'" alt="" loading="lazy" decoding="async">':'<span class="lead-story-image lead-story-placeholder"></span>')+'</span>'+
    '<span class="lead-story-copy"><span class="category">'+escapeHTML(categoryOf(post))+'</span><span class="lead-story-title">'+escapeHTML(titleOf(post))+'</span></span></a>'
  ).join("")||'<p class="empty-message">Todavía no hay más artículos publicados.</p>';
}
async function loadArticles() {
  const button=$("#load-more"), status=$("#articles-status");
  try {
    const response=await fetch(sitePath("content/posts.json"),{cache:"no-store"});
    if(!response.ok) throw new Error("No se pudo leer el catálogo local.");
    const posts=await response.json();
    if(!Array.isArray(posts)||!posts.length) throw new Error("No hay artículos importados todavía.");
    renderTicker(posts); renderFeatured(posts[0]); renderLatestStories(posts);
    $("#articles-grid").innerHTML=posts.map(articleCard).join("")||'<p class="empty-message">Todavía no hay más artículos publicados.</p>';
    button.hidden=true;
    $("#content-updated").textContent="Contenido sincronizado desde el repositorio";
    status.textContent="";
  } catch(error) {
    console.error("No se pudieron cargar las noticias locales:",error);
    $("#ticker-track").innerHTML='<span class="ticker-placeholder">No hay noticias locales disponibles.</span>';
    $("#featured-article").innerHTML='<div class="empty-message">El catálogo local todavía no está disponible.</div>';
    $("#articles-grid").innerHTML='<div class="empty-message">Se mostrarán las noticias cuando termine la primera sincronización.</div>';
    status.textContent="No se ha podido leer el contenido local. La página no consulta WordPress desde el navegador.";
    button.hidden=true;
  }
}
function renderVideos(items){
  const target=$("#youtube-videos");
  if(!items.length){target.innerHTML='<p class="empty-message">Todavía no hay vídeos disponibles. <a href="https://www.youtube.com/@el_farolillo_rojo" target="_blank" rel="noopener noreferrer">Visita nuestro canal.</a></p>';return;}
  target.innerHTML=items.slice(0,4).map(video=>{
    const published=video.published || "";
    return '<a class="video-card" href="'+escapeHTML(video.url)+'" target="_blank" rel="noopener noreferrer"><span class="video-play"><img class="video-thumb" src="'+escapeHTML(video.thumbnail)+'" alt="" loading="lazy" decoding="async"></span><span class="video-copy"><h3>'+escapeHTML(video.title)+'</h3><span>'+escapeHTML(dateLabel(published))+'</span></span></a>';
  }).join("");
}
async function loadVideos(){
  const target=$("#youtube-videos");
  try{
    const response=await fetch(sitePath("content/youtube-videos.json"),{cache:"no-store"});
    if(!response.ok) throw new Error("El catálogo de YouTube todavía no está disponible.");
    const items=await response.json();
    if(!Array.isArray(items)) throw new Error("Formato de catálogo no válido.");
    renderVideos(items);
  }catch(error){
    console.error("YouTube:",error);
    target.innerHTML='<p class="empty-message">No se han podido actualizar los vídeos. <a href="https://www.youtube.com/@el_farolillo_rojo" target="_blank" rel="noopener noreferrer">Ver el canal en YouTube ↗</a></p>';
  }
}

const menuToggle=$(".menu-toggle");
menuToggle.addEventListener("click",()=>{
  const nav=$("#main-nav"),expanded=menuToggle.getAttribute("aria-expanded")==="true";
  menuToggle.setAttribute("aria-expanded",String(!expanded));
  menuToggle.setAttribute("aria-label",expanded?"Abrir menú":"Cerrar menú");
  nav.classList.toggle("open",!expanded);
});
$("#main-nav").addEventListener("click",event=>{
  if(event.target.closest("a")){$("#main-nav").classList.remove("open");menuToggle.setAttribute("aria-expanded","false");menuToggle.setAttribute("aria-label","Abrir menú");}
});
$("#year").textContent=new Date().getFullYear();
loadArticles();
loadVideos();
