/* Halló, Budapest! – Fortepan-réteg az Éjszakai város nézetben.
   Fortepan-fotók azokról a házakról, amelyekben telefon-előfizető volt (cím szerinti kapcsolás).
   Adat: data/fortepan.json · Fotók: Fortepan (fortepan.hu), CC BY-SA 3.0, a fotókat a Fortepan szerveréről tölti be. */
(function(){
  const L=(document.documentElement.lang||'hu').slice(0,2);
  const T={
    hu:{kat:['épület, utca, homlokzat, portál','belső terek, udvarok','műtermi felvételek és hátlapok','egyéb (emberek, események a címen)'],nagy:'kattintásra nagy méretben, új lapon',cim:'Fortepan-fotók',be:'házak, amelyekről fotó van a Fortepanon',elott:'csak 1950 előtti felvételek',
        info:'A Fortepan fotóinak feliratában szereplő címet vetettük össze a telefonkönyvek címeivel: a jelölt házakról legalább egy fotó készült, és a házban volt telefon-előfizető. A kapcsolás gépi; a képen a ház néha csak a háttérben látszik.',
        fotok:n=>`${n} fotó a Fortepanon`,tobb:n=>`+ ${n} további fotó`,elof:'Telefon-előfizetők ebben a házban',
        ev:'kötet',fo:'előfizető',betolt:'Betöltés…',jog:'Fotók: FORTEPAN / adományozó, CC BY-SA 3.0. A képeket a Fortepan szervere szolgáltatja.',
        forr:'<b>Fortepan.</b> Nyilvános, közösségi fotóarchívum (fortepan.hu), több mint 220 ezer felvétel, CC BY-SA 3.0 licenccel. Az Éjszakai város nézet Fortepan-rétege azokat a házakat jelöli, amelyekről a Fortepanon fotó van, és amelyekben a telefonkönyvek szerint előfizető volt. A kapcsolat a fotófelirat címe (mai utcanév, zárójelben a korabeli) és a telefonkönyvi cím egyezésén alapul, térbeli ellenőrzéssel. A fotók a Fortepan szerveréről töltődnek be; a forrásmegjelölés: FORTEPAN / az adományozó neve.',
        url:'hu',nincs:'(az adatfájl nem érhető el)'},
    en:{kat:['buildings, streets, façades, shopfronts','interiors, courtyards','studio photos and card backs','other (people, events at the address)'],nagy:'click for a large view in a new tab',cim:'Fortepan photos',be:'buildings with a photo on Fortepan',elott:'only photos taken before 1950',
        info:'Addresses in Fortepan photo captions were matched with phonebook addresses: each marked building has at least one photo and had at least one telephone subscriber. The linking is automatic; sometimes the building is only in the background.',
        fotok:n=>`${n} photo${n>1?'s':''} on Fortepan`,tobb:n=>`+ ${n} more`,elof:'Telephone subscribers in this building',
        ev:'volume',fo:'subscribers',betolt:'Loading…',jog:'Photos: FORTEPAN / donor, CC BY-SA 3.0, served by Fortepan.',
        forr:'<b>Fortepan.</b> Public community photo archive (fortepan.hu), over 220,000 images under CC BY-SA 3.0. The Fortepan layer of the Night city view marks buildings that have a photo on Fortepan and had a subscriber in the phonebooks. Links rest on matching the caption address (modern street name, period name in brackets) with the phonebook address, checked spatially. Photos load from Fortepan’s server; credit: FORTEPAN / name of donor.',
        url:'en',nincs:'(data file not available)'},
    fr:{kat:['immeubles, rues, façades, devantures','intérieurs, cours','photos d’atelier et dos de cartes','autres (personnes, événements à l’adresse)'],nagy:'cliquer pour agrandir dans un nouvel onglet',cim:'Photos Fortepan',be:'immeubles photographiés sur Fortepan',elott:'seulement les photos d’avant 1950',
        info:'Les adresses des légendes de Fortepan ont été rapprochées de celles des annuaires : chaque immeuble marqué a au moins une photo et au moins un abonné au téléphone. Le rapprochement est automatique ; l’immeuble n’apparaît parfois qu’à l’arrière-plan.',
        fotok:n=>`${n} photo${n>1?'s':''} sur Fortepan`,tobb:n=>`+ ${n} autres`,elof:'Abonnés au téléphone dans cet immeuble',
        ev:'volume',fo:'abonnés',betolt:'Chargement…',jog:'Photos : FORTEPAN / donateur, CC BY-SA 3.0, servies par Fortepan.',
        forr:'<b>Fortepan.</b> Archive photographique collaborative et publique (fortepan.hu), plus de 220 000 images sous licence CC BY-SA 3.0. La couche Fortepan de la vue Ville la nuit signale les immeubles photographiés sur Fortepan où l’annuaire recense un abonné. Le lien repose sur la concordance entre l’adresse de la légende (nom actuel de la rue, nom d’époque entre parenthèses) et l’adresse de l’annuaire, avec contrôle spatial. Les photos sont chargées depuis le serveur de Fortepan ; crédit : FORTEPAN / nom du donateur.',
        url:'en',nincs:'(fichier de données indisponible)'},
    de:{kat:['Gebäude, Straßen, Fassaden, Ladenfronten','Innenräume, Höfe','Atelieraufnahmen und Kartonrückseiten','Sonstiges (Menschen, Ereignisse an der Adresse)'],nagy:'Klick: große Ansicht in neuem Tab',cim:'Fortepan-Fotos',be:'Häuser mit Foto auf Fortepan',elott:'nur Aufnahmen vor 1950',
        info:'Die Adressen in den Bildunterschriften von Fortepan wurden mit den Adressen der Telefonbücher abgeglichen: Jedes markierte Haus hat mindestens ein Foto und mindestens einen Fernsprechteilnehmer. Die Verknüpfung ist maschinell; manchmal ist das Haus nur im Hintergrund zu sehen.',
        fotok:n=>`${n} Foto${n>1?'s':''} auf Fortepan`,tobb:n=>`+ ${n} weitere`,elof:'Fernsprechteilnehmer in diesem Haus',
        ev:'Band',fo:'Teilnehmer',betolt:'Wird geladen…',jog:'Fotos: FORTEPAN / Spender, CC BY-SA 3.0, geladen vom Fortepan-Server.',
        forr:'<b>Fortepan.</b> Öffentliches, gemeinschaftliches Fotoarchiv (fortepan.hu), über 220 000 Aufnahmen unter CC BY-SA 3.0. Die Fortepan-Ebene der Ansicht Nächtliche Stadt markiert Häuser, von denen es auf Fortepan ein Foto gibt und in denen laut Telefonbuch ein Teilnehmer wohnte oder arbeitete. Die Verknüpfung beruht auf dem Abgleich der Adresse in der Bildunterschrift (heutiger Straßenname, historischer in Klammern) mit der Telefonbuchadresse, räumlich geprüft. Die Fotos werden vom Fortepan-Server geladen; Nachweis: FORTEPAN / Name des Spenders.',
        url:'en',nincs:'(Datendatei nicht verfügbar)'}
  }[L]||null;
  if(!T||typeof viewVaros!=='function'||typeof base!=='function') return;
  const ROOT=/\/(en|fr|de)\/[^\/]*$/.test(location.pathname)?'../':'';
  const e=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  let FP=null, SPX=new Map(), ON=false, ELOTT=false, BETOLT=null;
  ON=true; let KSEL=[1,1,1,1], KAT={};
  try{ ON=localStorage.getItem('hb-fortepan')!=='0'; ELOTT=localStorage.getItem('hb-fortepan-elott')==='1'; const ks=localStorage.getItem('hb-fortepan-kat'); if(ks&&/^[01]{4}$/.test(ks)) KSEL=[...ks].map(Number); }catch(_){}
  const kat=f=>{ const k=KAT[f[0]]; return k===undefined?3:k; };
  const jo=f=>KSEL[kat(f)]&&(!ELOTT||(f[1]&&f[1]<1950));
  async function load(){
    if(FP) return FP; if(BETOLT) return BETOLT;
    BETOLT=Promise.all([fetch(ROOT+'data/fortepan.json').then(r=>r.json()),fetch(ROOT+'data/fortepan_sprite.json').then(r=>r.json()).catch(()=>[]),fetch(ROOT+'data/fortepan_kat.json').then(r=>r.json()).catch(()=>({}))]).then(([d,sp,kt])=>{FP=d; KAT=kt; SPX=new Map(sp.map((id,k)=>[id,k])); return d;}); return BETOLT;
  }
  function fc(){ return {type:'FeatureCollection',features:FP.hazak.map((h,i)=>{ const p={i,n:h.f.length}; for(let k=0;k<4;k++){ p['k'+k]=h.f.some(f=>kat(f)===k)?1:0; p['e'+k]=h.f.some(f=>kat(f)===k&&f[1]&&f[1]<1950)?1:0; } return {type:'Feature',id:i,properties:p,geometry:{type:'Point',coordinates:h.c}}; })}; }
  function layer(){
    if(map.getSource('fp')) return;
    map.addSource('fp',{type:'geojson',data:fc()});
    map.addLayer({id:'fp',type:'circle',source:'fp',layout:{visibility:'none'},paint:{
      'circle-radius':['interpolate',['linear'],['zoom'],11,['interpolate',['linear'],['get','n'],1,1.2,20,2.5],14,['interpolate',['linear'],['get','n'],1,3,20,6],17,['interpolate',['linear'],['get','n'],1,7,20,13]],
      'circle-color':'rgba(255,255,255,0.22)','circle-stroke-color':'#ffffff','circle-stroke-width':['interpolate',['linear'],['zoom'],11,.6,14,1.2,17,2]}});
    map.on('mouseenter','fp',()=>{ if(VIEW==='varos') map.getCanvas().style.cursor='pointer'; });
    map.on('mouseleave','fp',()=>map.getCanvas().style.cursor='');
    map.on('preclick',ev=>{ if(VIEW!=='varos'||!ON||!map.getLayer('fp')) return; if(map.queryRenderedFeatures(ev.point,{layers:['fp']}).length) ev.originalEvent._done=1; });
    map.on('click','fp',ev=>{ if(VIEW!=='varos') return; ev.originalEvent._done=1; info(ev.features[0].properties.i); });
  }
  function filt(){ if(!map.getLayer('fp')) return; const v=[0,1,2,3].filter(k=>KSEL[k]).map(k=>['==',['get',(ELOTT?'e':'k')+k],1]); map.setFilter('fp',v.length?['any',...v]:['==',['get','i'],-1]); }
  let PO=null;
  function dim(v){ if(!map.getLayer('pts')) return; if(!PO) PO={p:map.getPaintProperty('pts','circle-opacity'),g:map.getPaintProperty('pts-glow','circle-opacity')};
    map.setPaintProperty('pts','circle-opacity',v?0.28:PO.p); map.setPaintProperty('pts-glow','circle-opacity',v?0.04:PO.g); }
  function show(v){ if(map.getLayer('fp')) map.setLayoutProperty('fp','visibility',v?'visible':'none'); dim(v); }
  function kep(id){ const k=SPX.get(id), st='width:100%;aspect-ratio:4/3;display:block;border-radius:3px';
    if(k===undefined) return `<span style="${st};display:flex;align-items:center;justify-content:center;border:1px solid #ffd68c;color:#ffd68c;font-size:11px">Fortepan ${id}</span>`;
    const t=k%100, x=(t%10)*100/9, y=Math.floor(t/10)*100/9;
    return `<span role="img" aria-label="Fortepan ${id}" style="${st};background:#22324f url(${ROOT}img/fortepan/fp${Math.floor(k/100)}.jpg) ${x}% ${y}%/1000% 1000% no-repeat"></span>`; }
  function info(i){
    const h=FP.hazak[i], ph=h.f.filter(jo), MAX=12;
    const don=[...new Set(ph.slice(0,MAX).map(f=>FP.adomanyozok[f[2]]).filter(Boolean))];
    const thumbs=ph.slice(0,MAX).map(f=>`<a href="https://fortepan.download/file/fortepan-eu/1600/fortepan_${f[0]}.jpg" target="_blank" rel="noopener" title="FORTEPAN / ${e(FP.adomanyozok[f[2]])} — ${T.nagy}" style="display:block;text-decoration:none;color:inherit">${kep(f[0])}<span style="font-size:11px;opacity:.75">${f[1]||'?'}</span></a>`).join('');
    const vols=Object.keys(h.e).sort();
    const ev=vols.map(v=>`<details${String(typeof EV!=='undefined'?EV:'')===v?' open':''}><summary style="cursor:pointer">${v} · ${h.n[v]} ${T.fo}</summary><div style="font-size:12px;line-height:1.35;max-height:140px;overflow:auto;padding:2px 0 4px">${h.e[v].map(x=>`<div>${e(x)}</div>`).join('')}${h.n[v]>h.e[v].length?'<div>…</div>':''}</div></details>`).join('');
    popup.setMaxWidth('390px').setLngLat(h.c).setHTML(`<div class="pp" style="max-height:min(68vh,560px);overflow:auto"><b>${e(h.a)}</b><div class="k" style="margin:2px 0 6px">${T.fotok(ph.length)}</div>
      <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px">${thumbs}</div>
      ${ph.length>MAX?`<div style="font-size:12px;margin-top:4px">${T.tobb(ph.length-MAX)}: ${ph.slice(MAX,MAX+30).map(f=>`<a href="https://fortepan.download/file/fortepan-eu/1600/fortepan_${f[0]}.jpg" target="_blank" rel="noopener" style="color:#ffd68c">${f[1]||'?'}</a>`).join(' · ')}</div>`:''}
      <div class="k" style="font-size:11px;margin:6px 0 8px">${T.jog}${don.length?' — '+don.map(e).join('; '):''}</div>
      <div class="k" style="margin-bottom:2px">${T.elof}</div>${ev}</div>`).addTo(map);
    { const el=popup.getElement(); if(el) el.style.zIndex='30'; }
    popup.once('close',()=>{ popup.setMaxWidth('320px'); const el=popup.getElement(); if(el) el.style.zIndex=''; });
  }
  function ctrl(){
    const c=document.getElementById('ctrl'); if(!c||document.getElementById('fpsect')) return;
    const s=document.createElement('div'); s.className='sect'; s.id='fpsect';
    s.innerHTML=`<h3>${T.cim}</h3><label class="chk"><input type="checkbox" id="fpon" ${ON?'checked':''}><span class="dot" style="background:transparent;border:2px solid #fff"></span>${T.be}</label>
      <label class="chk" style="margin-left:18px"><input type="checkbox" id="fpelott" ${ELOTT?'checked':''}> ${T.elott}</label><div style="margin:6px 0 2px 18px">${T.kat.map((n,k)=>`<label class="chk"><input type="checkbox" data-fpk="${k}" ${KSEL[k]?'checked':''}> ${n}</label>`).join('')}</div><p class="muted" id="fpinfo">${T.info}</p>`;
    c.insertBefore(s,c.firstChild);
    document.getElementById('fpon').onchange=async ev=>{ ON=ev.target.checked; try{localStorage.setItem('hb-fortepan',ON?'1':'0');}catch(_){} await apply(); };
    document.querySelectorAll('#fpsect [data-fpk]').forEach(c=>c.onchange=()=>{ KSEL[+c.dataset.fpk]=c.checked?1:0; try{localStorage.setItem('hb-fortepan-kat',KSEL.join(''));}catch(_){} filt(); });
    document.getElementById('fpelott').onchange=ev=>{ ELOTT=ev.target.checked; try{localStorage.setItem('hb-fortepan-elott',ELOTT?'1':'0');}catch(_){} filt(); };
  }
  async function apply(){
    if(!ON){ show(false); return; }
    const i=document.getElementById('fpinfo'); const old=i?i.textContent:'';
    if(!FP&&i) i.textContent=T.betolt;
    try{ await load(); }catch(_){ if(i) i.textContent=T.nincs; return; }
    if(i) i.textContent=old||T.info;
    layer(); filt(); if(VIEW==='varos') show(true);
  }
  const _vv=viewVaros; viewVaros=function(){ const r=_vv.apply(this,arguments); ctrl(); if(ON) apply(); return r; };
  const _b=base; base=function(){ show(false); return _b.apply(this,arguments); };
  if(typeof viewForrasok==='function'){ const _vf=viewForrasok; viewForrasok=function(){ const r=_vf.apply(this,arguments);
    const p=document.querySelector('#page .in'); if(p&&!p.querySelector('#fpforras')){ const d=document.createElement('div'); d.id='fpforras'; d.className='jvinfo'; d.innerHTML=T.forr; const h=p.querySelector('h2'); if(h&&h.nextSibling) p.insertBefore(d,h.nextSibling.nextSibling||null); else p.appendChild(d);} return r; }; }
  if(typeof VIEW!=='undefined'&&VIEW==='varos'&&document.getElementById('ctrl')){ ctrl(); if(ON) apply(); }
})();
