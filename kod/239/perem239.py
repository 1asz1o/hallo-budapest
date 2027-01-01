# 239 – peremvárosi rács harmonizálása a belső ipartopográfiai ráccsal: azonos stílus (árnyék, fehér cellahatár, hover), a választott rácsméret (200/500 m)
import re
S = '/home/claude/fs/srv/'
LAB = {'index.html': ('200 m-es cellák)', 'a választott rácsméreten)', "'Peremváros, 1931 · 200 m-es cella'", "'Peremváros, 1931 · '+PERM.racs+' m-es cella'"),
       'en/index.html': ('200 m cells)', 'at the selected grid size)', "'Suburb, 1931 · 200 m cell'", "'Suburb, 1931 · '+PERM.racs+' m cell'"),
       'fr/index.html': ('cellules de 200 m)', 'à la taille de grille choisie)', "'Banlieue, 1931 · cellule de 200 m'", "'Banlieue, 1931 · cellule de '+PERM.racs+' m'"),
       'de/index.html': ('200-m-Zellen)', 'in der gewählten Rastergröße)', "'Vorort, 1931 · 200-m-Zelle'", "'Vorort, 1931 · '+PERM.racs+'-m-Zelle'")}
for fn, (a, b, c, d) in LAB.items():
    h = open(S + fn, encoding='utf-8').read()
    base = '../' if fn != 'index.html' else ''
    old_load = re.search(r"async function permLoad\(\)\{.*?map\.addLayer\(\{id:'perem',type:'fill',source:'perem',layout:\{visibility:'none'\},paint:\{'fill-color':'#ccc','fill-opacity':\.85,'fill-outline-color':'#555'\}\}\);", h, re.S)
    assert old_load, fn
    new_load = ("async function permLoad(){\n  const rs=RACS>=500?500:200;\n"
      "  if(map.getSource('perem')){ if(PERM&&PERM.racs!==rs){ PERM=await fetch('" + base + "data/peremvarosok_1931_'+rs+'.json').then(r=>r.json()); map.getSource('perem').setData(PERM); } return; }\n"
      "  PERM=await fetch('" + base + "data/peremvarosok_1931_'+rs+'.json').then(r=>r.json());\n"
      "  map.addSource('perem',{type:'geojson',data:PERM});\n"
      "  map.addLayer({id:'perem-shadow',type:'fill',source:'perem',layout:{visibility:'none'},paint:{'fill-color':'#8a8273','fill-opacity':.25,'fill-translate':[2,2]}});\n"
      "  map.addLayer({id:'perem',type:'fill',source:'perem',layout:{visibility:'none'},paint:{'fill-color':'#ccc','fill-opacity':['case',['boolean',['feature-state','hover'],false],1,.88]}});\n"
      "  map.addLayer({id:'perem-line',type:'line',source:'perem',layout:{visibility:'none'},paint:{'line-color':'#fff','line-width':1.2}});\n"
      "  let _ph=null; map.on('mousemove','perem',e=>{ if(_ph!=null) map.setFeatureState({source:'perem',id:_ph},{hover:false}); _ph=e.features[0].id; map.setFeatureState({source:'perem',id:_ph},{hover:true}); });\n"
      "  map.on('mouseleave','perem',()=>{ if(_ph!=null) map.setFeatureState({source:'perem',id:_ph},{hover:false}); _ph=null; });")
    h = h[:old_load.start()] + new_load + h[old_load.end():]
    # minden láthatóság-kapcsolás a három réteget együtt kezelje
    n1 = h.count("setVis(['perem'],"); h = h.replace("setVis(['perem'],", "setVis(['perem','perem-line','perem-shadow'],")
    assert n1 == 2, (fn, n1)
    assert "'perem','perp'" in h; h = h.replace("'perem','perp'", "'perem','perem-line','perem-shadow','perp'", 1)
    # a fehér cellahatár a kitöltés fölött maradjon a festés után is
    h = h.replace("permPaint(); setVis(['perem','perem-line','perem-shadow'],permOn);", "permPaint(); setVis(['perem','perem-line','perem-shadow'],permOn); if(map.getLayer('perem-line')) map.moveLayer('perem-line');", 1)
    assert h.count(a) == 1, (fn, a); h = h.replace(a, b)
    assert h.count(c) == 1, (fn, c); h = h.replace(c, d)
    open(S + fn, 'w', encoding='utf-8').write(h); print(fn, 'ok')
