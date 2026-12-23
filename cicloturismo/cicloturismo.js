(() => {
  "use strict";
  const $ = selector => document.querySelector(selector);
  const esc = value => String(value ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const months=["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];
  const clean=value=>String(value ?? "").trim();
  const isPending=value=>value===null||value===undefined||value===""||/^pendiente$/i.test(clean(value));
  const display=value=>isPending(value)?"Pendiente":String(value);
  const validUrl=value=>{try{const u=new URL(value);return u.protocol==="https:"||u.protocol==="http:"?u.href:"";}catch{return "";}};

  function normalizeEvent(raw,index){
    const routes=Array.isArray(raw.routes)?raw.routes:[];
    const event={
      id:clean(raw.id)||"event-"+index,
      name:clean(raw.name),
      date:display(raw.date),
      month:Number.isInteger(raw.month)&&raw.month>=1&&raw.month<=12?raw.month:null,
      locality:display(raw.locality),
      community:display(raw.community),
      type:display(raw.type),
      routes:routes.length?routes.map((r,i)=>({
        name:clean(r.name)||"Recorrido "+(i+1),
        distance:!isPending(r.distance_km)?String(r.distance_km):null,
        elevation:!isPending(r.elevation_m)?String(r.elevation_m):null
      })):[{name:"Recorrido",distance:null,elevation:null}],
      price:display(raw.price),
      registration:validUrl(raw.registration),
      profile:validUrl(raw.profile),
      web:validUrl(raw.web),
      dateStatus:raw.dateStatus==="Confirmada"?"Confirmada":"Pendiente"
    };
    if(!event.name||!event.locality||!event.community||!event.type)return null;
    return event;
  }

  function validatePayload(payload){
    if(!payload||!Array.isArray(payload.events))throw new Error("El catálogo no contiene una colección de marchas válida.");
    const seen=new Set();
    const events=[];
    payload.events.forEach((raw,index)=>{
      const event=normalizeEvent(raw,index);
      if(!event)return;
      const key=event.name.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]/g,"");
      if(seen.has(key))throw new Error("El catálogo contiene una marcha duplicada: "+event.name);
      seen.add(key);
      events.push(event);
    });
    if(!events.length)throw new Error("El catálogo se ha descargado, pero no contiene marchas válidas.");
    return events;
  }

  function makeLink(url,label,extra=""){
    return url?'<a'+(extra?' class="'+extra+'"':'')+' href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+label+'</a>':"";
  }

  function card(e){
    const routes=e.routes.map(r=>'<div class="route-item"><span class="route-name">'+esc(r.name)+'</span><span class="route-values">'+(r.distance?esc(r.distance)+' km':'<span>Pendiente</span>')+' <span>·</span> '+(r.elevation?esc(r.elevation)+' m+':'<span>Pendiente</span>')+'</span></div>').join("");
    const pendingClass=e.dateStatus==="Pendiente"?"pending":"";
    const links=[makeLink(e.registration,"Inscripción","registration-link"),makeLink(e.profile,"Perfil oficial"),makeLink(e.web,"Web oficial")].filter(Boolean).join("");
    return '<article class="event-card" data-event-id="'+esc(e.id)+'"><div class="event-card-main"><div class="event-card-top"><span class="event-type">'+esc(e.type)+'</span><span class="date-status '+pendingClass+'">'+esc(e.dateStatus)+'</span></div><h3>'+esc(e.name)+'</h3><div class="event-location"><strong>'+esc(e.date)+'</strong><span>'+esc(e.locality)+'</span><span>'+esc(e.community)+'</span></div><div class="event-divider"></div><div class="route-title">Recorridos</div><div class="route-list">'+routes+'</div><div class="event-details"><div><span class="detail-label">Precio de inscripción</span><span class="detail-value pending-value">'+esc(e.price)+'</span></div><div><span class="detail-label">Fecha</span><span class="detail-value '+pendingClass+'">'+esc(e.date)+'</span></div></div></div><div class="event-links">'+(links||'<span class="pending-value" style="font-size:9px">Enlaces pendientes</span>')+'</div></article>';
  }

  let events=[];
  function render(){
    const community=$("#community-filter").value;
    const month=$("#month-filter").value;
    const visible=events.filter(e=>(!community||e.community===community)&&(!month||e.month===Number(month)));
    $("#event-count").textContent=visible.length+" / "+events.length+" MARCHAS";
    $("#filter-summary").textContent=community||month
      ?"Mostrando "+visible.length+" marchas"+(community?" · "+community:"")+(month?" · "+months[Number(month)-1]:"")+"."
      :"Mostrando todas las marchas, incluidas las que tienen fecha pendiente.";
    $("#events-grid").innerHTML=visible.length?visible.map(card).join(""):'<div class="event-empty">No hay marchas para los filtros seleccionados. Prueba con otra comunidad o mes.</div>';
  }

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

  $("#year").textContent=new Date().getFullYear();
  $("#community-filter").addEventListener("change",render);
  $("#month-filter").addEventListener("change",render);
  $("#reset-filters").addEventListener("click",()=>{
    $("#community-filter").value="";
    $("#month-filter").value="";
    render();
  });

  // Resolve the catalogue relative to this script, not to the current page URL.
  // This works both on a project Pages URL (/El_Farolillo_Rojo/cicloturismo/)
  // and when the site is served from the domain root (/cicloturismo/).
  const scriptUrl=document.currentScript&&document.currentScript.src
    ?document.currentScript.src
    :new URL("cicloturismo.js",window.location.href).href;
  const catalogueUrl=new URL("../data/cicloturismo-espana.json",scriptUrl);

  async function loadCatalogue(){
    const response=await fetch(catalogueUrl.href,{cache:"no-store"});
    if(!response.ok)throw new Error("No se pudo cargar el catálogo ("+response.status+"): "+catalogueUrl.pathname);
    const payload=await response.json();
    events=validatePayload(payload);
    const communities=[...new Set(events.map(e=>e.community))].sort((a,b)=>a.localeCompare(b,"es"));
    $("#community-filter").innerHTML='<option value="">Todas las comunidades</option>'+communities.map(v=>'<option value="'+esc(v)+'">'+esc(v)+'</option>').join("");
    render();
  }

  loadCatalogue().catch(error=>{
    $("#event-count").textContent="No disponible";
    $("#events-grid").innerHTML='<div class="event-empty">No se ha podido cargar el mapa de marchas. Vuelve a intentarlo más tarde.</div>';
    $("#filter-summary").textContent=error.message;
    console.error("Error cargando el catálogo de cicloturismo:",error);
  });
})();