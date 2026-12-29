(() => {
  "use strict";
  const $ = selector => document.querySelector(selector);
  const esc = value => String(value ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const money = value => new Intl.NumberFormat("es-ES",{style:"currency",currency:"EUR"}).format(value);
  const code = "ELFAROLILLOROJO";
  // Ribete de actualidad compartido con la portada, también visible en la tienda.
  const tickerTrack = document.querySelector("#ticker-track");
  if (tickerTrack) {
    fetch(new URL("../content/posts.json", document.currentScript.src), { cache: "no-store" })
      .then(response => {
        if (!response.ok) throw new Error("No se pudo cargar la actualidad.");
        return response.json();
      })
      .then(posts => {
        const links = Array.isArray(posts) ? posts.slice(0, 5).map(post => {
          const title = esc(post.title || "Noticia");
          const slug = encodeURIComponent(post.slug || "");
          return '<a class="ticker-item" href="../noticias/' + slug + '/">' + title + '</a>';
        }).join("") : "";
        tickerTrack.innerHTML = links ? links + links : '<span class="ticker-placeholder">No hay noticias recientes disponibles.</span>';
      })
      .catch(error => {
        console.error("Ribete de actualidad:", error);
        tickerTrack.innerHTML = '<span class="ticker-placeholder">No hay noticias recientes disponibles.</span>';
      });
  }

  let products = [];

  function validProduct(p){
    return p && typeof p.id==="string" && typeof p.name==="string" &&
      typeof p.category==="string" && Number.isFinite(p.original_price) &&
      Number.isFinite(p.discounted_price) && Number.isFinite(p.discount_percent) &&
      Number.isFinite(p.price_with_code) && typeof p.url==="string" &&
      /^https?:\/\//i.test(p.url);
  }

  function productCard(p){
    const image=p.image
      ? '<img class="product-image" src="'+esc(p.image)+'" alt="'+esc(p.image_alt||p.name)+'" loading="lazy">'
      : '<div class="product-image-placeholder" role="img" aria-label="'+esc(p.image_alt||("Imagen pendiente para "+p.name))+'"><span>EFR</span><small>Imagen pendiente</small></div>';
    const saving=p.original_price-p.price_with_code;
    return '<article class="product-card" data-product-id="'+esc(p.id)+'">'+
      '<div class="product-image-wrap">'+image+
        '<span class="product-discount">-'+esc(p.discount_percent)+'%</span>'+
        '<span class="product-brand">'+esc(p.brand||p.program||"")+'</span>'+
      '</div>'+
      '<div class="product-copy">'+
        '<span class="product-category">'+esc(p.category)+'</span>'+
        '<h3>'+esc(p.name)+'</h3>'+
        '<p class="product-description">'+esc(p.description||"")+'</p>'+
        '<div class="product-prices"><span class="product-original">'+money(p.original_price)+'</span><strong class="product-final">'+money(p.price_with_code)+'</strong></div>'+
        '<span class="product-saving">Ahorras '+money(saving)+' · Descuento '+esc(p.discount_percent)+'%</span>'+
        '<p class="product-code-note">Precio indicado con el código <strong>'+code+'</strong>. Añádelo en el carrito para aplicar la oferta.</p>'+
        '<div class="product-actions"><a class="product-buy" href="'+esc(p.url)+'" target="_blank" rel="noopener noreferrer sponsored">'+
          '<span>Ver oferta en '+esc(p.program||p.brand||"colaborador")+'</span><span aria-hidden="true">↗</span></a>'+
          '<div class="product-program">Enlace de colaborador · '+esc(p.program||p.brand||"")+'</div>'+
        '</div>'+
      '</div>'+
    '</article>';
  }

  function ranges(){
    const nums=products.map(p=>p.price_with_code);
    const max=Math.max(100,Math.ceil(Math.max(...nums,0)/10)*10);
    return {min:0,max};
  }

  const minRange=$("#price-min"), maxRange=$("#price-max");
  const minNumber=$("#price-min-number"), maxNumber=$("#price-max-number");
  const category=$("#category-filter"), discount=$("#discount-filter");
  const rangeLabel=$("#price-range-label");
  let limit=ranges();
  [minRange,maxRange].forEach(el=>el.max=String(limit.max));
  [minNumber,maxNumber].forEach(el=>el.max=String(limit.max));
  maxRange.value=String(limit.max);maxNumber.value=String(limit.max);

  function normalizeRange(changed){
    let min=Math.max(0,Math.min(limit.max,Number(minNumber.value)));
    let max=Math.max(0,Math.min(limit.max,Number(maxNumber.value)));
    if(min>max){
      if(changed==="min")max=min;
      else min=max;
    }
    minNumber.value=String(min);maxNumber.value=String(max);
    minRange.value=String(min);maxRange.value=String(max);
    rangeLabel.textContent=money(min)+" – "+money(max);
  }

  function activeFilters(){
    const min=Number(minNumber.value),max=Number(maxNumber.value);
    return products.filter(p=>{
      if(category.value&&p.category!==category.value)return false;
      if(discount.value){
        const [low,high]=discount.value.split("-").map(Number);
        if(p.discount_percent<low || p.discount_percent>high || (low===0&&p.discount_percent===25))return false;
      }
      return p.price_with_code>=min && p.price_with_code<=max;
    });
  }

  function render(){
    const visible=activeFilters();
    $("#product-count").textContent=visible.length+" / "+products.length+" PRODUCTOS";
    $("#filter-summary").textContent=(category.value||discount.value||Number(minNumber.value)>0||Number(maxNumber.value)<limit.max)
      ?"Mostrando "+visible.length+" productos con los filtros seleccionados."
      :"Mostrando todo el catálogo.";
    $("#products-grid").innerHTML=visible.length
      ?visible.map(productCard).join("")
      :'<div class="store-empty"><h3>No hay productos con estos filtros</h3><p>Prueba a ampliar el rango de precio o cambiar los filtros.</p><button type="button" id="empty-clear">Limpiar filtros</button></div>';
    const emptyClear=$("#empty-clear");
    if(emptyClear)emptyClear.addEventListener("click",clearFilters);
  }

  function clearFilters(){
    category.value="";discount.value="";
    minNumber.value="0";maxNumber.value=String(limit.max);
    normalizeRange();render();
  }

  function updateFromSlider(which){
    if(which==="min")minNumber.value=minRange.value;
    else maxNumber.value=maxRange.value;
    normalizeRange(which);render();
  }
  minRange.addEventListener("input",()=>updateFromSlider("min"));
  maxRange.addEventListener("input",()=>updateFromSlider("max"));
  minNumber.addEventListener("change",()=>{normalizeRange("min");render();});
  maxNumber.addEventListener("change",()=>{normalizeRange("max");render();});
  category.addEventListener("change",render);
  discount.addEventListener("change",render);
  $("#clear-filters").addEventListener("click",clearFilters);
  $("#copy-code").addEventListener("click",async()=>{
    const button=$("#copy-code");
    try{
      await navigator.clipboard.writeText(code);
      button.textContent="Código copiado ✓";
    }catch{
      button.textContent="Código: "+code;
    }
  });

  const toggle=$(".menu-toggle"),nav=$("#main-nav");
  if(toggle&&nav){
    toggle.addEventListener("click",()=>{
      const expanded=toggle.getAttribute("aria-expanded")==="true";
      toggle.setAttribute("aria-expanded",String(!expanded));
      toggle.setAttribute("aria-label",expanded?"Abrir menú":"Cerrar menú");
      nav.classList.toggle("open",!expanded);
    });
    nav.addEventListener("click",event=>{
      if(event.target.closest("a")){
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded","false");
        toggle.setAttribute("aria-label","Abrir menú");
      }
    });
  }

  fetch(new URL("productos.json",document.currentScript.src),{cache:"no-store"})
    .then(response=>{
      if(!response.ok)throw new Error("No se pudo cargar el catálogo de productos ("+response.status+").");
      return response.json();
    })
    .then(payload=>{
      if(!payload||!Array.isArray(payload.products))throw new Error("El catálogo no tiene el formato esperado.");
      products=payload.products.filter(validProduct);
      if(!products.length)throw new Error("El catálogo no contiene productos válidos.");
      limit=ranges();
      minRange.max=String(limit.max);maxRange.max=String(limit.max);
      minNumber.max=String(limit.max);maxNumber.max=String(limit.max);
      maxRange.value=String(limit.max);maxNumber.value=String(limit.max);
      normalizeRange();render();
    })
    .catch(error=>{
      $("#product-count").textContent="No disponible";
      $("#products-grid").innerHTML='<div class="store-empty"><h3>No se ha podido cargar el catálogo</h3><p>'+esc(error.message)+'</p></div>';
      console.error("Error cargando la tienda:",error);
    });
})();