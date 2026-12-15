/* Sito del Dott. Umberto Fama — JS vanilla, senza librerie.
   Tutto funziona anche senza script: qui solo menu, percorso guidato, mappa delle sedi, filtri del blog,
   video al clic, accordion e ingressi allo scorrimento. */
(function(){
  "use strict";
  var $=function(s,r){return (r||document).querySelector(s)};
  var $$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
  var reduced=!!(window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches);

  /* ---------- Testata: ombra allo scorrimento ---------- */
  var head=$("#head");
  function onScroll(){ if(head) head.classList.toggle("stuck",window.scrollY>10); }
  window.addEventListener("scroll",onScroll,{passive:true}); onScroll();

  /* ---------- Menu: pannello su telefono e sottomenu da tastiera ---------- */
  var burger=$("#burger"), menu=$("#menu");
  if(burger&&menu){
    burger.addEventListener("click",function(){
      var open=menu.classList.toggle("open");
      burger.setAttribute("aria-expanded",open?"true":"false");
      burger.setAttribute("aria-label",open?"Menu principale":"Menu principale");
      document.body.style.overflow=open&&window.innerWidth<=1200?"hidden":"";
    });
    document.addEventListener("keydown",function(e){ if(e.key==="Escape"&&menu.classList.contains("open")){ burger.click(); burger.focus(); } });
  }
  /* I sottomenu si aprono SOLO con il pulsante .sub-btn (non al passaggio del focus sul link padre),
     si chiudono con Esc, con un clic fuori e quando il focus esce dal <li>.
     Su desktop il CSS li mostra anche al passaggio del mouse: aria-expanded segue lo stato visibile. */
  var desk=window.matchMedia?window.matchMedia("(min-width:75.0625em)"):{matches:window.innerWidth>1200};
  $$(".has-sub").forEach(function(li){
    var btn=$(".sub-btn",li), sub=$(".sub",li);
    function sync(){ var vis=sub?getComputedStyle(sub).display!=="none":li.classList.contains("open"); btn.setAttribute("aria-expanded",vis?"true":"false"); }
    function set(open){ li.classList.toggle("open",open); sync(); }
    li._set=set;
    btn.addEventListener("click",function(){ var open=!li.classList.contains("open"); $$(".has-sub.open").forEach(function(x){ if(x!==li) x._set(false); }); set(open); });
    li.addEventListener("keydown",function(e){ if(e.key==="Escape"&&li.classList.contains("open")){ e.stopPropagation(); set(false); btn.focus(); } });
    li.addEventListener("focusout",function(){ setTimeout(function(){ if(!li.contains(document.activeElement)) set(false); },0); });
    function later(){ sync(); if(window.requestAnimationFrame) requestAnimationFrame(sync); }
    li.addEventListener("mouseenter",function(){ if(desk.matches) later(); });
    li.addEventListener("mouseleave",later);

  });
  document.addEventListener("click",function(e){ if(!e.target.closest(".has-sub")) $$(".has-sub.open").forEach(function(x){ x._set(false); }); });


  /* ---------- Percorso guidato (home): schede per area ---------- */
  var tabs=$$(".areas .area");
  if(tabs.length){
    function pick(i,anim){
      tabs.forEach(function(t,k){ var on=k===i; t.setAttribute("aria-selected",on?"true":"false"); t.tabIndex=on?0:-1; var p=document.getElementById(t.getAttribute("aria-controls")); if(p){ p.hidden=!on; p.classList.remove("sw"); if(on&&anim&&!reduced){ void p.offsetWidth; p.classList.add("sw"); } } });
    }
    tabs.forEach(function(t,i){
      t.addEventListener("click",function(){ pick(i,true) });
      t.addEventListener("keydown",function(e){ var k=i; if(e.key==="ArrowRight") k=(i+1)%tabs.length; else if(e.key==="ArrowLeft") k=(i-1+tabs.length)%tabs.length; else if(e.key==="Home") k=0; else if(e.key==="End") k=tabs.length-1; else return; e.preventDefault(); pick(k,true); tabs[k].focus(); });
    });
  }

  /* ---------- Sedi: mappa ed elenco si accendono insieme ---------- */
  var pts=$$(".map .m-pt"), sedi=$$(".sedi .sede");
  if(pts.length&&sedi.length){
    function sede(slug){ pts.forEach(function(p){ p.classList.toggle("on",p.getAttribute("data-s")===slug) }); sedi.forEach(function(r){ r.classList.toggle("on",r.id==="sede-"+slug) }); }
    sedi.forEach(function(r){ var slug=r.id.replace("sede-",""); r.addEventListener("mouseenter",function(){ sede(slug) }); r.addEventListener("focusin",function(){ sede(slug) }); });
    pts.forEach(function(p){ var slug=p.getAttribute("data-s"); p.addEventListener("mouseenter",function(){ sede(slug) }); p.addEventListener("focus",function(){ sede(slug) }); });
    sede(pts[0].getAttribute("data-s"));
  }

  /* ---------- Blog: filtro per argomento ---------- */
  var chips=$$("#filtri .chip"), elenco=$("#elenco"), esito=$("#filtri-esito");
  if(chips.length&&elenco){
    var NOMI={};
    chips.forEach(function(c){ NOMI[c.getAttribute("data-cat")]=c.firstChild.textContent.trim(); });
    function filtra(cat,push){
      chips.forEach(function(c){ c.setAttribute("aria-pressed",c.getAttribute("data-cat")===cat?"true":"false") });
      var n=0; $$(".art-w",elenco).forEach(function(w){ var on=!cat||w.getAttribute("data-cat")===cat; w.hidden=!on; if(on) n++; });
      if(esito) esito.textContent=cat?(n+" articol"+(n===1?"o":"i")+" su "+NOMI[cat].toLowerCase()):"";
      if(push){ try{ history.replaceState(null,"",cat?"#"+cat:location.pathname) }catch(e){} }
    }
    chips.forEach(function(c){ c.addEventListener("click",function(){ filtra(c.getAttribute("data-cat"),true) }) });
    var h=location.hash.slice(1); if(h&&NOMI[h]!==undefined) filtra(h,false);
    window.addEventListener("hashchange",function(){ var h=location.hash.slice(1); filtra(NOMI[h]!==undefined?h:"",false) });
  }

  /* ---------- Video: l'iframe di YouTube si carica solo al clic ---------- */
  var vids=$$(".video[data-yt]");
  /* più video nella stessa pagina: se le etichette coincidono, si numerano («video 2 di 3») per distinguerle */
  if(vids.length>1){
    var labs=vids.map(function(v){ var b=$(".video-play",v); return b?b.getAttribute("aria-label"):"" });
    var doppie=labs.some(function(l,i){ return labs.indexOf(l)!==i });
    if(doppie) vids.forEach(function(v,i){
      var b=$(".video-play",v), sr=$(".video-ext .sr-only",v), n=(i+1)+" di "+vids.length, t=v.getAttribute("data-titolo")||"";
      if(b) b.setAttribute("aria-label",b.getAttribute("aria-label").replace(/^Riproduc[ai] il video( \d+)?/,"Riproduca il video "+n));
      if(sr) sr.textContent=": "+t+" (video "+n+") (si apre in una nuova scheda)";
    });
  }
  vids.forEach(function(v){
    var b=$(".video-play",v); if(!b) return;

    b.addEventListener("click",function(){
      var f=document.createElement("iframe");
      f.src="https://www.youtube-nocookie.com/embed/"+v.getAttribute("data-yt")+"?autoplay=1&rel=0";
      f.title=b.getAttribute("aria-label")||"Video"; f.allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture"; f.allowFullscreen=true; f.setAttribute("loading","lazy");
      b.replaceWith(f); f.focus();
    });
  });

  /* ---------- Accordion (curriculum): apri / chiudi tutto ---------- */
  $$("[data-acc]").forEach(function(b){ b.addEventListener("click",function(){ var open=b.getAttribute("data-acc")==="open"; $$("details.acc").forEach(function(d){ d.open=open }); }); });
  /* apertura della sezione indicata nell'URL (#cv-3) */
  if(location.hash){ var d=document.getElementById(location.hash.slice(1)); if(d&&d.tagName==="DETAILS") d.open=true; }

  /* ---------- Ingressi allo scorrimento e numeri che contano ---------- */
  function count(el,dur){
    if(reduced||!window.requestAnimationFrame) return;
    var els=$$("[data-count]",el); if(el.matches&&el.matches("[data-count]")) els.push(el);
    els.forEach(function(n){
      var end=+n.getAttribute("data-count"), fin=String(end), t0=0, d=dur||1100;
      function step(t){ if(!t0) t0=t; var p=Math.min(1,(t-t0)/d), e=1-Math.pow(1-p,3); n.textContent=String(Math.round(end*e)); if(p<1) requestAnimationFrame(step); else n.textContent=fin; }
      n.textContent="0"; requestAnimationFrame(step);
    });
  }
  var rv=$$(".rv");
  if(rv.length&&!reduced&&"IntersectionObserver" in window){
    var scrolled=false;
    function show(el){ if(!el.classList.contains("arm")) return; clearTimeout(el._t); el.classList.remove("arm"); el.classList.add("in"); count(el); }
    window.addEventListener("scroll",function(){ if(window.scrollY>4) scrolled=true },{passive:true});
    var ioIn=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting) show(e.target) }) },{rootMargin:"0px 0px -7% 0px"});
    var ioArm=new IntersectionObserver(function(es){ es.forEach(function(e){
      var el=e.target; if(!e.isIntersecting||!scrolled||el._done) return;
      if(e.boundingClientRect.top<window.innerHeight) return;
      el._done=true; el.classList.add("arm"); el._t=setTimeout(function(){ show(el) },2600);
    }) },{rootMargin:"0px 0px 180px 0px"});
    rv.forEach(function(el){ ioArm.observe(el); ioIn.observe(el) });
  }
  var facts=$(".facts"); if(facts) count(facts,650);
})();

/* ---------- Recensioni MioDottore: numeri aggiornati da /data/miodottore.json ----------
   Il file lo scrive ogni giorno tools/aggiorna-miodottore.php (workflow aggiorna-recensioni.yml), che
   aggiorna anche i valori scritti nell'HTML: lo script copre solo le pagine rimaste in cache. */
(function(){
  var els=document.querySelectorAll("[data-md]");
  if(!els.length||!window.fetch) return;
  fetch("/data/miodottore.json",{cache:"no-cache",credentials:"omit"}).then(function(r){return r.ok?r.json():null}).then(function(d){
    if(!d) return;
    var n=parseInt(d.reviewCount,10), v=parseFloat(d.ratingValue), t=d.updatedAt?new Date(d.updatedAt):null;
    if(!(n>=1)) return;
    var val={
      recensioni:String(n),
      voto:(v>0&&v<=5)?v.toFixed(1).replace(".",","):null,
      data:(t&&!isNaN(t))?t.toLocaleDateString("it-IT",{day:"numeric",month:"long",year:"numeric",timeZone:"Europe/Rome"}):null
    };
    function metti(){
      for(var i=0;i<els.length;i++){
        var k=els[i].getAttribute("data-md");
        if(k==="stelle"){ if(val.voto){ els[i].style.setProperty("--v",String(v)); els[i].setAttribute("aria-label","Voto "+val.voto+" su 5"); } continue; }
        if(val[k]==null) continue;
        if(els[i].hasAttribute("data-count")) els[i].setAttribute("data-count",val[k]);
        els[i].textContent=val[k];
      }
    }
    metti(); setTimeout(metti,1400); /* dopo un eventuale conteggio animato già partito */
  }).catch(function(){});
})();

/* ---------- Riquadri MioDottore (agenda e recensioni) ----------
   Lo script ufficiale di MioDottore si carica con il consenso ai «Contenuti esterni» (script data-cc nel riquadro)
   oppure quando il visitatore preme il pulsante del segnaposto. Un solo script disegna tutti i widget della pagina,
   quindi i segnaposto spariscono tutti insieme. */
(function(){
  if(!document.querySelector(".zl-ph")) return;
  function via(){ [].forEach.call(document.querySelectorAll(".zl-ph"),function(p){ p.parentNode.removeChild(p); }); }
  function carica(){
    via();
    if(document.getElementById("zl-widget-s")) return;
    var js=document.createElement("script"),f=document.getElementsByTagName("script")[0];
    js.id="zl-widget-s"; js.src="//platform.docplanner.com/js/widget.js"; f.parentNode.insertBefore(js,f);
  }
  [].forEach.call(document.querySelectorAll(".zl-ph button"),function(b){ b.addEventListener("click",carica); });
  document.addEventListener("fama:consenso",function(e){ if(e.detail&&e.detail.esterni) via(); });
  if(/(?:^|; )fama_consenso=v2\.1\./.test(document.cookie)) via();
})();

/* ---------- Misurazione GA4: agenda MioDottore e contatti ----------
   Eventi inviati con gtag() al tag GA4 caricato dal contenitore GTM-NCCVDKGP (nessuna configurazione in GTM).
   Partono solo se il visitatore ha accettato le «Statistiche».
   - agenda_vista        l'agenda MioDottore (#prenota) è visibile sullo schermo (una volta per pagina)
   - agenda_interazione  clic dentro l'agenda: sede, giorno, orario (una volta per pagina) → evento chiave
   - miodottore_click    clic su un link che apre MioDottore
   - whatsapp_click / telefono_click
   - agenda_messaggio    messaggi che l'agenda invia alla pagina (un evento per tipo e per pagina): serve a
                         scoprire se MioDottore segnala la prenotazione confermata; si può togliere dopo la verifica. */
(function(){
  function ok(){ return !!(window.famaConsenso&&window.famaConsenso.ha("statistiche")); }
  function invia(nome,p){
    if(!ok()) return;
    window.dataLayer=window.dataLayer||[];
    (window.gtag||function(){window.dataLayer.push(arguments)})("event",nome,p||{});
  }
  var box=document.getElementById("prenota"), posto=location.pathname==="/"?"home":location.pathname.replace(/^\/|\/$/g,"");
  var fatto={};
  function una(nome,p){ if(fatto[nome]) return; if(!ok()) return; fatto[nome]=1; invia(nome,p); }

  if(box&&"IntersectionObserver" in window){
    var io=new IntersectionObserver(function(v){
      for(var i=0;i<v.length;i++) if(v[i].isIntersecting){
        una("agenda_vista",{posizione:posto,agenda_caricata:box.querySelector("iframe")?"si":"no"});
        if(fatto.agenda_vista) io.disconnect();
      }
    },{threshold:0.4});
    io.observe(box);
  }

  /* Un clic dentro un iframe non arriva alla pagina: la finestra perde il focus e l'elemento attivo diventa l'iframe. */
  window.addEventListener("blur",function(){
    setTimeout(function(){
      var a=document.activeElement;
      if(a&&a.tagName==="IFRAME"&&box&&box.contains(a)) una("agenda_interazione",{posizione:posto});
    },0);
  });

  document.addEventListener("click",function(e){
    var a=e.target.closest&&e.target.closest("a[href]"); if(!a) return;
    var h=a.getAttribute("href")||"", t=(a.textContent||"").replace(/\s+/g," ").trim().slice(0,80);
    if(/^https?:\/\/(www\.)?miodottore\.it\//i.test(h)) invia("miodottore_click",{posizione:posto,link_url:h,link_text:t});
    else if(/^https?:\/\/(wa\.me|api\.whatsapp\.com)\//i.test(h)) invia("whatsapp_click",{posizione:posto});
    else if(/^tel:/i.test(h)) invia("telefono_click",{posizione:posto,numero:h.slice(4)});
  },true);

  window.addEventListener("message",function(e){
    if(!/(^|\.)(docplanner\.com|miodottore\.it)$/i.test((e.origin||"").replace(/^https?:\/\//,""))) return;
    var d=e.data, tipo;
    try{ if(typeof d==="string"&&/^[\[{]/.test(d)) d=JSON.parse(d); }catch(x){}
    if(d&&typeof d==="object") tipo=d.event||d.type||d.action||d.name||Object.keys(d).slice(0,3).join(",");
    else tipo=String(d);
    tipo=String(tipo).replace(/[0-9]+/g,"#").slice(0,60);   /* niente numeri: altezze e id diventano un solo tipo */
    if(fatto["msg:"+tipo]||(fatto.nmsg||0)>=8||!ok()) return; fatto["msg:"+tipo]=1; fatto.nmsg=(fatto.nmsg||0)+1;
    invia("agenda_messaggio",{posizione:posto,tipo:tipo});
  });
})();
