import re
HON={'hu':('külön kapcsolható forráscsoportként pontokkal, ágazatcsoport szerint színezve; a nevek a keresőben is megtalálhatók','a nevek a keresőben megtalálhatók, a térképen csak a kiválasztott találat pontja jelenik meg',
           'kiegészítő réteg 200 m-es cellákkal (a legközelebbi 1929-es övezettípus és a forró pontok) és a tételek pontjaival, ágazatcsoport szerint színezve','kiegészítő réteg 200 m-es cellákkal (a legközelebbi 1929-es övezettípus és a forró pontok)'),
     'en':('a separate source group that can be switched on, points coloured by sector group; names can also be found with the search','names can be found with the search, and only the selected hit is shown on the map',
           'supplementary layer of 200 m cells (nearest 1929 zone type and hot spots) and the entries as points, coloured by sector group','supplementary layer of 200 m cells (nearest 1929 zone type and hot spots)'),
     'fr':('groupe de sources activable séparément, points colorés par groupe de secteurs ; les noms se trouvent aussi par la recherche','les noms se trouvent par la recherche, seul le résultat choisi s’affiche sur la carte',
           'couche complémentaire de cellules de 200 m (type de zone de 1929 le plus proche et points chauds) et entrées en points, colorées par groupe de secteurs','couche complémentaire de cellules de 200 m (type de zone de 1929 le plus proche et points chauds)'),
     'de':('eigene zuschaltbare Quellengruppe, Punkte nach Branchengruppe eingefärbt; Namen sind auch über die Suche auffindbar','Namen sind über die Suche auffindbar, auf der Karte erscheint nur der gewählte Treffer',
           'Ergänzungsschicht aus 200-m-Zellen (nächster Zonentyp von 1929 und Brennpunkte) und die Einträge als Punkte, nach Branchengruppe eingefärbt','Ergänzungsschicht aus 200-m-Zellen (nächster Zonentyp von 1929 und Brennpunkte)')}
for lg in ['hu','en','fr','de']:
    fn='index.html' if lg=='hu' else lg+'/index.html'; s=open(fn,encoding='utf-8').read()
    # 1 varos section
    i=s.find('id="pcchk"'); j=s.rfind('<div class="sect">',0,i); k=s.find('</div>',i)+6; assert 0<i-j<200
    s=s[:j]+s[k:]
    # 2 varos code
    a=re.search(r"pcLoad\(\)\.then\(\(\)=>\{ if\(VIEW!=='varos'\) return; setVis\(\['perp'\],pcOn\); \}\); \{ const pc=document\.getElementById\('pcchk'\);.*?setVis\(\['perp'\],pcOn\); \}; \}",s,re.S); assert a,lg
    s=s[:a.start()]+'pcLoad();'+s[a.end():]
    # 3 ipartopo checkbox + code
    i=s.find('id="pcchk"'); j=s.rfind('<label class="chk" style="margin-top:6px">',0,i); k=s.find('</p>',i)+4; assert 0<i-j<200,lg
    s=s[:j]+s[k:]
    a=re.search(r" await pcLoad\(\); if\(VIEW!=='ipartopografia'\) return; setVis\(\['perp'\],pcOn\);.*?if\(pcOn\) map\.moveLayer\('perp'\); \}; \}",s,re.S); assert a,lg
    s=s[:a.start()]+s[a.end():]
    # 4 highlight selected hit only
    a="function pcShow(i,fly){ const t=PC.tetelek[i]; if(!t) return;"; assert a in s
    s=s.replace(a,a+" if(map.getLayer('perp')&&t[0]!=null){ map.setFilter('perp',['==',['get','i'],i]); setVis(['perp'],true); map.moveLayer('perp'); }",1)
    s=s.replace("map.on('click','perp',e=>{ if(VIEW!=='ipartopografia'&&VIEW!=='varos') return;","map.on('click','perp',e=>{ if(VIEW!=='varos') return;",1)
    # 5 texts
    for o,n in [HON[lg][:2],HON[lg][2:]]:
        assert s.count(o)==1,(lg,o[:30]); s=s.replace(o,n)
    assert 'id="pcchk"' not in s
    open(fn,'w',encoding='utf-8').write(s); print(lg,'ok')
