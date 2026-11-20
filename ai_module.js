/* ---------- Claude-értelmezés (061) ---------- */
// A lap a néző saját Claude-fiókján kérdezi Claude-ot ("sample" képesség). Ha a képesség nem érhető el
// (pl. a lap nem claude.ai-on fut), a gombok és a panel rejtve maradnak, a lap ugyanúgy működik.
let SAMPLE=null, AI_SEL=null, AI_CHAT=[], AI_CTRL=null, AI_BUSY=false;
const AI_KONTEXTUS=`Te a „Halló, Budapest!” várostörténeti webGIS-böngésző beépített értelmező segédje vagy (készítő: Ferenczi László, Univerzita Karlova, Ústav pro archeologii; PRIMUS/24/SSH/012).
A kutatás a két világháború közti Budapest várostopográfiáját vizsgálja („Frisnyák-féle” urbánus topo-szociológia): ipartopográfia, háztulajdon, cég- és tulajdonosi hálózatok, utcatipológia, kerülethatárokon átnyúló mintázatok.

FORRÁSOK ÉS KORLÁTOK
- Budapesti távbeszélő-névsor 1929. május (36 991 tétel; betűrendes rész + szaknévsor). Csak a telefonelőfizetőket mutatja: a lakosság tehetősebb, üzleti rétegét; a munkásnegyedek alulreprezentáltak. Az ágazati besorolás a szaknévsor rovataiból készült (21 ágazat); a szaknévsorban nem szereplők többsége lakás.
- Budapesti ingatlanok címtára 1933 (28 632 ingatlan, I–X. kerület): tulajdonostípus, helyben lakás, emeletszám, bérjövedelem (a címtár szerinti évi bérjövedelem pengőben). 96% házszámra vagy utcára geokódolva; a pontok kb. 50–150 m pontosak. A honlapon csak 500 m-es cellákba összesítve (legalább 5 ingatlan/cella).
- BFL közjegyzői okiratok 1925–1935 (1 076 okirat, Hungaricana) – cégjegyzők, cégek; a cégek székhelye 507-ből 227-nél azonosított (telefonkönyv). Ez célzott minta, nem teljes cégjegyzék.
- Kerülethatárok: az 1929-es kerületek becsült (Voronoi-alapú) határai.
- Nullmodellek: a „véletlen” arányok és várható értékek véletlen párosításból (2000 permutáció) vagy kerületen belüli permutációból származnak. Kis elemszámnál (n < 30) a különbség bizonytalan.
ADATVÉDELEM: személyekről csak azt mondhatod, ami az adatszeletben szerepel (a nevek csak telefonkönyvben ≥ 0,95 bizonyossággal azonosított cégjegyzőké). Ne találgass személyek lakóhelyéről, vallásáról, származásáról, sorsáról.

HOGYAN VÁLASZOLJ
- Magyarul, tárgyszerűen, kb. 150–280 szóban, rövid bekezdésekben vagy pontokban, ezekkel a címkékkel: **Megfigyelés** (mit mutatnak a számok, összevetve a kerületi/városi szinttel) · **Lehetséges értelmezés** (várostörténeti magyarázatok, feltevésként jelölve) · **Óvatosság** (forráshiány, kis elemszám, geokódolás, reprezentativitás) · **Továbbvizsgálható** (1–2 konkrét kérdés vagy összevetés a honlap rétegeivel).
- Számot csak az adatszeletből vagy az eszközök (tools) eredményéből közölj; ha összevetés kell, hívd meg az eszközöket. Ne találj ki adatot. Ha az adat kevés, mondd ki.
- Történeti háttértudást (pl. városrész jellege, iparágak, intézmények) használhatsz, de jelöld, hogy az nem a honlap adataiból jön.`;

function aiInit(){
  if(!window.claude || typeof window.claude.use!=='function') return;
  window.claude.use('sample').then(s=>{ if(!s) return; SAMPLE=s; document.body.classList.add('ai-on'); aiMountAsk(); }).catch(()=>{});
}
/* --- segédfüggvények --- */
function aiPip(x,y,poly){ let ins=false; for(const ring of poly){ for(let i=0,j=ring.length-1;i<ring.length;j=i++){ const [xi,yi]=ring[i],[xj,yj]=ring[j]; if(((yi>y)!==(yj>y)) && (x<(xj-xi)*(y-yi)/(yj-yi)+xi)) ins=!ins; } } return ins; }
function aiKer(x,y){ if(!kerData) return null; for(const f of kerData.features){ const g=f.geometry; const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates; if(polys.some(p=>aiPip(x,y,p))) return f.properties.kerulet_1929; } return null; }
function aiCentroid(f){ const r=f.geometry.type==='Polygon'?f.geometry.coordinates[0]:f.geometry.coordinates[0][0]; let x=0,y=0; r.forEach(p=>{x+=p[0];y+=p[1];}); return [x/r.length,y/r.length]; }
const aiR=(v,d=1)=>v==null||isNaN(v)?null:Math.round(v*10**d)/10**d;
const HAZ_K=['ber','ceg','kozt','uo','tars','em','villa','magan','telek','no'];
function aiHazNum(p,k){ const v=p[k]; return v==null||v==='null'?null:+v; }
function aiHazKer(){ if(!HAZ) return null; if(HAZ._ker) return HAZ._ker; HAZ.features.forEach(f=>{ const [x,y]=aiCentroid(f); f.properties._ker=aiKer(x,y); }); HAZ._ker=true; return true; }
function aiStat(vals){ vals=vals.filter(v=>v!=null).sort((a,b)=>a-b); if(!vals.length) return null; const m=vals.reduce((a,b)=>a+b,0)/vals.length; return {cellak:vals.length, atlag:aiR(m), median:aiR(vals[Math.floor(vals.length/2)]), min:aiR(vals[0]), max:aiR(vals[vals.length-1])}; }
function aiHazCella(id){
  if(!HAZ) return {hiba:'A háztulajdon-réteg még nincs betöltve: nyisd meg a Háztulajdon fület.'}; aiHazKer();
  const f=HAZ.features.find(x=>x.properties.id===id); if(!f) return {hiba:'nincs ilyen cella'};
  const p=f.properties, ker=p._ker, out={cella:id, kerulet:ker, ingatlanok:p.n, kozeppont:aiCentroid(f).map(v=>aiR(v,4)), mutatok:{}, kerulet_atlag:{}, varosi_atlag:{}, percentilis_a_varosban:{}};
  HAZ_K.forEach(k=>{ const v=aiHazNum(p,k); out.mutatok[k]=aiR(v);
    const all=HAZ.features.map(g=>aiHazNum(g.properties,k)).filter(v=>v!=null);
    const kk=HAZ.features.filter(g=>g.properties._ker===ker).map(g=>aiHazNum(g.properties,k));
    out.kerulet_atlag[k]=aiStat(kk)?.median??null; out.varosi_atlag[k]=aiStat(all)?.median??null;
    if(v!=null) out.percentilis_a_varosban[k]=Math.round(100*all.filter(a=>a<=v).length/all.length); });
  out.mutato_jelentes=aiHazJel(); return out;
}
function aiHazJel(){ const o={}; Object.entries(HAZ_MUTATO).forEach(([k,m])=>o[k]=m.nev); o.magan='Magánszemélyek, házaspárok, tulajdonostársak (%)'; o.telek='Beépítetlen telek (%)'; o.no='Nő tulajdonos a magántulajdonban (%)'; o.megjegyzes='A kerületi és városi érték a cellák mediánja.'; return o; }
function aiFirm(id){
  if(!CGEO) return {hiba:'A cégréteg még nincs betöltve: nyisd meg a Céghálók fület.'};
  const f=CGEO.cegek.features.find(x=>x.properties.id===id); if(!f) return {hiba:'nincs ilyen cég'};
  const p=f.properties, [x,y]=f.geometry.coordinates;
  const ff=CGEO.elek.features.filter(l=>l.properties.t==='ff'&&(l.properties.a===id||l.properties.b===id)).map(l=>{ const j=l.properties.a===id?l.properties.b:l.properties.a; const q=CGEO.cegek.features[j]; return {ceg:q.properties.nev, id:j, kerulet:aiKer(...q.geometry.coordinates), km:l.properties.km, reteg:l.properties.r, kozos_cegjegyzo:l.properties.w}; });
  const fh=CGEO.elek.features.filter(l=>l.properties.t==='fh'&&l.properties.a===id).map(l=>({km:l.properties.km, reteg:l.properties.r}));
  const hz={}; CGEO.hazak.features.filter(h=>h.properties.a===id).forEach(h=>hz[h.properties.ker||'?']=(hz[h.properties.ker||'?']||0)+1);
  return {ceg:p.nev, id, szekhely_kerulete:aiKer(x,y), ismert_cegjegyzok:p.jz, hazak_szama_1933:p.hz, hazak_keruletenkent:hz, cegjegyzok_telefonkonyvben_azonositva:p.szem||null, osszefonodasok_kozos_cegjegyzovel:ff, sajat_hazak_tavolsaga:fh, retegek_jelentese:'helyi ≤ 1 km, kerületi 1–3 km, városi > 3 km (légvonal a székhelytől)'};
}
function aiRetegek(){ if(!CGEO) return {hiba:'nincs betöltve'}; const o={}; Object.entries(CGEO.retegek).forEach(([t,R])=>{ const tot=Object.values(R.megfigyelt).reduce((a,b)=>a+b,0); o[t==='ff'?'ceg_ceg':'ceg_haz']={kapcsolatok:tot, megfigyelt_arany:Object.fromEntries(Object.entries(R.megfigyelt).map(([k,v])=>[k,aiR(v/tot,3)])), veletlen_parositasbol_vart_arany:R.vart_arany}; }); return o; }
const AI_ROM=/^\s*(X|IX|VIII|VII|VI|V|IV|III|II|I)\./;
function aiElofKer(ker){
  if(!D) return {hiba:'nincs betöltve'};
  const by={}; D.tetelek.forEach(t=>{ const m=(t[4]||'').match(AI_ROM); const k=m?m[1]:'?'; if(ker && k!==ker) return; const a=t[6]>=0?AG[t[6]]:'Szaknévsorban nem szereplő (főként lakás)'; (by[k]=by[k]||{osszes:0,agazatok:{}}); by[k].osszes++; by[k].agazatok[a]=(by[k].agazatok[a]||0)+1; });
  Object.values(by).forEach(v=>{ v.agazatok=Object.fromEntries(Object.entries(v.agazatok).sort((a,b)=>b[1]-a[1])); });
  return {forras:'telefonkönyv 1929, kerület a címből', keruletek:by};
}
const AI_TOOLS=[
  {name:'haz_cella', description:'Egy 500 m-es háztulajdon-cella (1933) összes mutatója, a kerületi és a városi mediánnal és a városi percentilissel.', inputSchema:{type:'object',properties:{id:{type:'integer'}},required:['id']}, execute:i=>aiHazCella(+i.id)},
  {name:'haz_kerulet_osszevetes', description:'Egy háztulajdon-mutató eloszlása kerületenként (cellák átlaga, mediánja, min., max.). Mutatók: ber, ceg, kozt, uo, tars, em, villa, magan, telek, no.', inputSchema:{type:'object',properties:{mutato:{type:'string'}},required:['mutato']}, execute:i=>{ if(!HAZ) return {hiba:'A Háztulajdon fül még nincs betöltve.'}; aiHazKer(); const k=i.mutato; if(!HAZ_K.includes(k)) throw new Error('ismeretlen mutató'); const by={}; HAZ.features.forEach(f=>{(by[f.properties._ker||'?']=by[f.properties._ker||'?']||[]).push(aiHazNum(f.properties,k));}); const o={}; Object.keys(by).sort().forEach(x=>o[x]=aiStat(by[x])); return {mutato:aiHazJel()[k], keruletek:o, varos:aiStat(HAZ.features.map(f=>aiHazNum(f.properties,k)))}; }},
  {name:'haz_rangsor', description:'A legmagasabb vagy legalacsonyabb értékű háztulajdon-cellák egy mutató szerint (legalább 5 ingatlan).', inputSchema:{type:'object',properties:{mutato:{type:'string'},irany:{type:'string',enum:['csokkeno','novekvo']},n:{type:'integer'}},required:['mutato']}, execute:i=>{ if(!HAZ) return {hiba:'A Háztulajdon fül még nincs betöltve.'}; aiHazKer(); const k=i.mutato, n=Math.min(+i.n||8,15); const a=HAZ.features.filter(f=>aiHazNum(f.properties,k)!=null).map(f=>({cella:f.properties.id, kerulet:f.properties._ker, ertek:aiR(aiHazNum(f.properties,k)), ingatlanok:f.properties.n})); a.sort((x,y)=>i.irany==='novekvo'?x.ertek-y.ertek:y.ertek-x.ertek); return a.slice(0,n); }},
  {name:'ceg_keres', description:'Cégek keresése névrészlet alapján a térképen lokalizált cégek között (id, cégjegyzők, házak, összefonódások száma).', inputSchema:{type:'object',properties:{q:{type:'string'}},required:['q']}, execute:i=>{ if(!CGEO) return {hiba:'A Céghálók fül még nincs betöltve.'}; const q=fold(i.q); return CGEO.cegek.features.filter(f=>f.properties.nf.includes(q)&&f.properties.nev!=='egyéni cég').slice(0,10).map(f=>({id:f.properties.id, ceg:f.properties.nev, cegjegyzok:f.properties.jz, hazak:f.properties.hz, osszefonodasok:f.properties.ff})); }},
  {name:'ceg_adat', description:'Egy lokalizált cég adatai: székhely kerülete, házai kerületenként, közös cégjegyzős partnerei távolsággal és távolsági réteggel.', inputSchema:{type:'object',properties:{id:{type:'integer'}},required:['id']}, execute:i=>aiFirm(+i.id)},
  {name:'kapcsolatretegek', description:'A cég–cég és a cég–ház kapcsolatok megoszlása távolsági rétegek szerint, a véletlen párosításból várt arányokkal.', inputSchema:{type:'object',properties:{}}, execute:()=>aiRetegek()},
  {name:'elofizetok_keruletenkent', description:'Az 1929-es telefonelőfizetők száma ágazatonként kerületenként (opcionálisan egy kerületre szűkítve, pl. "VIII").', inputSchema:{type:'object',properties:{kerulet:{type:'string'}}}, execute:i=>aiElofKer(i.kerulet||null)}
];
/* --- panel --- */
function aiEnsurePanel(){
  let p=document.getElementById('ai'); if(p) return p;
  p=document.createElement('div'); p.id='ai';
  p.innerHTML=`<header><b>✦ Claude-értelmezés</b><span class="muted" id="aisub"></span><button class="x" id="aix" aria-label="Bezárás">×</button></header>
   <div id="aibody"></div><div id="aiforr" class="muted"></div>
   <form id="aiform"><input id="aiq" placeholder="Kérdezz az adatról…" autocomplete="off"><button class="b" id="aigo">Küldés</button></form>
   <div class="muted" id="aifoot">A válaszokat Claude a lap nyilvános, összesített adataiból készíti, a saját Claude-fiókod terhére; tévedhet – a számokat ellenőrizd a térképen. <a href="#" id="aicopy">Másolás</a> · <a href="#" id="ainew">Új beszélgetés</a></div>`;
  document.body.appendChild(p);
  p.querySelector('#aix').onclick=()=>{ if(AI_CTRL) AI_CTRL.abort(); p.style.display='none'; };
  p.querySelector('#aiform').onsubmit=e=>{ e.preventDefault(); const q=p.querySelector('#aiq').value.trim(); if(q){ p.querySelector('#aiq').value=''; aiAsk(q); } };
  p.querySelector('#aicopy').onclick=e=>{ e.preventDefault(); const t=[...p.querySelectorAll('.aimsg')].map(d=>d.innerText).join('\n\n')+'\n\n'+p.querySelector('#aiforr').innerText; navigator.clipboard?.writeText(t); };
  p.querySelector('#ainew').onclick=e=>{ e.preventDefault(); AI_CHAT=[]; p.querySelector('#aibody').innerHTML=''; p.querySelector('#aiforr').textContent=''; };
  return p;
}
function aiMountAsk(){
  const side=document.getElementById('side'); if(document.getElementById('aiask')) return;
  const d=document.createElement('div'); d.id='aiask'; d.className='sect';
  d.innerHTML=`<button class="b aiopen" style="width:100%">✦ Kérdezz az adatról (Claude)</button>`;
  side.insertBefore(d, side.querySelector('.credit'));
  d.querySelector('button').onclick=()=>{ const p=aiEnsurePanel(); p.style.display='flex'; aiSub(); p.querySelector('#aiq').focus(); };
}
const AI_NEZET={varos:'„Éjszakai város”',ipartopografia:'Ipartopográfia',haztulajdon:'Háztulajdon 1933',cegek:'Céghálók','torteneti-terkepek':'Történeti térképek',forrasok:'Feldolgozott források',modszer:'Módszer'};
function aiSub(){ const s=document.getElementById('aisub'); if(s) s.textContent=AI_SEL?' · '+AI_SEL.cim:' · '+(AI_NEZET[VIEW]||VIEW); }
function aiBtn(){ return SAMPLE?`<button class="b aibtn" type="button">✦ Értelmezd (Claude)</button>`:''; }
document.addEventListener('click',e=>{ if(e.target.closest('.aibtn')){ e.preventDefault(); e.stopPropagation(); aiInterpret(); } },true);
function aiMd(s){ s=esc(s); s=s.replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/^#{1,4}\s*(.+)$/gm,'<b>$1</b>').replace(/^\s*[-•]\s+(.+)$/gm,'<li>$1</li>'); s=s.replace(/(<li>.*?<\/li>\n?)+/gs,m=>'<ul>'+m.replace(/\n/g,'')+'</ul>'); return s.split(/\n{2,}/).map(x=>x.startsWith('<ul>')?x:'<p>'+x.replace(/\n/g,'<br>')+'</p>').join(''); }
function aiSetSel(kind,cim,data,forras){ AI_SEL={kind,cim,data,forras}; }
function aiInterpret(){
  if(!AI_SEL) return; const p=aiEnsurePanel(); p.style.display='flex';
  AI_CHAT=[]; p.querySelector('#aibody').innerHTML='';
  const feladat={haz:'Értelmezd ezt az 500 m-es háztulajdon-cellát (1933): miben tér el a kerületétől és a várostól, és mit jelezhet ez a terület társadalmi-gazdasági jellegéről?',
    ipar:'Értelmezd ezt az ipartopográfiai cellát (telefonkönyv 1929): milyen gazdasági profil rajzolódik ki, és hogyan illeszkedik a cellatípusba?',
    ceg:'Értelmezd ennek a cégnek a helyét a cég- és tulajdonhálóban és a térben: helyi vagy városi léptékű kapcsolatai vannak-e, és mit jelezhet ez?',
    net:'Értelmezd a hálózatban kijelölt csomópontot és közvetlen környezetét: milyen szerepet tölt be (összekötő, holding, perifériás), és mit jelezhet ez?'}[AI_SEL.kind];
  aiAsk(feladat, true);
}
async function aiAsk(q, auto){
  if(!SAMPLE||AI_BUSY) return; const p=aiEnsurePanel(); aiSub();
  const body=p.querySelector('#aibody');
  const u=document.createElement('div'); u.className='aiq'; u.textContent=q; body.appendChild(u);
  const a=document.createElement('div'); a.className='aimsg'; a.innerHTML='<span class="muted">Claude gondolkodik…</span>'; body.appendChild(a); body.scrollTop=body.scrollHeight;
  let content=q;
  if(!AI_CHAT.length){
    content=AI_KONTEXTUS+`\n\nAKTUÁLIS NÉZET: ${VIEW}`+(AI_SEL?`\nKIJELÖLT ADATSZELET (${AI_SEL.cim}):\n`+JSON.stringify(AI_SEL.data):'\nNincs kijelölt adatszelet; használd az eszközöket.')+`\n\nFELADAT / KÉRDÉS: ${q}`;
  }
  AI_CHAT.push({role:'user',content});
  p.querySelector('#aiforr').textContent=AI_SEL?`Adatszelet: ${AI_SEL.forras} · Halló, Budapest! (${new Date().toISOString().slice(0,10)})`:'Adatszelet: a lap nyilvános összesítései (eszközhívásokkal)';
  AI_BUSY=true; p.querySelector('#aigo').disabled=true; AI_CTRL=new AbortController();
  try{
    const r=await SAMPLE(AI_CHAT,{tools:AI_TOOLS, modelTier:'default', cache:false, signal:AI_CTRL.signal, onText:({text})=>{ a.innerHTML=aiMd(text); body.scrollTop=body.scrollHeight; }});
    a.innerHTML=aiMd(r.text)+(r.truncated?'<p class="muted">(A válasz csonka.)</p>':''); AI_CHAT.push({role:'assistant',content:r.text});
  }catch(err){
    AI_CHAT.pop();
    if(err&&err.code==='not_granted'){ a.innerHTML='<p class="muted">A Claude-értelmezéshez engedély kell; enélkül a lap többi része változatlanul használható.</p>'; }
    else if(err&&err.code==='rate_limited'){ a.innerHTML='<p class="muted">Most túl sok kérés érkezett; próbáld újra egy kis idő múlva.</p>'; }
    else if(err&&err.name==='AbortError'){ a.innerHTML='<p class="muted">Megszakítva.</p>'; }
    else a.innerHTML='<p class="muted">Nem sikerült választ kapni'+(err&&err.message?': '+esc(err.message):'')+'.</p>'+(err&&err.text?aiMd(err.text):'');
  }finally{ AI_BUSY=false; p.querySelector('#aigo').disabled=false; AI_CTRL=null; }
}
aiInit();
