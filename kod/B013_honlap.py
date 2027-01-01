"""B013 – Bűnös város fül: vádlott-társak kiemelése, telefon/háztulajdon/cégjegyző jelzők a felugró ablakban,
kerületi arány 1000 lakosra (1890–1927). Horgonyalapú foltozás, nyelvenként (hu, en, de, fr), nyilvános és belső változat.
Használat: python B013_honlap.py <honlap gyökér: a hallo-budapest és hallo-budapest_belso szülőmappája>
"""
import os, sys, json
ROOT = sys.argv[1]
T = {
 'hu': dict(ker='kerületi arány (1000 lakosra)', kerleg='Vádlott 1000 lakosra, kerületenként', kerforr='Népesség: 1910-es / 1920-as népszámlálás (I–X. kerület). A vádlottak a lakcímük kerülete szerint, a térképre nem tett címekkel együtt.',
            kernincs='Kerületi népességi adat ehhez az időszakhoz nincs (az 1930-as kerületrendezés utáni korabeli népességet még nem dolgoztuk fel).',
            tel='Telefon-előfizető ezen a címen', tul='Háztulajdonos (ugyanezen a címen)', hh='A háztartásban volt telefon (családtag nevén)', ceg='1920–1944 között cégjegyző',
            kt='Vádlott-társak kiemelése', ktn='térképezett vádlott-társ', ktnincs='Ebben az ügyben nincs más térképezett vádlott.', ktki='kiemelés törlése',
            jegyz='A jelzők név és azonos lakcím egyezésén alapulnak (telefonkönyvek 1906–1950, háztulajdonosi jegyzékek 1926–1942, közjegyzői cégjegyzési okiratok).',
            ev=' évi kötet'),
 'en': dict(ker='district rate (per 1,000 inhabitants)', kerleg='Defendants per 1,000 inhabitants, by district', kerforr='Population: 1910 / 1920 census (districts I–X). Defendants counted by the district of their address, including addresses not placed on the map.',
            kernincs='No district population data for this period yet (contemporary figures after the 1930 redistricting have not been processed).',
            tel='Telephone subscriber at this address', tul='House owner (same address)', hh='Telephone in the household (under a family member’s name)', ceg='Company signatory 1920–1944',
            kt='Highlight co-defendants', ktn='mapped co-defendant(s)', ktnincs='No other mapped defendant in this case.', ktki='clear highlight',
            jegyz='Flags are based on matching name and identical address (telephone directories 1906–1950, house-owner registers 1926–1942, notarial company-signature deeds).',
            ev=' directory'),
 'de': dict(ker='Bezirksrate (je 1.000 Einwohner)', kerleg='Angeklagte je 1.000 Einwohner, nach Bezirk', kerforr='Bevölkerung: Volkszählung 1910 / 1920 (Bezirke I–X). Angeklagte nach dem Bezirk ihrer Adresse, einschließlich nicht kartierter Adressen.',
            kernincs='Für diesen Zeitraum liegen noch keine Bezirksbevölkerungszahlen vor (die zeitgenössischen Zahlen nach der Neueinteilung von 1930 sind noch nicht erfasst).',
            tel='Telefonteilnehmer unter dieser Adresse', tul='Hausbesitzer (gleiche Adresse)', hh='Telefon im Haushalt (auf den Namen eines Familienmitglieds)', ceg='Firmenzeichner 1920–1944',
            kt='Mitangeklagte hervorheben', ktn='kartierte(r) Mitangeklagte(r)', ktnincs='In diesem Verfahren gibt es keine weiteren kartierten Angeklagten.', ktki='Hervorhebung aufheben',
            jegyz='Die Merkmale beruhen auf übereinstimmendem Namen und gleicher Adresse (Telefonbücher 1906–1950, Hausbesitzerverzeichnisse 1926–1942, notarielle Firmenzeichnungsurkunden).',
            ev=''),
 'fr': dict(ker='taux par arrondissement (pour 1 000 habitants)', kerleg='Prévenus pour 1 000 habitants, par arrondissement', kerforr='Population : recensements de 1910 / 1920 (arrondissements I–X). Prévenus comptés selon l’arrondissement de leur adresse, y compris les adresses non cartographiées.',
            kernincs='Pas encore de données de population par arrondissement pour cette période (les chiffres postérieurs au redécoupage de 1930 n’ont pas été traités).',
            tel='Abonné au téléphone à cette adresse', tul='Propriétaire de l’immeuble (même adresse)', hh='Téléphone dans le ménage (au nom d’un membre de la famille)', ceg='Signataire de société 1920–1944',
            kt='Mettre en évidence les coaccusés', ktn='coaccusé(s) cartographié(s)', ktnincs='Aucun autre prévenu cartographié dans cette affaire.', ktki='effacer la mise en évidence',
            jegyz='Ces indications reposent sur la concordance du nom et de l’adresse (annuaires téléphoniques 1906–1950, registres des propriétaires 1926–1942, actes notariés de signature sociale).',
            ev=''),
}
JS = r'''
let BVK=null, BVKER=null, BVKERG=null;
async function bvKiegLoad(){ try{ if(!BVK) BVK=await fetch(PREF+'data/bunos_kapcs.json').then(r=>r.json()); }catch(e){ BVK={}; }
  try{ if(!BVKER) BVKER=await fetch(PREF+'data/bunos_keruleti.json').then(r=>r.json()); if(!BVKERG) BVKERG=await fetch(PREF+'data/keruletek_1929_becsult.json').then(r=>r.json()); }catch(e){} }
function bvJelzo(p){ const n=BV.nev&&BV.nev[p[9]]; const d=n&&BVK&&BVK[p[7]]&&BVK[p[7]][n]; if(!d) return '';
  const L=[]; if(d[0]) L.push(`☎ ${BVT3.tel} (${d[0]}${BVT3.ev})`); if(d[1]) L.push(`⌂ ${BVT3.tul} (${d[1]})`); if(d[2]) L.push(`☎ ${BVT3.hh}`); if(d[3]) L.push(`▣ ${BVT3.ceg}: ${esc(d[3])}`);
  return `<div style="margin-top:4px;padding:4px 6px;background:#f3efe6;border-radius:4px;font-size:12px">${L.join('<br>')}<div class="k" style="font-size:10px;margin-top:2px">${BVT3.jegyz}</div></div>`; }
function bvKtTorol(){ if(map.getSource('bv-kt')) map.getSource('bv-kt').setData({type:'FeatureCollection',features:[]}); }
function bvKtGomb(p){ return `<div style="margin-top:3px"><a href="#" id="bvkt">${BVT3.kt}</a> <span id="bvktn" class="k" style="font-size:11px"></span></div>`; }
function bvKtKot(p){ const a=document.getElementById('bvkt'); if(!a) return; a.onclick=ev=>{ ev.preventDefault();
  const tars=BV.p.filter(q=>q[7]===p[7]&&q!==p); const o=document.getElementById('bvktn');
  if(!tars.length){ o.textContent=BVT3.ktnincs; return; }
  const F=tars.map(q=>({type:'Feature',geometry:{type:'LineString',coordinates:[[p[0],p[1]],[q[0],q[1]]]},properties:{}})).concat(tars.concat([p]).map(q=>({type:'Feature',geometry:{type:'Point',coordinates:[q[0],q[1]]},properties:{n:(BV.nev&&BV.nev[q[9]])||''}})));
  const fc={type:'FeatureCollection',features:F};
  if(!map.getSource('bv-kt')){ map.addSource('bv-kt',{type:'geojson',data:fc});
    map.addLayer({id:'bv-kt',type:'line',source:'bv-kt',filter:['==',['geometry-type'],'LineString'],paint:{'line-color':'#5c0a1a','line-width':2,'line-dasharray':[2,1.5]}});
    map.addLayer({id:'bv-kt-p',type:'circle',source:'bv-kt',filter:['==',['geometry-type'],'Point'],paint:{'circle-radius':7,'circle-color':'rgba(0,0,0,0)','circle-stroke-color':'#5c0a1a','circle-stroke-width':2.5}});
  } else map.getSource('bv-kt').setData(fc);
  setVis(['bv-kt','bv-kt-p'],true);
  const nevek=tars.map(q=>(BV.nev&&BV.nev[q[9]])||'').filter(x=>x);
  o.innerHTML=`${tars.length} ${BVT3.ktn}${nevek.length?': '+esc(nevek.slice(0,12).join(', '))+(nevek.length>12?'…':''):''} · <a href="#" id="bvktki">${BVT3.ktki}</a>`;
  document.getElementById('bvktki').onclick=e=>{ e.preventDefault(); bvKtTorol(); o.textContent=''; };
  const b=new maplibregl.LngLatBounds(); tars.concat([p]).forEach(q=>b.extend([q[0],q[1]])); map.fitBounds(b,{padding:120,maxZoom:16,duration:600}); }; }
function bvKerUpd(nev){ const on=BVMOD==='ker'; const sz=BVKER&&BVKER.szeletek[nev];
  if(on&&sz&&BVKERG){ const vals=Object.values(sz.ker).map(v=>v[2]); const mx=Math.max(...vals)||1;
    const fc={type:'FeatureCollection',features:BVKERG.features.map(f=>{ const k=f.properties.kerulet_1929, v=sz.ker[k]||[0,0,0]; return {type:'Feature',geometry:f.geometry,properties:{k,r:v[2],n:v[0],t:v[2]/mx}}; })};
    if(!map.getSource('bv-ker')){ map.addSource('bv-ker',{type:'geojson',data:fc});
      map.addLayer({id:'bv-ker',type:'fill',source:'bv-ker',paint:{'fill-color':['interpolate',['linear'],['get','t'],0,'#fff5eb',.35,'#fdbe85',.65,'#e6550d',1,'#7f2704'],'fill-opacity':.62}},'bv-heat');
      map.addLayer({id:'bv-ker-l',type:'line',source:'bv-ker',paint:{'line-color':'#7f2704','line-width':.8}},'bv-heat');
      map.on('click','bv-ker',e=>{ if(VIEW!=='bunos-varos'||BVMOD!=='ker') return; const q=e.features[0].properties;
        popup.setLngLat(e.lngLat).setHTML(`<div class="pp"><b>${q.k}.</b><div>${(+q.r).toLocaleString(BVT2.loc)} ‰ · ${(+q.n).toLocaleString(BVT2.loc)}</div></div>`).addTo(map); });
    } else map.getSource('bv-ker').setData(fc);
    setVis(['bv-ker','bv-ker-l'],true); setVis(['bv','bv-heat'],false);
    setTimeout(()=>{ const l=document.getElementById('mleg'); if(!l) return; const so=Object.entries(sz.ker).sort((a,b)=>b[1][2]-a[1][2]);
      l.innerHTML=`<b>${BVT3.kerleg}, ${nev}</b>`+so.map(([k,v])=>`<div class="bar"><span style="width:42px">${k}.</span><i style="width:${Math.round(150*v[2]/mx)}px;background:#e6550d"></i> ${v[2].toLocaleString(BVT2.loc)} <span class="muted">(${v[0].toLocaleString(BVT2.loc)})</span></div>`).join('')+`<div class="muted" style="margin-top:4px;max-width:330px">${BVT3.kerforr}</div>`; },0);
  } else { if(map.getLayer('bv-ker')) setVis(['bv-ker','bv-ker-l'],false);
    if(on){ setVis(['bv','bv-heat'],false); setTimeout(()=>{ const l=document.getElementById('mleg'); if(l) l.innerHTML=`<div class="muted" style="max-width:300px">${BVT3.kernincs}</div>`; },0); } } }
'''
EDITS = [
    ("let BVSZ='kat';", None),   # elé kerül a BVT3 és a JS
    ("if(map.getLayer('bv')) setVis(['bv','bv-heat'],false);",
     "if(map.getLayer('bv')) setVis(['bv','bv-heat'],false); if(map.getLayer('bv-ker')) setVis(['bv-ker','bv-ker-l'],false); if(map.getLayer('bv-kt')) setVis(['bv-kt','bv-kt-p'],false);"),
    ("setVis(['bv-heat'],BVMOD==='hok'); };", "setVis(['bv-heat'],BVMOD==='hok'); bvKerUpd(nev); };"),
    ('target="_blank" rel="noopener">${BVT.link}</a></div></div>`).addTo(map); });',
     'target="_blank" rel="noopener">${BVT.link}</a></div>${bvJelzo(p)}${bvKtGomb(p)}</div>`).addTo(map); bvKtKot(p); });'),
    ('${BVT.hok}</label><p class="muted">${BVT.ctrl_p}</p>',
     '${BVT.hok}</label><label class="chk"><input type="radio" name="bvm" value="ker" ${BVMOD===\'ker\'?\'checked\':\'\'}> ${BVT3.ker}</label><p class="muted">${BVT.ctrl_p}</p>'),
    ("i.onchange=()=>{ BVMOD=i.value; flt(); }", "i.onchange=()=>{ BVMOD=i.value; viewBunos(); }"),
    ("const D=await bvLoad(); if(VIEW!=='bunos-varos') return;", "const D=await bvLoad(); await bvKiegLoad(); if(VIEW!=='bunos-varos') return; bvKtTorol();"),
]
def patch(path, lang, pref):
    s = open(path, encoding='utf-8').read()
    if 'function bvJelzo' in s: print('már foltozva', path); return
    for a, b in EDITS:
        n = s.count(a)
        if n != 1: raise SystemExit(f'horgony {n}x: {a[:60]} – {path}')
    for a, b in EDITS[1:]: s = s.replace(a, b)
    s = s.replace("let BVSZ='kat';", f"const BVT3={json.dumps(T[lang], ensure_ascii=False)}; const PREF='{pref}';" + JS + "let BVSZ='kat';")
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)
for root in ('hallo-budapest', 'hallo-budapest_belso'):
    for lang in ('hu', 'en', 'de', 'fr'):
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        if os.path.exists(p): patch(p, lang, '' if lang == 'hu' else '../')
