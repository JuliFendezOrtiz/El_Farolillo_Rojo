(() => {
  "use strict";
  const $ = selector => document.querySelector(selector);
  const esc = value => String(value ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const months=["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];
  const monthNumber=Object.fromEntries(months.map((month,index)=>[month,index+1]));
  const clean=value=>String(value||"").replace(/\*\*/g,"").replace(/\s+/g," ").trim();
  const pending=value=>!value||/^pendiente$/i.test(clean(value));
  function getMonth(date,status){if(pending(date)||status==="Pendiente")return null;const match=clean(date).toLowerCase().match(/\b(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b/);return match?monthNumber[match[1]]:null;}
  function getRoutes(value){
    const raw=clean(value);if(pending(raw))return [{name:"Recorrido",distance:null,elevation:null}];
    const parts=raw.split(/\s*;\s*/);const result=[];
    parts.forEach(part=>{
      const metric=part.match(/([\d.,]+)\s*km\s*(?:[·,]\s*(?:aprox\.\s*)?([\d.,]+)\s*m\s*\+?)?/i);
      if(metric){result.push({name:parts.length>1?"Recorrido "+(result.length+1):"Recorrido",distance:metric[1].replace(",","."),elevation:metric[2]?metric[2].replace(",","."):null});return;}
      const nums=part.match(/[\d]+(?:[.,][\d]+)?/g)||[];
      if(nums.length>1 && /\b(etapas|sectores)\b/i.test(part)){nums.forEach((distance,i)=>result.push({name:"Etapa "+(i+1),distance:distance.replace(",","."),elevation:null}));}
      else if(nums.length){nums.forEach((distance,i)=>result.push({name:nums.length>1?"Recorrido "+(i+1):"Recorrido",distance:distance.replace(",","."),elevation:null}));}
      else result.push({name:"Recorrido",distance:null,elevation:null});
    });
    return result;
  }
  function parseMarkdown(markdown){
    const rows=markdown.split(/\r?\n/).filter(line=>line.startsWith("|"));
    if(rows.length<3)throw new Error("No se encontró la tabla de marchas en el Markdown.");
    return rows.slice(2).map(line=>{
      const c=line.split("|").slice(1,-1).map(clean);if(c.length<8)return null;
      const [date,name,locality,community,type,routes,state,web]=c;
      const dateStatus=/pendiente/i.test(state)?"Pendiente":"Confirmada";
      return {name,date,month:getMonth(date,dateStatus),locality,community,type,routes:getRoutes(routes),dateStatus,price:"Pendiente",registration:"",profile:"",web:pending(web)?"":web};
    }).filter(e=>e&&e.name&&!/^[-:]+$/.test(e.name));
  }
  function makeLink(url,label,extra=""){return url?'<a'+(extra?' class="'+extra+'"':'')+' href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+label+'</a>':"";}
  function card(e){
    const routes=e.routes.map(r=>'<div class="route-item"><span class="route-name">'+esc(r.name)+'</span><span class="route-values">'+(r.distance?esc(r.distance)+' km':'<span>Pendiente</span>')+' <span>·</span> '+(r.elevation?esc(r.elevation)+' m+':'<span>Pendiente</span>')+'</span></div>').join("");
    const pendingClass=e.dateStatus==="Pendiente"?"pending":"";
    const links=[makeLink(e.registration,"Inscripción","registration-link"),makeLink(e.profile,"Perfil oficial"),makeLink(e.web,"Web oficial")].filter(Boolean).join("");
    return '<article class="event-card"><div class="event-card-main"><div class="event-card-top"><span class="event-type">'+esc(e.type)+'</span><span class="date-status '+pendingClass+'">'+esc(e.dateStatus)+'</span></div><h3>'+esc(e.name)+'</h3><div class="event-location"><strong>'+esc(e.date)+'</strong><span>'+esc(e.locality)+'</span><span>'+esc(e.community)+'</span></div><div class="event-divider"></div><div class="route-title">Recorridos</div><div class="route-list">'+routes+'</div><div class="event-details"><div><span class="detail-label">Precio de inscripción</span><span class="detail-value pending-value">'+esc(e.price)+'</span></div><div><span class="detail-label">Fecha</span><span class="detail-value '+pendingClass+'">'+esc(e.date)+'</span></div></div></div><div class="event-links">'+(links||'<span class="pending-value" style="font-size:9px">Enlaces pendientes</span>')+'</div></article>';
  }
  let events=[];
  function render(){
    const community=$("#community-filter").value,month=$("#month-filter").value;
    const visible=events.filter(e=>(!community||e.community===community)&&(!month||e.month===Number(month)));
    $("#event-count").textContent=visible.length+" / "+events.length+" MARCHAS";
    $("#filter-summary").textContent=community||month?"Mostrando "+visible.length+" marchas"+(community?" · "+community:"")+(month?" · "+months[Number(month)-1]:"")+".":"Mostrando todas las marchas, incluidas las que tienen fecha pendiente.";
    $("#events-grid").innerHTML=visible.length?visible.map(card).join(""):'<div class="event-empty">No hay marchas para los filtros seleccionados. Prueba con otra comunidad o mes.</div>';
  }
  const toggle=$(".menu-toggle"),nav=$("#main-nav");
  if(toggle&&nav){toggle.addEventListener("click",()=>{const expanded=toggle.getAttribute("aria-expanded")==="true";toggle.setAttribute("aria-expanded",String(!expanded));toggle.setAttribute("aria-label",expanded?"Abrir menú":"Cerrar menú");nav.classList.toggle("open",!expanded);});nav.addEventListener("click",event=>{if(event.target.closest("a")){nav.classList.remove("open");toggle.setAttribute("aria-expanded","false");toggle.setAttribute("aria-label","Abrir menú");}});}
  $("#year").textContent=new Date().getFullYear();
  $("#community-filter").addEventListener("change",render);$("#month-filter").addEventListener("change",render);
  $("#reset-filters").addEventListener("click",()=>{$("#community-filter").value="";$("#month-filter").value="";render();});
  fetch("../data/cicloturismo-espana.json",{cache:"no-store"}).then(response=>{if(!response.ok)throw new Error("No se pudo cargar el calendario de marchas ("+response.status+").");return response.json();}).then(payload=>{
    if(!payload||typeof payload.markdown!=="string")throw new Error("El archivo de datos del calendario no tiene el formato esperado.");
    events=parseMarkdown(payload.markdown);
    if(!events.length)throw new Error("El calendario se ha descargado, pero no contiene marchas válidas.");
    const communities=[...new Set(events.map(e=>e.community))].sort((a,b)=>a.localeCompare(b,"es"));
    $("#community-filter").innerHTML='<option value="">Todas las comunidades</option>'+communities.map(v=>'<option value="'+esc(v)+'">'+esc(v)+'</option>').join("");
    render();
  }).catch(error=>{$("#event-count").textContent="No disponible";$("#events-grid").innerHTML='<div class="event-empty">No se ha podido cargar el mapa de marchas. Vuelve a intentarlo más tarde.</div>';$("#filter-summary").textContent=error.message;console.error(error);});
})();