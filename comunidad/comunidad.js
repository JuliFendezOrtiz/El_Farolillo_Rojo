(() => {
  const menuToggle = document.querySelector(".menu-toggle");
  const nav = document.querySelector("#main-nav");
  if (menuToggle && nav) {
    menuToggle.addEventListener("click", () => {
      const expanded = menuToggle.getAttribute("aria-expanded") === "true";
      menuToggle.setAttribute("aria-expanded", String(!expanded));
      menuToggle.setAttribute("aria-label", expanded ? "Abrir menú" : "Cerrar menú");
      nav.classList.toggle("open", !expanded);
    });
    nav.addEventListener("click", event => {
      if (event.target.closest("a")) {
        nav.classList.remove("open");
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Abrir menú");
      }
    });
  }
  const year = document.querySelector("#year");
  if (year) year.textContent = new Date().getFullYear();

  // X ofrece un timeline embebido oficial y dinámico. Instagram limita los feeds
  // públicos sin autenticación; mantenemos un embed de perfil oficial con enlace de salida.
  const xFrame = document.createElement("iframe");
  xFrame.title = "Publicaciones recientes de El Farolillo Rojo en X";
  xFrame.loading = "lazy";
  xFrame.referrerPolicy = "strict-origin-when-cross-origin";
  xFrame.src = "https://syndication.twitter.com/srv/timeline-profile/screen-name/Farolillo_Rouge";
  xFrame.setAttribute("allowtransparency", "true");
  xFrame.style.height = "500px";
  const xFeed = document.querySelector(".x-feed");
  if (xFeed) {
    const loading = xFeed.querySelector("[data-feed-loading]");
    xFeed.insertBefore(xFrame, loading);
    xFrame.addEventListener("load", () => { if (loading) loading.remove(); });
    xFrame.addEventListener("error", () => { if (loading) loading.textContent = "No se ha podido cargar el timeline dentro de esta página."; });
  }

  const instagramFrame = document.createElement("iframe");
  instagramFrame.title = "Perfil de Instagram de El Farolillo Rojo";
  instagramFrame.loading = "lazy";
  instagramFrame.referrerPolicy = "strict-origin-when-cross-origin";
  instagramFrame.src = "https://www.instagram.com/farolillo_rouge/embed";
  instagramFrame.style.height = "500px";
  const instagramFeed = document.querySelector(".instagram-feed");
  if (instagramFeed) {
    const loading = instagramFeed.querySelector("[data-feed-loading]");
    instagramFeed.insertBefore(instagramFrame, loading);
    instagramFrame.addEventListener("load", () => { if (loading) loading.remove(); });
    instagramFrame.addEventListener("error", () => { if (loading) loading.textContent = "Instagram puede limitar la vista previa; accede al perfil para ver las publicaciones más recientes."; });
  }
})();