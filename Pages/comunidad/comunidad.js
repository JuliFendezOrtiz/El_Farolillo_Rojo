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

  /**
   * Los embeds de X e Instagram son servicios externos: su evento "load" no
   * garantiza que la publicación se haya renderizado (pueden cargar una página
   * de bloqueo o una respuesta vacía). Conservamos siempre un enlace directo y
   * mostramos un fallback temporizado, sin depender de JavaScript remoto.
   */
  function mountSocialEmbed({ selector, url, title, timeoutMessage, timeoutMs = 9000, height = 500 }) {
    const container = document.querySelector(selector);
    if (!container) return;

    const loading = container.querySelector("[data-feed-loading]");
    const fallback = container.querySelector(".feed-fallback");
    const frame = document.createElement("iframe");
    frame.title = title;
    frame.loading = "lazy";
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    frame.src = url;
    frame.setAttribute("allowtransparency", "true");
    frame.setAttribute("sandbox", "allow-scripts allow-same-origin allow-popups allow-forms");
    frame.style.display = "block";
    frame.style.width = "100%";
    frame.style.maxWidth = "100%";
    frame.style.height = `${height}px`;
    frame.style.border = "0";

    let settled = false;
    const showFallback = message => {
      if (settled) return;
      settled = true;
      if (loading) {
        loading.textContent = message;
        loading.classList.add("feed-error");
        loading.setAttribute("role", "status");
      }
      if (fallback) fallback.hidden = false;
      frame.classList.add("feed-embed-failed");
    };

    frame.addEventListener("load", () => {
      // Un iframe puede disparar load aunque el proveedor responda con error.
      // Solo retiramos el indicador tras dar tiempo al contenido a inicializar.
      window.setTimeout(() => {
        if (settled) return;
        settled = true;
        if (loading) loading.remove();
        if (fallback) fallback.hidden = false;
      }, 1200);
    }, { once: true });

    frame.addEventListener("error", () => showFallback(timeoutMessage), { once: true });
    container.insertBefore(frame, loading || fallback || null);
    window.setTimeout(() => showFallback(timeoutMessage), timeoutMs);
  }

  mountSocialEmbed({
    selector: ".x-feed",
    url: "https://syndication.twitter.com/srv/timeline-profile/screen-name/Farolillo_Rouge",
    title: "Publicaciones recientes de El Farolillo Rojo en X",
    timeoutMessage: "X no ha permitido cargar las publicaciones integradas. Puedes consultar los últimos posts directamente en nuestro perfil."
  });

  mountSocialEmbed({
    selector: ".instagram-feed",
    url: "https://www.instagram.com/farolillo_rouge/embed",
    title: "Perfil de Instagram de El Farolillo Rojo",
    timeoutMessage: "Instagram no ha permitido cargar la vista previa. Puedes consultar las publicaciones directamente en nuestro perfil.",
    height: 460
  });
})();
