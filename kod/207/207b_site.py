# 207b – a Háztulajdon és az Ingatlan-változások nézet „utca” egysége (rács mellett)
import re
P = '/home/claude/work/site/index.html'; s = open(P, encoding='utf-8').read()
def r(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (c, a[:90]); s = s.replace(a, b)

# 1) állapot + vezérlő
r("function racsHtml(megj){", """let HAZMOD='racs'; try{ if(localStorage.getItem('hb-hazmod')==='utca') HAZMOD='utca'; }catch(e){}
const HAZRK=()=>HAZMOD==='utca'?'utca':RACS;
const HAZEGYS=()=>HAZMOD==='utca'?'utcák':RACS+' m-es cellák';
const HAZUTCA_MEGJ='Utcánként: minden térképezett ház az 1929-es utcahálózat egy utcájához kerül (a 60 m-en belüli, azonos nevű utcához, ennek híján a 25 m-en belüli legközelebbihez). Ugyanazok a mutatók és küszöbök, mint a rácson; legalább 5 ingatlan utcánként. A vonal vastagsága az ingatlanok számával nő.';
const hazCim=p=>HAZMOD==='utca'?`${p.nev}${p.ker?' ('+p.ker+'.)':''}`:`${RACS} m-es cella`;
function hazRacsHtml(megj){ return `<div class="sect"><h3>Egység</h3><div class="racs">${RACSOK.map(m=>`<button data-racs="${m}" class="${HAZMOD==='racs'&&m===RACS?'on':''}">${m} m</button>`).join('')}<button data-hazu="1" class="${HAZMOD==='utca'?'on':''}">utca</button></div><p class="muted" style="margin:6px 0 0">${HAZMOD==='utca'?HAZUTCA_MEGJ:megj}</p></div>`; }
function hazRacsBind(ujra){ document.querySelectorAll('#ctrl [data-racs]').forEach(b=>b.onclick=()=>{ RACS=+b.dataset.racs; HAZMOD='racs'; try{ localStorage.setItem('hb-racs',RACS); localStorage.setItem('hb-hazmod','racs'); }catch(e){} ujra(); });
  const u=document.querySelector('#ctrl [data-hazu]'); if(u) u.onclick=()=>{ HAZMOD='utca'; try{ localStorage.setItem('hb-hazmod','utca'); }catch(e){} ujra(); }; }
const UTCA_VAST=['interpolate',['linear'],['zoom'],11,['interpolate',['linear'],['get','n'],5,1.4,80,4],16,['interpolate',['linear'],['get','n'],5,4,80,10]];
const POLY_SZ=['==',['geometry-type'],'Polygon'], VONAL_SZ=['!=',['geometry-type'],'Polygon'];
function racsHtml(megj){""")

# 2) a négy ingatlan-nézet vezérlője
for ny in ["racsHtml('Legalább 5 ingatlan cellánként.')", "racsHtml('Legalább 5 kapcsolt ingatlan cellánként.')",
           "racsHtml('Legalább 5 ingatlan cellánként; a váltási arány legalább 5 biztosan kapcsolt házból.')",
           "racsHtml('A változási mutatók legalább 5 kapcsolt házból.')"]:
    r(ny, 'haz' + ny[0].upper() + ny[1:])
r("racsBind(viewHaz);", "hazRacsBind(viewHaz);", 4)
r("racsBind(viewIngValt);", "hazRacsBind(viewIngValt);")
r("document.getElementById('ctrl').innerHTML=racsHtml(RACS<=100?", "document.getElementById('ctrl').innerHTML=hazRacsHtml(RACS<=100?")

# 3) adatbetöltés
r("async function h42Load(ev){ ev=ev||'42'; const k=ev+'_'+RACS;", "async function h42Load(ev){ ev=ev||'42'; const k=ev+'_'+HAZRK();")
r("if(HAZM!==RACS){ HAZ=await fetch(`data/racs/haz_${RACS}.json`).then(r=>r.json()); HAZM=RACS;", "if(HAZM!==HAZRK()){ HAZ=await fetch(`data/racs/haz_${HAZRK()}.json`).then(r=>r.json()); HAZM=HAZRK();")

# 4) rétegek: a kitöltés és a fehér körvonal csak a cellákra, új vonalréteg az utcákra; a kattintáskezelő közös
r("""  map.addLayer({id:'h42',type:'fill',source:'h42',paint:{'fill-color':'#ccc','fill-opacity':.9}},'ker');
  map.addLayer({id:'h42-line',type:'line',source:'h42',paint:{'line-color':'#fff','line-width':1}},'ker');
  map.on('mousemove','h42',()=>{ map.getCanvas().style.cursor='pointer'; }); map.on('mouseleave','h42',()=>{ map.getCanvas().style.cursor=''; });
  map.on('click','h42',e=>{""", """  map.addLayer({id:'h42',type:'fill',source:'h42',filter:POLY_SZ,paint:{'fill-color':'#ccc','fill-opacity':.9}},'ker');
  map.addLayer({id:'h42-line',type:'line',source:'h42',filter:POLY_SZ,paint:{'line-color':'#fff','line-width':1}},'ker');
  map.addLayer({id:'h42-u',type:'line',source:'h42',filter:VONAL_SZ,layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':'#ccc','line-width':UTCA_VAST,'line-opacity':.95}},'ker');
  ['h42','h42-u'].forEach(L=>{ map.on('mousemove',L,()=>{ map.getCanvas().style.cursor='pointer'; }); map.on('mouseleave',L,()=>{ map.getCanvas().style.cursor=''; }); });
  const h42Klikk=e=>{""")
r("""      `<p class="muted">Csak összesített adatok; legalább 5 ingatlan cellánként, a változási mutatók legalább 5 kapcsolt házból. Egyéni tulajdonosnevek nem jelennek meg.</p>`);
    document.getElementById('win').style.right='calc(var(--rw) + 16px)'; });
}""", """      `<p class="muted">Csak összesített adatok; legalább 5 ingatlan ${HAZMOD==='utca'?'utcánként':'cellánként'}, a változási mutatók legalább 5 kapcsolt házból. Egyéni tulajdonosnevek nem jelennek meg.</p>`);
    document.getElementById('win').style.right='calc(var(--rw) + 16px)'; };
  map.on('click','h42',h42Klikk); map.on('click','h42-u',h42Klikk);
}""")
# a felugrók címe: cella vagy utca (csak az ingatlan-ágakban)
r("if((VIEW==='haztulajdon'&&HAZEV==='1926')||(VIEW==='ingatlan-valtozasok'&&h42m==='v26')){ openWin(`${RACS} m-es cella`,", "if((VIEW==='haztulajdon'&&HAZEV==='1926')||(VIEW==='ingatlan-valtozasok'&&h42m==='v26')){ openWin(hazCim(p),")
r("if((VIEW==='haztulajdon'&&HAZEV==='1931')||(VIEW==='ingatlan-valtozasok'&&h42m==='v31')){ openWin(`${RACS} m-es cella`,", "if((VIEW==='haztulajdon'&&HAZEV==='1931')||(VIEW==='ingatlan-valtozasok'&&h42m==='v31')){ openWin(hazCim(p),")
r("    openWin(`${RACS} m-es cella`,`${p.n} ingatlan 1942-ben", "    openWin(hazCim(p),`${p.n} ingatlan 1942-ben")
s = s.replace("legalább 5 ingatlan cellánként. Egyéni tulajdonosnevek nem jelennek meg.</p>`); document.getElementById('win').style.right='calc(var(--rw) + 16px)'; return; }",
              "legalább 5 ingatlan ${HAZMOD==='utca'?'utcánként':'cellánként'}. Egyéni tulajdonosnevek nem jelennek meg.</p>`); document.getElementById('win').style.right='calc(var(--rw) + 16px)'; return; }")

# 5) festés: kitöltés + vonal, jelmagyarázat egysége
r("""  map.setPaintProperty('h42','fill-color',e);
  const l=document.getElementById('mleg'); l.style.display='block';
  l.innerHTML=`<b>${m.nev}</b><div class="muted" style="margin-bottom:3px">${RACS} m-es cellák · ${cim}</div>`""",
  """  map.setPaintProperty('h42','fill-color',e); map.setPaintProperty('h42-u','line-color',e);
  const l=document.getElementById('mleg'); l.style.display='block';
  l.innerHTML=`<b>${m.nev}</b><div class="muted" style="margin-bottom:3px">${HAZEGYS()} · ${cim}</div>`""")
r("setVis(['h42','h42-line'],true);", "setVis(['h42','h42-line','h42-u'],true);", 7)

# 6) 1933-as réteg
r("""    map.addLayer({id:'haz',type:'fill',source:'haz',paint:{'fill-color':'#ccc','fill-opacity':['case',['boolean',['feature-state','hover'],false],1,.9]}},'ker');
    map.addLayer({id:'haz-line',type:'line',source:'haz',paint:{'line-color':'#fff','line-width':1}},'ker');""",
  """    map.addLayer({id:'haz',type:'fill',source:'haz',filter:POLY_SZ,paint:{'fill-color':'#ccc','fill-opacity':['case',['boolean',['feature-state','hover'],false],1,.9]}},'ker');
    map.addLayer({id:'haz-line',type:'line',source:'haz',filter:POLY_SZ,paint:{'line-color':'#fff','line-width':1}},'ker');
    map.addLayer({id:'haz-u',type:'line',source:'haz',filter:VONAL_SZ,layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':'#ccc','line-width':UTCA_VAST,'line-opacity':['case',['boolean',['feature-state','hover'],false],1,.92]}},'ker');""")
r("""    map.on('mousemove','haz',e=>{ if(hv!==null) map.setFeatureState({source:'haz',id:hv},{hover:false}); hv=e.features[0].id; map.setFeatureState({source:'haz',id:hv},{hover:true}); map.getCanvas().style.cursor='pointer';});
    map.on('mouseleave','haz',()=>{ if(hv!==null) map.setFeatureState({source:'haz',id:hv},{hover:false}); hv=null; map.getCanvas().style.cursor='';});
    map.on('click','haz',e=>{""", """    ['haz','haz-u'].forEach(L=>{ map.on('mousemove',L,e=>{ if(hv!==null) map.setFeatureState({source:'haz',id:hv},{hover:false}); hv=e.features[0].id; map.setFeatureState({source:'haz',id:hv},{hover:true}); map.getCanvas().style.cursor='pointer';});
    map.on('mouseleave',L,()=>{ if(hv!==null) map.setFeatureState({source:'haz',id:hv},{hover:false}); hv=null; map.getCanvas().style.cursor='';}); });
    const hazKlikk=e=>{""")
r("""      openWin(`${RACS} m-es cella`, `${p.n} ingatlan · Budapesti ingatlanok címtára 1933`,""", """      openWin(hazCim(p), `${p.n} ingatlan · Budapesti ingatlanok címtára 1933`,""")
r("""       `<p class="muted">Csak összesített adatok; legalább 5 ingatlan cellánként. Egyéni tulajdonosnevek nem jelennek meg.</p>`+aiBtn());
      aiSetSel('haz',`háztulajdon-cella #${p.id}`,aiHazCella(+p.id),`Háztulajdon 1933, ${RACS} m-es cella #${p.id}`);
      document.getElementById('win').style.right='calc(var(--rw) + 16px)';});""",
  """       `<p class="muted">Csak összesített adatok; legalább 5 ingatlan ${HAZMOD==='utca'?'utcánként':'cellánként'}. Egyéni tulajdonosnevek nem jelennek meg.</p>`+(HAZMOD==='utca'?'':aiBtn()));
      if(HAZMOD!=='utca') aiSetSel('haz',`háztulajdon-cella #${p.id}`,aiHazCella(+p.id),`Háztulajdon 1933, ${RACS} m-es cella #${p.id}`);
      document.getElementById('win').style.right='calc(var(--rw) + 16px)';};
    map.on('click','haz',hazKlikk); map.on('click','haz-u',hazKlikk);""")
r("  setVis(['haz','haz-line'],true);", "  setVis(['haz','haz-line','haz-u'],true);")
r("  map.setPaintProperty('haz','fill-color',e);", "  map.setPaintProperty('haz','fill-color',e); if(map.getLayer('haz-u')) map.setPaintProperty('haz-u','line-color',e);")
r("""<div class="muted" style="margin-bottom:3px">500 m-es cellák · Budapesti ingatlanok címtára, 1933</div>""", """<div class="muted" style="margin-bottom:3px">${HAZEGYS()} · Budapesti ingatlanok címtára, 1933</div>""")
open(P, 'w', encoding='utf-8').write(s); print('ok')
