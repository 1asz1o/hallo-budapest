import sys
L=sys.argv[1]; pre='' if L=='hu' else '../'
TX={'hu':dict(h='Peremvárosok, 1931',lbl='Újpest, Rákospalota, Pesterzsébet és Kispest iparosai, kereskedői és tisztségviselői a vármegyei címtárból (1931)',m='Más forrás, mint a telefonkönyv: nem idősík; minden kötetnél látszik, és a kereső is megtalálja (narancs pontok). 10 016 tétel, ebből 7 651 van térképen.',rov='Rovat',cim='Cím',ag='Ágazat',src='Forrás: a vármegyei címtár peremvárosi kötete (Budapest, 1931)',pg='oldal',pont=['házszám pontosságú hely','közeli házszám','utcaszintű hely','nincs térképen (átnevezett utca)'],tag='peremváros 1931'),
'en':dict(h='Suburbs, 1931',lbl='Craftsmen, traders and officials of Újpest, Rákospalota, Pesterzsébet and Kispest from the county directory (1931)',m='A different source from the phone book: not a time slice; shown with every volume and found by the search (orange points). 10,016 entries, 7,651 of them mapped.',rov='Heading',cim='Address',ag='Sector',src='Source: suburbs volume of the county directory (Budapest, 1931)',pg='page',pont=['located by house number','nearby house number','located at street level','not mapped (renamed street)'],tag='suburb 1931'),
'fr':dict(h='Banlieues, 1931',lbl='Artisans, commerçants et responsables d’Újpest, Rákospalota, Pesterzsébet et Kispest d’après l’annuaire du comitat (1931)',m='Une autre source que l’annuaire téléphonique : pas une tranche temporelle ; affichée avec chaque volume et trouvée par la recherche (points orange). 10 016 entrées, dont 7 651 cartographiées.',rov='Rubrique',cim='Adresse',ag='Secteur',src='Source : volume « banlieues » de l’annuaire du comitat (Budapest, 1931)',pg='page',pont=['localisé au numéro','numéro voisin','localisé à la rue','non cartographié (rue rebaptisée)'],tag='banlieue 1931'),
'de':dict(h='Vororte, 1931',lbl='Handwerker, Händler und Amtsträger von Újpest, Rákospalota, Pesterzsébet und Kispest aus dem Komitatsadressbuch (1931)',m='Eine andere Quelle als das Telefonbuch: keine Zeitschicht; wird bei jedem Band angezeigt und von der Suche gefunden (orange Punkte). 10 016 Einträge, davon 7 651 kartiert.',rov='Rubrik',cim='Adresse',ag='Branche',src='Quelle: Vorortband des Komitatsadressbuchs (Budapest, 1931)',pg='Seite',pont=['nach Hausnummer verortet','benachbarte Hausnummer','auf Straßenebene verortet','nicht kartiert (umbenannte Straße)'],tag='Vorort 1931')}[L]
p='/home/claude/fs/site/'+('index.html' if L=='hu' else L+'/index.html'); s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(L,c,a[:80]); s=s.replace(a,b)
r("let PERM=null, permOn=false;","let PERM=null, permOn=false; let PC=null, PCIDX=null, pcOn=true; try{ pcOn=localStorage.getItem('hb-pc')!=='0'; }catch(e){}")
js='''
async function pcLoad(){
  if(PC) return; PC=await fetch('%sdata/peremvarosok_1931_cimtar.json').then(r=>r.json());
  const fc={type:'FeatureCollection',features:PC.tetelek.map((t,i)=>t[0]==null?null:{type:'Feature',geometry:{type:'Point',coordinates:[t[0],t[1]]},properties:{i}}).filter(Boolean)};
  map.addSource('perp',{type:'geojson',data:fc});
  map.addLayer({id:'perp',type:'circle',source:'perp',layout:{visibility:'none'},paint:{'circle-radius':['interpolate',['linear'],['zoom'],11,1.4,14,3,17,6],'circle-color':'#ff9f43','circle-opacity':.9,'circle-stroke-color':'#3a2a12','circle-stroke-width':.6}});
  map.on('click','perp',e=>{ if(VIEW!=='varos') return; e.originalEvent._done=1; pcShow(+e.features[0].properties.i,false); });
  map.on('mouseenter','perp',()=>{ map.getCanvas().style.cursor='pointer'; }); map.on('mouseleave','perp',()=>{ map.getCanvas().style.cursor=''; });
}
function pcShow(i,fly){ const t=PC.tetelek[i]; if(!t) return; const PT=%s;
  const html=`<div class="pp"><b>${esc(t[2])}</b><div><span class="k">%s:</span> ${esc(t[3]||'—')}</div><div><span class="k">%s:</span> ${esc(t[4])}${t[8]?` · ma: ${esc(t[8])}`:''}</div><div><span class="k">%s:</span> ${esc(t[5]>=0?tA(PC.agazatok[t[5]]):'—')}</div><div class="k" style="font-size:11px">${PT[t[6]]} · %s, ${t[7]}. %s · <a href="https://library.hungaricana.hu/hu/view/FszekCimNevTarak_16_037_14/?pg=${t[7]-1}" target="_blank" rel="noopener">Hungaricana</a></div></div>`;
  if(t[0]!=null){ popup.setLngLat([t[0],t[1]]).setHTML(html).addTo(map); if(fly) map.flyTo({center:[t[0],t[1]],zoom:Math.max(map.getZoom(),16),speed:1.4}); }
  else { const c=map.getCenter(); popup.setLngLat([c.lng,c.lat]).setHTML(html).addTo(map); } }
'''%(pre,repr(TX['pont']).replace("'",'"'),TX['rov'],TX['cim'],TX['ag'],TX['src'],TX['pg'])
r("async function permLoad(){", js+"async function permLoad(){")
# base hide
r("setVis(['ipu','ipu-hl','uj','uj-hl','c41','perem',","setVis(['ipu','ipu-hl','uj','uj-hl','c41','perem','perp',")
# ctrl section in viewVaros (after Színezés section)
a='<div class="sect"><h3>Ágazatcsoportok</h3>' if L=='hu' else None
i=s.index('function viewVaros'); j=s.index('<div class="sect"><h3>',s.index('name="szm"',i)); 
sect=f'<div class="sect"><h3>{TX["h"]}</h3><label class="chk"><input type="checkbox" id="pcchk" ${{pcOn?\'checked\':\'\'}}><span class="dot" style="background:#ff9f43;color:#ff9f43"></span>{TX["lbl"]}</label><p class="muted">{TX["m"]}</p></div>\n   '
s=s[:j]+sect+s[j:]
# load & bind at end of viewVaros (before varosLeg(); applyFilter(); })
k=s.index('  varosLeg();\n  applyFilter();\n}',i)
s=s[:k]+"  pcLoad().then(()=>{ if(VIEW!=='varos') return; setVis(['perp'],pcOn); }); { const pc=document.getElementById('pcchk'); if(pc) pc.onchange=()=>{ pcOn=pc.checked; try{ localStorage.setItem('hb-pc',pcOn?'1':'0'); }catch(e){} setVis(['perp'],pcOn); const q=document.getElementById('q'); if(q&&q.value) search(q.value); }; }\n"+s[k:]
# hits click
r("document.getElementById('hits').onclick=e=>{const d=e.target.closest('[data-i]'); if(d) showEntry(+d.dataset.i,true);};","document.getElementById('hits').onclick=e=>{const p=e.target.closest('[data-p]'); if(p){ pcShow(+p.dataset.p,true); return; } const d=e.target.closest('[data-i]'); if(d) showEntry(+d.dataset.i,true);};")
# search: append PC hits
old="  box.innerHTML=out.length?out.map(i=>{"
r(old,"""  let ph=''; if(PC&&pcOn){ if(!PCIDX) PCIDX=PC.tetelek.map(t=>fold(t[2]+' | '+t[3]+' | '+t[4]+' | '+(t[8]||''))+' |'); const po=[]; for(let i=0;i<PCIDX.length&&po.length<30;i++) if(re?re.test(PCIDX[i]):PCIDX[i].includes(q)) po.push(i); ph=po.map(i=>{const t=PC.tetelek[i]; return `<div data-p="${i}">${esc(t[2])}<small>${esc(t[4])} · ${esc(t[3]||'')} · <span style="color:#ff9f43">"""+TX['tag']+"""</span></small></div>`;}).join(''); }
  box.innerHTML=(out.length||ph)?out.map(i=>{""")
r("}).join(''):'<p class=\"muted\">","}).join('')+ph:'<p class=\"muted\">") if s.count("}).join(''):'<p class=\"muted\">")==1 else None
open(p,'w',encoding='utf-8').write(s); print(L,'ok')
