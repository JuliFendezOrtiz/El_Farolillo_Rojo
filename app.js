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
  $("#featured-article").innerHTML='<a class="featured-link" href="'+escapeHTML(articleUrl(post))+'">'+
    (post.featured_image?'<img class="featured-image" src="'+escapeHTML(sitePath(post.featured_image))+'" alt="" fetchpriority="high">':'<div class="featured-image"></div>')+
    '<div class="featured-copy"><span class="category">'+escapeHTML(categoryOf(post))+' / DESTACADO</span><h1>'+
    escapeHTML(titleOf(post))+'</h1><p>'+escapeHTML(excerptOf(post))+'</p><div class="article-meta"><span>'+escapeHTML(dateLabel(post.date))+
    '</span><span>Leer artículo ↗</span></div></div></a>';
}
async function loadArticles() {
  const button=$("#load-more"), status=$("#articles-status");
  try {
    const response=await fetch(sitePath("content/posts.json"),{cache:"no-store"});
    if(!response.ok) throw new Error("No se pudo leer el catálogo local.");
    const posts=await response.json();
    if(!Array.isArray(posts)||!posts.length) throw new Error("No hay artículos importados todavía.");
    renderTicker(posts); renderFeatured(posts[0]);
    $("#articles-grid").innerHTML=posts.slice(1).map(articleCard).join("")||'<p class="empty-message">Todavía no hay más artículos publicados.</p>';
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
function parseDuration(iso) {
  const m=(iso||"").match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/);
  return m?Number(m[1]||0)*3600+Number(m[2]||0)*60+Number(m[3]||0):0;
}
function formatDuration(seconds) {
  const minutes=Math.floor(seconds/60);
  return minutes>=60?Math.floor(minutes/60)+" h "+String(minutes%60).padStart(2,"0")+" min":minutes+" min";
}
async function youtubeRequest(endpoint,params) {
  const url=new URL("https://www.googleapis.com/youtube/v3/"+endpoint);
  Object.entries({...params,key:CONFIG.YOUTUBE_API_KEY}).forEach(([k,v])=>url.searchParams.set(k,v));
  const response=await fetch(url,{cache:"no-store"}), data=await response.json();
  if(!response.ok||data.error) throw new Error(data.error?.message||"YouTube API error");
  return data;
}
function renderVideos(videos) {
  if(!videos.length){$("#youtube-videos").innerHTML='<p class="empty-message">Todavía no hay vídeos largos disponibles.</p>';return;}
  $("#youtube-videos").innerHTML=videos.slice(0,4).map(video=>{
    const thumb=video.snippet.thumbnails.high?.url||video.snippet.thumbnails.medium?.url||"";
    return '<a class="video-card" href="https://www.youtube.com/watch?v='+encodeURIComponent(video.id)+'" target="_blank" rel="noopener noreferrer">'+
      '<span class="video-play"><img class="video-thumb" src="'+escapeHTML(thumb)+'" alt="" loading="lazy"></span>'+
      '<span class="video-copy"><h3>'+escapeHTML(video.snippet.title)+'</h3><span>'+escapeHTML(dateLabel(video.snippet.publishedAt))+' · '+formatDuration(parseDuration(video.contentDetails.duration))+'</span></span></a>';
  }).join("");
}
async function loadVideos(){
  if(!CONFIG.YOUTUBE_API_KEY){$("#youtube-videos").innerHTML='<p class="empty-message">Falta configurar la clave de YouTube Data API v3 para mostrar automáticamente los últimos vídeos largos.</p>';return;}
  const cacheKey="efr_youtube_long_videos_v2";
  try{
    const cached=JSON.parse(localStorage.getItem(cacheKey)||"null");
    if(cached&&Date.now()-cached.savedAt<3600000&&Array.isArray(cached.items)){renderVideos(cached.items);return;}
  }catch(_){}
  try{
    const channel=(await youtubeRequest("channels",{part:"id,contentDetails",forHandle:CONFIG.YOUTUBE_HANDLE})).items?.[0];
    const uploadsId=channel?.contentDetails?.relatedPlaylists?.uploads;
    if(!uploadsId)throw new Error("No se ha encontrado el canal de YouTube.");
    const playlist=await youtubeRequest("playlistItems",{part:"contentDetails",playlistId:uploadsId,maxResults:"50"});
    const ids=(playlist.items||[]).map(x=>x.contentDetails?.videoId).filter(Boolean);
    if(!ids.length){renderVideos([]);return;}
    const details=await youtubeRequest("videos",{part:"snippet,contentDetails",id:ids.join(","),maxResults:"50"});
    const long=(details.items||[]).filter(v=>parseDuration(v.contentDetails?.duration)>180)
      .sort((a,b)=>new Date(b.snippet.publishedAt)-new Date(a.snippet.publishedAt)).slice(0,4);
    renderVideos(long);
    try{localStorage.setItem(cacheKey,JSON.stringify({savedAt:Date.now(),items:long}));}catch(_){}
  }catch(error){console.error("YouTube:",error);$("#youtube-videos").innerHTML='<p class="empty-message">No se han podido cargar los vídeos.</p>';}
}

const CONFIG={YOUTUBE_HANDLE:"@el_farolillo_rojo",YOUTUBE_API_KEY:"AIzaSyBse8zv-1Z00eBF7a5-uwJCGKmLau0dtew"};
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
