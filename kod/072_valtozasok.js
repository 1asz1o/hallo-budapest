/* ---------- Idősíkok (072) ---------- */
// Az előfizetői rétegek listája az idoretegek.json-ból jön: újabb kötet = új elem a „retegek” tömbben, a kód nem változik.
let IR=null, EV=1929, EVDATA={}, VCSEL=null, VCPAR=null, VCMET='n', VCGRP=0;
async function irLoad(){ if(!IR){ IR=await fetch('data/idoretegek.json').then(r=>r.json()); VCSEL=new Set(IR.retegek.map(r=>r.ev)); } return IR; }
function evLabel(ev){ const r=IR&&IR.retegek.find(x=>x.ev===ev); return r?r.cimke:String(ev); }
async function setEv(ev){
  await irLoad();
  if(!EVDATA[1929]) EVDATA[1929]=D;
  if(!EVDATA[ev]){ const r=IR.retegek.find(x=>x.ev===ev); EVDATA[ev]=await fetch(r.fajl).then(x=>x.json()); }
  EV=ev; D=EVDATA[ev]; IDX=null; popup.remove(); closeWin();
  map.getSource('pts').setData({type:'FeatureCollection',features:D.tetelek.map((t,i)=>({type:'Feature',id:i,properties:{i,m:makroOf[t[6]]},geometry:{type:'Point',coordinates:[t[0],t[1]]}}))});
  const utcas=D.tetelek.some(t=>t[10]>=0);
  setVis(['utca-hit','utca-hl','utca-hl-glow','utca-sel'],utcas&&VIEW==='varos');
  document.querySelector('.brand p').innerHTML=`A főváros telefonelőfizetői térképen · ${evLabel(ev)}<br>Budapesti telefonkönyvek 1906–1950`;
  if(VIEW==='varos') viewVaros();
}
function evSect(){
  if(!IR) return '';
  const r=IR.retegek.find(x=>x.ev===EV);
  return `<div class="sect"><h3>Idősík</h3><div style="display:flex;gap:6px;flex-wrap:wrap">${IR.retegek.map(x=>`<button class="b evb" data-ev="${x.ev}" style="${x.ev===EV?'background:#ffd27a;border-color:#ffd27a;color:#1b2a44;font-weight:600':''}">${x.ev}</button>`).join('')}</div>
   <p class="muted" style="margin-top:6px">${esc(r.forras)} · ${r.tetel.toLocaleString('hu-HU')} tétel.${r.szaknevsor?'':' <b>Szaknévsor nincs:</b> az ágazat a névben szereplő foglalkozásból becsült, az utcalista nem elérhető.'}</p></div>`;
}
/* --- Változások fül --- */
const DIV=['#2b6cb0','#6f9fd0','#b7cde6','#e6e2da','#f3c79a','#e48a4a','#b8501b'];   // csökkenés – stabil – növekedés
const SEQ=['#f3efe6','#d9e4f0','#b0c9e2','#7fa6cf','#4f7fb6','#2a5a96','#173c70'];
function vcPairs(){ const s=[...VCSEL].sort((a,b)=>a-b); const p=[]; for(let i=0;i+1<s.length;i++) p.push([s[i],s[i+1]]); if(s.length>2) p.push([s[0],s[s.length-1]]); return p; }
function vcValue(r,A,B){
  const a=r[A], b=r[B]; if(!a||!b) return null;
  if(VCMET==='n'){ if(a.n+b.n<10) return null; const sa=(a.n+0.5)/IR.osszes[A], sb=(b.n+0.5)/IR.osszes[B]; return Math.log2(sb/sa); }
  if(VCMET==='m'){ if(a.n<10||b.n<10) return null; return 100*(b.m[VCGRP]/b.n-a.m[VCGRP]/a.n); }
  return null;
}
function vcFolyt(k,A,B){ const p=IR.parok[A+'-'+B]; if(!p) return null; const x=p.ki[k]; if(!x) return null; const n=(x.marad||0)+(x.kozel||0)+(x.tavol||0)+(x.nincs||0); if(n<10) return null; return 100*((x.marad||0)+(x.kozel||0))/n; }
function vcSteps(){ return VCMET==='n'?[-1.5,-0.75,-0.25,0.25,0.75,1.5]:VCMET==='m'?[-15,-7,-2,2,7,15]:[5,10,15,20,30,40]; }
function vcPaint(){
  if(!map.getSource('vc')) return;
  const [A,B]=VCPAR; const st=vcSteps(); const pal=VCMET==='f'?SEQ:DIV;
  IR.cellak.features.forEach(f=>{ const v=VCMET==='f'?vcFolyt(f.properties.k,A,B):vcValue(f.properties.r,A,B); f.properties.v=v==null?-999:v; f.properties.nv=v==null?1:0; });
  map.getSource('vc').setData(IR.cellak);
  const e=['step',['get','v'],pal[0]]; st.forEach((t,i)=>e.push(t,pal[i+1]));
  map.setPaintProperty('vc','fill-color',['case',['==',['get','nv'],1],'rgba(0,0,0,0)',e]);
  const fmt=VCMET==='n'?(x=>(x>0?'×':'÷')+Math.pow(2,Math.abs(x)).toFixed(1)):VCMET==='m'?(x=>(x>0?'+':'')+x+' %-pont'):(x=>x+'%');
  const lab=VCMET==='n'?'Részesedés a városi előfizetőkből: változás':VCMET==='m'?`„${MAKRO[VCGRP].nev}” aránya a cellában: változás`:`A ${A}-es előfizetők közül ${B}-ben is megtalálható, 1 km-en belül`;
  document.getElementById('vcleg').innerHTML=`<b>${lab}</b><div class="muted" style="margin:2px 0 4px">${A} → ${B}</div>`+pal.map((c,i)=>`<div class="chk"><span class="sw" style="background:${c}"></span>${i==0?'< '+fmt(st[0]):i==pal.length-1?'≥ '+fmt(st[i-1]):fmt(st[i-1])+' – '+fmt(st[i])}</div>`).join('')+`<div class="chk"><span class="sw" style="background:transparent;border:1px dashed #b9b2a5"></span>kevés adat (n &lt; 10)</div>`;
}
function vcCell(f){
  const p=f.properties, r=typeof p.r==='string'?JSON.parse(p.r):p.r, s=[...VCSEL].sort((a,b)=>a-b);
  const row=(lab,fn)=>`<tr><td>${lab}</td>${s.map(ev=>`<td>${fn(r[ev]||{n:0,m:[]},ev)}</td>`).join('')}</tr>`;
  let h=`<table class="vt"><tr><th></th>${s.map(ev=>`<th>${ev}</th>`).join('')}</tr>`+
    row('Előfizető',x=>x.n.toLocaleString('hu-HU'))+row('Részesedés (‰)',(x,ev)=>(1000*x.n/IR.osszes[ev]).toFixed(1));
  MAKRO.forEach((m,g)=>{ h+=row(`<span class="dot" style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${m.szin}"></span> ${m.nev.split(',')[0]}`,x=>x.n?Math.round(100*(x.m[g]||0)/x.n)+'%':'–'); });
  h+='</table>';
  Object.entries(IR.parok).forEach(([k,v])=>{ const x=v.ki[p.k]; if(!x) return; const n=(x.marad||0)+(x.kozel||0)+(x.tavol||0)+(x.nincs||0); const [A,B]=k.split('-');
    h+=`<h4>Folytonosság ${A} → ${B}</h4><div class="bar"><span style="width:210px">ugyanott (≤ 100 m)</span><span class="n">${x.marad||0}</span></div><div class="bar"><span style="width:210px">közelben (100 m – 1 km)</span><span class="n">${x.kozel||0}</span></div><div class="bar"><span style="width:210px">távolabb (névegyezés, bizonytalan)</span><span class="n">${x.tavol||0}</span></div><div class="bar"><span style="width:210px">nem található ${B}-ben</span><span class="n">${x.nincs||0}</span></div><p class="muted">${n} ${A}-es előfizetőből; ${v.be[p.k]||0} ${B}-es előfizető ide költözött vagy itt maradt.</p>`; });
  h+=`<p class="muted">Az ágazati arányok egységes, foglalkozásnévből becsült besorolással készültek minden évre (a ${s.join(', ')} rétegek így összevethetők).</p>`;
  openWin('500 m-es cella',`${s.join(' · ')} · kattints a térképen másik cellára`,h);
  document.getElementById('win').style.right='436px';
}
async function viewValt(){
  base(true); setVis(['pts','pts-glow','pts-hl','utca-hit','utca-hl','utca-hl-glow','utca-sel','utca-base','cell','cell-line','cell-shadow'],false);
  await irLoad();
  if(!map.getSource('vc')){
    map.addSource('vc',{type:'geojson',data:IR.cellak});
    map.addLayer({id:'vc',type:'fill',source:'vc',paint:{'fill-color':'#ccc','fill-opacity':['case',['boolean',['feature-state','hover'],false],1,.88]}},'ker');
    map.addLayer({id:'vc-line',type:'line',source:'vc',paint:{'line-color':'#fff','line-width':.8}},'ker');
    let hv=null;
    map.on('mousemove','vc',e=>{ if(hv!==null) map.setFeatureState({source:'vc',id:hv},{hover:false}); hv=e.features[0].id; map.setFeatureState({source:'vc',id:hv},{hover:true}); map.getCanvas().style.cursor='pointer'; });
    map.on('mouseleave','vc',()=>{ if(hv!==null) map.setFeatureState({source:'vc',id:hv},{hover:false}); hv=null; map.getCanvas().style.cursor=''; });
    map.on('click','vc',e=>{ if(VIEW==='valtozasok') vcCell(e.features[0]); });
  }
  setVis(['vc','vc-line'],true);
  const ctrl=()=>{
    const pr=vcPairs(); if(!VCPAR||!pr.some(p=>p[0]===VCPAR[0]&&p[1]===VCPAR[1])) VCPAR=pr[0]||null;
    const folyt=VCPAR&&IR.parok[VCPAR[0]+'-'+VCPAR[1]];
    if(VCMET==='f'&&!folyt) VCMET='n';
    document.getElementById('ctrl').innerHTML=`<div class="sect"><h3>Idősíkok (legalább kettő)</h3>${IR.retegek.map(r=>`<label class="chk"><input type="checkbox" data-ev="${r.ev}" ${VCSEL.has(r.ev)?'checked':''}> ${r.cimke} <span class="muted">(${r.tetel.toLocaleString('hu-HU')})</span></label>`).join('')}
      <p class="muted">Újabb feldolgozott kötetek itt jelennek meg.</p></div>
     <div class="sect"><h3>Összevetett pár</h3>${pr.length?pr.map(p=>`<label class="chk"><input type="radio" name="vcp" value="${p[0]}-${p[1]}" ${VCPAR&&p[0]===VCPAR[0]&&p[1]===VCPAR[1]?'checked':''}> ${p[0]} → ${p[1]}</label>`).join(''):'<p class="muted">Jelölj ki legalább két idősíkot.</p>'}</div>
     <div class="sect"><h3>Mutató</h3>
      <label class="chk"><input type="radio" name="vcm" value="n" ${VCMET==='n'?'checked':''}> Előfizetők részesedése (sűrűsödés / ritkulás)</label>
      <label class="chk"><input type="radio" name="vcm" value="m" ${VCMET==='m'?'checked':''}> Ágazati főcsoport aránya</label>
      <select id="vcg" style="margin:2px 0 6px 24px;width:calc(100% - 24px)" ${VCMET==='m'?'':'disabled'}>${MAKRO.map((m,i)=>`<option value="${i}" ${i===VCGRP?'selected':''}>${m.nev}</option>`).join('')}</select>
      <label class="chk" style="${folyt?'':'opacity:.45'}"><input type="radio" name="vcm" value="f" ${VCMET==='f'?'checked':''} ${folyt?'':'disabled'}> Folytonosság (ugyanazok az előfizetők)</label>
      <div id="vcleg" style="margin-top:10px"></div><p class="muted">Kattints egy cellára: az összes kijelölt idősík adatai egy táblázatban.</p></div>`;
    document.querySelectorAll('#ctrl input[data-ev]').forEach(c=>c.onchange=()=>{ const ev=+c.dataset.ev; if(c.checked) VCSEL.add(ev); else if(VCSEL.size>2) VCSEL.delete(ev); else c.checked=true; ctrl(); });
    document.querySelectorAll('input[name=vcp]').forEach(c=>c.onchange=()=>{ VCPAR=c.value.split('-').map(Number); ctrl(); });
    document.querySelectorAll('input[name=vcm]').forEach(c=>c.onchange=()=>{ VCMET=c.value; ctrl(); });
    document.getElementById('vcg').onchange=e=>{ VCGRP=+e.target.value; vcPaint(); };
    if(VCPAR) vcPaint();
  };
  ctrl();
  // városi összesítés minden rétegre
  const s=IR.retegek.map(r=>r.ev), sum=(ev,g)=>IR.cellak.features.reduce((a,f)=>a+((f.properties.r[ev]||{m:[]}).m[g]||0),0);
  const r=document.getElementById('res'); r.style.display='block';
  r.innerHTML=`<h2>Változások</h2>
   <p>A telefonkönyvek idősíkjainak összevetése 500 m-es cellákban. Bármely két vagy több feldolgozott kötet kijelölhető; az összevetett pár a bal oldalon választható, több idősíknál az egymást követő párok mellett az első–utolsó összevetés is.</p>
   <h4>Mutatók</h4>
   <ul><li><b>Előfizetők részesedése</b>: a cella hány ezreléke a város összes előfizetőjének az egyik és a másik évben. Mivel 1906-ban négyszer kevesebb előfizető volt, nem a darabszámot, hanem a részesedést hasonlítjuk össze: a narancs cellák súlya nőtt, a kékeké csökkent.</li>
   <li><b>Ágazati főcsoport aránya</b>: a cella előfizetőin belüli arány változása százalékpontban.</li>
   <li><b>Folytonosság</b>: a korábbi kötet előfizetői közül hányan találhatók meg a későbbiben is, ugyanott vagy 1 km-en belül.</li></ul>
   <h4>Városi összesítés (főcsoportok aránya)</h4>
   <table class="vt"><tr><th></th>${s.map(ev=>`<th>${ev}</th>`).join('')}</tr><tr><td>Előfizető</td>${s.map(ev=>`<td>${IR.osszes[ev].toLocaleString('hu-HU')}</td>`).join('')}</tr>
   ${MAKRO.map((m,g)=>`<tr><td><span class="dot" style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${m.szin}"></span> ${m.nev.split(',')[0]}</td>${s.map(ev=>`<td>${Math.round(100*sum(ev,g)/IR.osszes[ev])}%</td>`).join('')}</tr>`).join('')}</table>
   <h4>Mire figyeljünk</h4>
   <ul><li><b>Más társadalmi minta.</b> 1906-ban a telefon főként az üzleti élet, a hivatalok és a felső rétegek eszköze volt; 1929-re a polgári lakásokban is elterjedt. A változás tehát a telefon terjedését is mutatja, nem csak a város átalakulását.</li>
   <li><b>Egységes ágazati besorolás.</b> Az 1906-os kötetnek nincs szaknévsora, ezért az ágazati arányok minden évre ugyanazzal, a foglalkozásnevekből dolgozó kulcsszavas besorolással készültek (a „Ipartopográfia” fül 1929-es szaknévsori besorolásától eltérhetnek). A besorolatlan tételek főként magánlakások.</li>
   <li><b>Folytonosság.</b> Az összekötés név alapján készült; a „távolabb” kategóriában névrokonok is lehetnek, ezért a térkép csak az 1 km-en belüli egyezéseket számolja.</li>
   <li><b>Helyek.</b> Az 1906-os címek 92%-a került térképre (82% házszámra), a régi utcanevek feloldásával (Budapest Időgép 1908; a belső Kerepesi út = a mai Rákóczi út).</li></ul>
   <p class="muted">Források: telefonkönyvek 1906. november és 1929. május (FSZEK / Hungaricana); saját feldolgozás (066–072).</p>`;
  map.getContainer().style.right='420px'; map.resize();
}
