# 208c – honlap: (1) Ipar › Változások: szaknévsori összevetés bármely két szaknévsoros évre (új alapértelmezett mód);
#               (2) Cégek › Változások: bármely két év összevetése (alsó/felső év választó), a cegp_<m>.json-ból számolva
P = '/home/claude/work/site/index.html'; s = open(P, encoding='utf-8').read()
def r(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (c, a[:100]); s = s.replace(a, b)

# ---------- (1) IPAR: szaknévsori összevetés ----------
IVS = r"""
/* 208: szaknévsori összevetés bármely két szaknévsoros évre (iparv_<m>.json, iparv_utca.json; a böngésző számol) */
let VCFORR='sz'; try{ if(localStorage.getItem('hb-vcforr')==='tel') VCFORR='tel'; }catch(e){}
let IVPAR=[1929,1936], IVAGG=500, IVMUT='tv', IVAG=0, IVD={}, IVFC=null;
const IVMIN=()=>IVAGG==='utca'?5:IVAGG===500?30:10;
const IVMUTN={tv:'Övezettípus-váltás',hd:'Az ágazati profil változása (Hellinger-távolság)',ds:'A cella súlya a szaknévsori tételek között (B / A)',da:'Egy ágazat aránya: változás (%-pont)'};
function vcForrHtml(){ return `<div class="sect"><h3>Összevetés alapja</h3><div class="racs"><button data-vcf="sz" class="${VCFORR==='sz'?'on':''}">szaknévsorok (6 év)</button><button data-vcf="tel" class="${VCFORR==='tel'?'on':''}">telefonkönyvek (10 kötet)</button></div><p class="muted" style="margin:6px 0 0">${VCFORR==='sz'?'A szaknévsori tételek ágazati összetétele (1917, 1929, 1936, 1947, 1948, 1949).':'A teljes előfizetői kör, a foglalkozásnévből becsült főcsoportokkal (1906–1950).'}</p></div>`; }
function vcForrBind(){ document.querySelectorAll('#ctrl [data-vcf]').forEach(b=>b.onclick=()=>{ VCFORR=b.dataset.vcf; try{ localStorage.setItem('hb-vcforr',VCFORR); }catch(e){} viewValt(); }); }
async function ivLoad(){ const k=String(IVAGG); if(!IVD[k]) IVD[k]=await fetch(`data/racs/iparv_${k}.json`).then(r=>r.json()); return IVD[k]; }
function ivHell(c,S){ let t=0; for(const k in c) t+=c[k]; const v=new Float64Array(S); if(t>0) for(const k in c) v[+k]=Math.sqrt(c[k]/t); return [v,t]; }
function ivTip(v,H){ let bi=0,bd=1e9; H.kozeppont.forEach((c,i)=>{ let d=0; for(let j=0;j<c.length;j++){ const x=c[j]-v[j]; d+=x*x; } if(d<bd){bd=d;bi=i;} }); return H.tipusok[bi]; }
function ivSzamol(H){
  const [A,B]=IVPAR, S=H.agazatok.length, MIN=IVMIN(); const NA=H.varos[A].reduce((a,b)=>a+b,0), NB=H.varos[B].reduce((a,b)=>a+b,0);
  const feat=[];
  H.features.forEach(f=>{ const c=f.properties.c, ca=c[A]||{}, cb=c[B]||{}; const [va,na]=ivHell(ca,S), [vb,nb]=ivHell(cb,S); if(Math.max(na,nb)<MIN) return;
    const p={id:f.properties.id,nev:f.properties.nev,ker:f.properties.ker,na,nb};
    p.ds=Math.log2(((nb+0.5)/NB)/((na+0.5)/NA));
    if(na>=MIN&&nb>=MIN){ let h=0; for(let j=0;j<S;j++){ const x=va[j]-vb[j]; h+=x*x; } p.hd=Math.sqrt(h/2);
      p.ta=ivTip(va,H); p.tb=ivTip(vb,H); p.tvc=p.ta===p.tb?'#d9d4c7':TIPUS[p.tb-1].szin;
      p.da=100*((cb[IVAG]||0)/nb-(ca[IVAG]||0)/na); }
    feat.push({type:'Feature',id:feat.length,properties:p,geometry:f.geometry}); });
  return {type:'FeatureCollection',features:feat};
}
function ivLayer(){
  if(map.getSource('ivs')) return;
  map.addSource('ivs',{type:'geojson',data:{type:'FeatureCollection',features:[]}});
  map.addLayer({id:'ivs',type:'fill',source:'ivs',filter:POLY_SZ,paint:{'fill-color':'#ccc','fill-opacity':.9}},'ker');
  map.addLayer({id:'ivs-line',type:'line',source:'ivs',filter:POLY_SZ,paint:{'line-color':'#fff','line-width':.8}},'ker');
  map.addLayer({id:'ivs-u',type:'line',source:'ivs',filter:VONAL_SZ,layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':'#ccc','line-width':['interpolate',['linear'],['zoom'],11,1.6,16,6],'line-opacity':.95}},'ker');
  ['ivs','ivs-u'].forEach(L=>{ map.on('mousemove',L,()=>{ map.getCanvas().style.cursor='pointer'; }); map.on('mouseleave',L,()=>{ map.getCanvas().style.cursor=''; }); map.on('click',L,e=>{ if(VIEW==='valtozasok'&&VCFORR==='sz') ivInfo(e.features[0].properties); }); });
}
function ivPaint(){
  const H=IVD[String(IVAGG)]; if(!H||!map.getSource('ivs')) return;
  IVFC=ivSzamol(H); map.getSource('ivs').setData(IVFC);
  const [A,B]=IVPAR, hu=x=>String(x).replace('.',','); let e, leg;
  const kat=(st,pal,fmt,szo)=>pal.map((c,i)=>`<div class="chk"><span class="sw" style="background:${c}"></span>${szo&&szo[i]?`<span style="min-width:118px;display:inline-block">${szo[i]}</span>`:''}<span class="muted">${i==0?'< '+fmt(st[0]):i==pal.length-1?'≥ '+fmt(st[i-1]):fmt(st[i-1])+' – '+fmt(st[i])}</span></div>`).join('');
  const lep=(k,st,pal)=>{ const x=['step',['coalesce',['get',k],-1e9],'rgba(0,0,0,0)',-1e8,pal[0]]; st.forEach((t,i)=>x.push(t,pal[i+1])); return x; };
  if(IVMUT==='tv'){ e=['coalesce',['get','tvc'],'rgba(0,0,0,0)']; leg=`<div class="chk"><span class="sw" style="background:#d9d4c7"></span>változatlan típus</div>`+TIPORD.map(i=>`<div class="chk"><span class="sw" style="background:${TIPUS[i].szin}"></span>${B}-ben: ${i+1}. ${TIPUS[i].nev}</div>`).join(''); }
  else if(IVMUT==='hd'){ const st=[0.15,0.2,0.25,0.3,0.4,0.5]; e=lep('hd',st,SEQ); leg=kat(st,SEQ,x=>hu(x.toFixed(2)),['alig változott','','','','','','erősen átalakult']); }
  else if(IVMUT==='ds'){ const st=[-1.5,-0.75,-0.25,0.25,0.75,1.5]; e=lep('ds',st,DIV); leg=kat(st,DIV,x=>hu((x>0?'×':'÷')+Math.pow(2,Math.abs(x)).toFixed(1)),['erősen csökkent','csökkent','kissé csökkent','nagyjából változatlan','kissé nőtt','nőtt','erősen nőtt']); }
  else { const st=[-15,-7,-2,2,7,15]; e=lep('da',st,DIV); leg=kat(st,DIV,x=>(x>0?'+':'')+hu(x)+' %-pont'); }
  map.setPaintProperty('ivs','fill-color',e); map.setPaintProperty('ivs-u','line-color',e);
  const l=document.getElementById('mleg'); l.style.display='block';
  l.innerHTML=`<b>${IVMUT==='da'?`„${tA(H.agazatok[IVAG])}” aránya: változás`:IVMUTN[IVMUT]}</b><div class="muted" style="margin:2px 0 4px">${A} → ${B} · ${IVAGG==='utca'?'utcák':IVAGG+' m-es cellák'} · szaknévsorok</div>`+leg+
    `<div class="chk"><span class="sw" style="background:transparent;border:1px dashed #b9b2a5"></span>${IVMUT==='ds'?`kevesebb mint ${IVMIN()} tétel mindkét évben`:`kevesebb mint ${IVMIN()} tétel valamelyik évben`}</div>`;
}
function ivInfo(p){
  const H=IVD[String(IVAGG)]; const f=H.features.find(x=>x.properties.id===+p.id); if(!f) return; const [A,B]=IVPAR, c=f.properties.c, ca=c[A]||{}, cb=c[B]||{}, na=+p.na, nb=+p.nb;
  const ag=H.agazatok.map((s,i)=>({s,i,a:na?100*(ca[i]||0)/na:0,b:nb?100*(cb[i]||0)/nb:0})).sort((x,y)=>Math.max(y.a,y.b)-Math.max(x.a,x.b)).slice(0,8);
  const ev=H.evek; const n=e=>{ let t=0; const x=c[e]||{}; for(const k in x) t+=x[k]; return t; };
  openWin(IVAGG==='utca'?`${p.nev}${p.ker&&p.ker!=='null'?' ('+p.ker+'.)':''}`:`${IVAGG} m-es cella`,`${A}: ${na} tétel · ${B}: ${nb} tétel`+(p.ta&&p.ta!=='null'?` · típus ${p.ta}. → ${p.tb}.`:''),
    `<h4>Ágazati arányok (${A} → ${B})</h4><table class="vt"><tr><th></th><th>${A}</th><th>${B}</th><th>változás</th></tr>`+ag.map(o=>`<tr><td>${esc(tA(o.s))}</td><td>${o.a.toFixed(0)}%</td><td>${o.b.toFixed(0)}%</td><td>${(o.b-o.a>0?'+':'')+(o.b-o.a).toFixed(0)}</td></tr>`).join('')+`</table>`+
    `<h4>Tételek évenként</h4><table class="vt"><tr>${ev.map(e=>`<th>${e}</th>`).join('')}</tr><tr>${ev.map(e=>`<td>${n(e)}</td>`).join('')}</tr></table>`+
    (p.ta&&p.ta!=='null'?`<p class="muted">Típus ${A}-ben: ${p.ta}. ${TIPUS[p.ta-1].nev}; ${B}-ben: ${p.tb}. ${TIPUS[p.tb-1].nev}.</p>`:'')+
    `<p class="muted">Tételek: a betűrendes névsorhoz kapcsolt, térképre tett szaknévsori tételek; a típus a legközelebbi 1929-es típusprofil.</p>`);
  document.getElementById('win').style.right='calc(var(--rw) + 16px)';
}
async function viewValtSz(){
  base(true); setVis(['pts','pts-glow','pts-hl','utca-hit','utca-hl','utca-hl-glow','utca-sel','utca-base','cell','cell-line','cell-shadow'],false);
  if(map.getLayer('vc')) setVis(['vc','vc-line'],false);
  const H=await ivLoad(); if(VIEW!=='valtozasok'||VCFORR!=='sz') return; ivLayer(); setVis(['ivs','ivs-line','ivs-u'],true);
  const evek=H.evek; if(!evek.includes(IVPAR[0])||!evek.includes(IVPAR[1])||IVPAR[0]>=IVPAR[1]) IVPAR=[1929,1936];
  const opt=(sel,ki)=>evek.map(e=>`<option value="${e}" ${e===sel?'selected':''} ${ki(e)?'disabled':''}>${e}</option>`).join('');
  document.getElementById('ctrl').innerHTML=vcForrHtml()+`<div class="sect"><h3>Egység</h3><div class="racs">${[100,200,500].map(m=>`<button data-ivm="${m}" class="${IVAGG===m?'on':''}">${m} m</button>`).join('')}<button data-ivm="utca" class="${IVAGG==='utca'?'on':''}">utca</button></div><p class="muted" style="margin:6px 0 0">Legalább ${IVMIN()} tétel ${IVAGG==='utca'?'utcánként (az 1929-es utcahálózaton)':'cellánként'} mindkét évben; a súlyváltozásnál legalább az egyikben.</p></div>
    <div class="sect"><h3>Összevetett évek</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
     <label class="muted" style="font-size:11.5px">Alsó<select id="iva" style="width:100%;margin-top:2px">${opt(IVPAR[0],e=>e>=IVPAR[1])}</select></label>
     <label class="muted" style="font-size:11.5px">Felső<select id="ivb" style="width:100%;margin-top:2px">${opt(IVPAR[1],e=>e<=IVPAR[0])}</select></label></div>
     <p class="muted" style="margin:6px 0 0">Bármely két szaknévsoros év összevethető.</p></div>
    <div class="sect"><h3>Mutató</h3>${['tv','hd','ds','da'].map(k=>`<label class="chk"><input type="radio" name="ivmut" value="${k}" ${k===IVMUT?'checked':''}> ${IVMUTN[k]}</label>`).join('')}
     <select id="ivag" style="margin:2px 0 6px 24px;width:calc(100% - 24px)" ${IVMUT==='da'?'':'disabled'}>${H.agazatok.map((a,i)=>`<option value="${i}" ${i===IVAG?'selected':''}>${esc(tA(a))}</option>`).join('')}</select>
     <p class="muted">Kattints egy cellára vagy utcára: a két év ágazati arányai és az évenkénti tételszám.</p></div>`;
  vcForrBind();
  document.querySelectorAll('#ctrl [data-ivm]').forEach(b=>b.onclick=()=>{ IVAGG=b.dataset.ivm==='utca'?'utca':+b.dataset.ivm; viewValtSz(); });
  document.getElementById('iva').onchange=e=>{ IVPAR=[+e.target.value,IVPAR[1]]; viewValtSz(); };
  document.getElementById('ivb').onchange=e=>{ IVPAR=[IVPAR[0],+e.target.value]; viewValtSz(); };
  document.querySelectorAll('input[name=ivmut]').forEach(i=>i.onchange=()=>{ IVMUT=i.value; viewValtSz(); });
  document.getElementById('ivag').onchange=e=>{ IVAG=+e.target.value; ivPaint(); };
  ivPaint();
  const [A,B]=IVPAR, NA=H.varos[A], NB=H.varos[B], ta=NA.reduce((a,b)=>a+b,0), tb=NB.reduce((a,b)=>a+b,0);
  const nv=IVFC.features.filter(f=>f.properties.ta!=null), vt=nv.filter(f=>f.properties.ta!==f.properties.tb).length;
  const sor=H.agazatok.map((a,i)=>({a,x:100*NA[i]/ta,y:100*NB[i]/tb})).sort((p,q)=>Math.abs(q.y-q.x)-Math.abs(p.y-p.x)).slice(0,6);
  const r=document.getElementById('res'); r.style.display='block';
  r.innerHTML=`<h2>Ipar: változások ${A} → ${B} <span class="evbadge">${A}, ${B}</span></h2>`+
   idosikBlokk(`Szaknévsorok ${A} → ${B}`,[`${A}: ${ta.toLocaleString('hu-HU')}, ${B}: ${tb.toLocaleString('hu-HU')} térképre tett, ágazatba sorolt szaknévsori tétel.`,'Mindkét évben ugyanaz az alap: a betűrendes névsorhoz kapcsolt szaknévsori tételek (1929-ben is), ezért az 1929-es érték itt eltérhet az Ipartopográfia fül 1929-es, teljes táblán alapuló típustérképétől.'])+
   `<h4>Mit mutat a térkép?</h4><ul>
    <li><b>Övezettípus-váltás</b>: mindkét évben a legközelebbi 1929-es típusprofilhoz soroljuk a cellát; szürke, ha a típus nem változott, különben a ${B}-es típus színe.</li>
    <li><b>Az ágazati profil változása</b>: a két év ágazati összetételének Hellinger-távolsága (0 = azonos, 1 = semmi közös). Kis tételszámnál a véletlen ingadozás is növeli.</li>
    <li><b>A cella súlya</b>: a cella részesedése a város szaknévsori tételeiből, ${B} és ${A} hányadosa. A városi tételszám évenként eltér, ezért nem a darabszámot hasonlítjuk össze.</li>
    <li><b>Egy ágazat aránya</b>: a kiválasztott ágazat aránya a cellában, ${B} mínusz ${A}, százalékpontban.</li></ul>
   <h4>Városi összesítés</h4><p>${nv.length} összevethető ${IVAGG==='utca'?'utcából':'cellából'} ${vt} (${nv.length?Math.round(100*vt/nv.length):0}%) típust váltott.</p>
   <p class="muted">A legnagyobb városi arányváltozások (ágazat, ${A} → ${B}):</p><table class="vt"><tr><th></th><th>${A}</th><th>${B}</th></tr>${sor.map(o=>`<tr><td>${esc(tA(o.a))}</td><td>${o.x.toFixed(1)}%</td><td>${o.y.toFixed(1)}%</td></tr>`).join('')}</table>
   <h4>Korlátok</h4><ul><li>Az 1936 utáni szaknévsorok saját OCR-rel készültek, sok elveszett rovatcímmel; az ágazati arányok ezért a háború utáni években bizonytalanabbak.</li>
    <li>A típusváltás a típushatárok instabilitását is örökli (lásd az Ipartopográfia fül kritikai szakaszát); a folytonos mutatók (profilváltozás, ágazati arány) ezért megbízhatóbbak.</li>
    <li>A telefonkönyvek teljes előfizetői körének összevetése (1906–1950) a bal oldali „telefonkönyvek” gombbal érhető el.</li></ul>
   <p class="muted">Letöltés: <a href="data/racs/iparv_${IVAGG}.json" download>a ${IVAGG==='utca'?'utcák':IVAGG+' m-es cellák'} évenkénti ágazati tételszámai (GeoJSON, minden szaknévsoros év)</a>.</p>`;
  map.getContainer().style.right='var(--rw)'; map.resize(); rszUpd(); alapMutat(true);
}
async function viewValt(){
  if(VCFORR==='sz') return viewValtSz();
  if(map.getLayer('ivs')) setVis(['ivs','ivs-line','ivs-u'],false);"""
r("async function viewValt(){", IVS.lstrip('\n'))
r("document.getElementById('ctrl').innerHTML=aggHtml+`<div class=\"sect\"><h3>Összevetett időhatárok</h3>", "document.getElementById('ctrl').innerHTML=vcForrHtml()+aggHtml+`<div class=\"sect\"><h3>Összevetett időhatárok</h3>")
r("    racsBind(()=>{ VCAGG='racs'; try{ localStorage.setItem('hb-vcagg','racs'); }catch(e){} viewValt(); });", "    vcForrBind(); racsBind(()=>{ VCAGG='racs'; try{ localStorage.setItem('hb-vcagg','racs'); }catch(e){} viewValt(); });")
r("  setVis(['ipu','ipu-hl','uj','uj-hl','c41','dbs'],false); alapMutat(false);", "  setVis(['ipu','ipu-hl','uj','uj-hl','c41','dbs','ivs','ivs-line','ivs-u'],false); alapMutat(false);")
r('<small>két kötet összevetése</small>', '<small>bármely két év összevetése</small>')

# ---------- (2) CÉGEK: tetszőleges évpár ----------
r("async function cegRacs(fajl){", """const CEGP={}; const CEGEVEK=[1906,1917,1921,1929,1936,1941,1945,1946,1947,1948,1949,1950];
async function cegPar(a,b){ const k=`cegp:${a}_${b}_${RACS}`; if(H42R===k) return;
  if(!CEGP[RACS]) CEGP[RACS]=await fetch(`data/racs/cegp_${RACS}.json`).then(r=>r.json());
  const P=CEGP[RACS], V=P.varos, feat=[];
  P.features.forEach(f=>{ const p=f.properties, t=p.t||{}, q={};
    ['j','s'].forEach((kor,ki)=>{ const na=(p[kor]||{})[a]||0, nb=(p[kor]||{})[b]||0, ta=t[a]||0, tb=t[b]||0, va=V[a+kor], vb=V[b+kor];
      if(ta>=10&&tb>=10&&va&&vb&&(na||nb)) q[kor+'dlq']=Math.round(100*(nb/tb/vb-na/ta/va))/100;
      const g=(p.g||{})[`${a}_${b}`]; if(g&&g[ki]>=0){ q[kor+'mg']=Math.round(1000*g[ki]/na)/10; q[kor+'mgn']=na; }
      q[kor+'na']=na; q[kor+'nb']=nb; });
    if(['jdlq','sdlq','jmg','smg'].some(x=>x in q)) feat.push({type:'Feature',id:feat.length,properties:Object.assign(q,{id:feat.length,m:RACS}),geometry:f.geometry}); });
  H42={type:'FeatureCollection',features:feat}; H42R=k; if(map.getSource('h42')) map.getSource('h42').setData(H42); }
async function cegRacs(fajl){""")
r("""  const [a,b]=CEGPAR.split('→'); const szakok=CEGSZAK.includes(a)&&CEGSZAK.includes(b)&&a!=='1941'&&b!=='1941'; if(CEGKOR==='s'&&!szakok) CEGKOR='j';
  await cegRacs(`cegv${a}_${b}_${RACS}.json`);""", """  const [a,b]=CEGPAR.split('→'); const szakok=CEGSZAK.includes(a)&&CEGSZAK.includes(b)&&a!=='1941'&&b!=='1941'; if(CEGKOR==='s'&&!szakok) CEGKOR='j';
  await cegPar(a,b);""")
r("""  document.getElementById('ctrl').innerHTML=cegKorHtml(k=>k==='j'||szakok)+racsHtml('A változás legalább 10 előfizetős cellában (mindkét évben); az újra megtalált arány legalább 5 cégből.')+""",
  """  const _o=(sel,ki)=>CEGEVEK.map(e=>`<option value="${e}" ${String(e)===sel?'selected':''} ${ki(e)?'disabled':''}>${e}</option>`).join('');
  const _nincsAlap=[a,b].filter(e=>e==='1921'||e==='1941'); if(_nincsAlap.length&&CEGVA==='dlq') CEGVA='mg';
  document.getElementById('ctrl').innerHTML=`<div class="sect"><h3>Összevetett évek</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
     <label class="muted" style="font-size:11.5px">Alsó<select id="cpa" style="width:100%;margin-top:2px">${_o(a,e=>e>=+b)}</select></label>
     <label class="muted" style="font-size:11.5px">Felső<select id="cpb" style="width:100%;margin-top:2px">${_o(b,e=>e<=+a)}</select></label></div>
     <p class="muted" style="margin:6px 0 0">Bármely két év összevethető (66 pár); a fenti évsáv a gyakori párokat és a közjegyzői okiratokat kínálja.${_nincsAlap.length?` ${_nincsAlap.join(' és ')}: nincs teljes előfizetői alap, ezért itt csak az újra megtalált cégek aránya számolható.`:''}</p></div>`+cegKorHtml(k=>k==='j'||szakok)+racsHtml('A változás legalább 10 előfizetős cellában (mindkét évben); az újra megtalált arány legalább 5 cégből.')+""")
r("""  cegKorBind(viewCegValt); racsBind(viewCegValt);
  h42Paint(M,CEGKOR+CEGVA,`${CEGKORNEV[CEGKOR]}, ${a} → ${b}`);""", """  cegKorBind(viewCegValt); racsBind(viewCegValt);
  document.getElementById('cpa').onchange=e=>{ CEGPAR=`${e.target.value}→${b}`; brandUpd(); viewCegValt(); };
  document.getElementById('cpb').onchange=e=>{ CEGPAR=`${a}→${e.target.value}`; brandUpd(); viewCegValt(); };
  h42Paint(M,CEGKOR+CEGVA,`${CEGKORNEV[CEGKOR]}, ${a} → ${b}`);""")
open(P, 'w', encoding='utf-8').write(s); print('ok')
# ---------- aktív-doboz: összevetett párok ----------
s = open(P, encoding='utf-8').read()
r("    :valt?(VCPAR?`<span class=\"k\">Összevetés</span>${VCPAR[0]} → ${VCPAR[1]}`:'')", "    :valt?(VCFORR==='sz'?`<span class=\"k\">Összevetés · szaknévsorok</span>${IVPAR[0]} → ${IVPAR[1]}`:VCPAR?`<span class=\"k\">Összevetés</span>${VCPAR[0]} → ${VCPAR[1]}`:'')")
r("tema==='cegek'?(VIEW==='cegek-valtozasok'?TEMA_EVEK.cegekv.find(y=>y.ev===CEGPAR)", "tema==='cegek'?(VIEW==='cegek-valtozasok'?(TEMA_EVEK.cegekv.find(y=>y.ev===CEGPAR)||{c:CEGPAR.replace('→',' → ')})")
r("  ivPaint();\n  const [A,B]=IVPAR, NA=", "  ivPaint(); brandUpd();\n  const [A,B]=IVPAR, NA=")
open(P, 'w', encoding='utf-8').write(s); print('ok2')
