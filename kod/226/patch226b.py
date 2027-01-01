import re
L={'hu':('Peremvárosok, 1931','Újpest, Rákospalota, Pesterzsébet és Kispest iparosai, kereskedői és tisztségviselői a vármegyei címtárból (1931)','Külön forráscsoport, nem idősík: minden kötetnél kapcsolható, a kereső is megtalálja. A pontok színe az ágazatcsoport, mint a budapesti pontoké; a lila keret jelzi a forrást. 10 016 tétel, ebből 7 651 van térképen. A budapesti statisztikákba nem kerül be.'),
 'en':('Suburbs, 1931','Craftsmen, traders and officials of Újpest, Rákospalota, Pesterzsébet and Kispest from the county directory (1931)','A separate source group, not a time slice: can be switched on with every volume and is found by the search. Points are coloured by sector group like the Budapest points; the purple outline marks the source. 10,016 entries, 7,651 of them mapped. Not included in the Budapest statistics.'),
 'fr':('Banlieues, 1931','Artisans, commerçants et responsables d’Újpest, Rákospalota, Pesterzsébet et Kispest d’après l’annuaire du comitat (1931)','Un groupe de sources distinct, pas une tranche temporelle : activable avec chaque volume et trouvé par la recherche. Les points sont colorés par groupe de secteurs comme ceux de Budapest ; le contour violet signale la source. 10 016 entrées, dont 7 651 cartographiées. Non intégré aux statistiques de Budapest.'),
 'de':('Vororte, 1931','Handwerker, Händler und Amtsträger von Újpest, Rákospalota, Pesterzsébet und Kispest aus dem Komitatsadressbuch (1931)','Eine eigene Quellengruppe, keine Zeitschicht: bei jedem Band zuschaltbar und von der Suche gefunden. Die Punkte sind wie die Budapester nach Branchengruppe eingefärbt; der violette Rand kennzeichnet die Quelle. 10 016 Einträge, davon 7 651 kartiert. Nicht in die Budapester Statistiken aufgenommen.')}
for lg,(h,lab,txt) in L.items():
    fn='/home/claude/fs/site/'+('index.html' if lg=='hu' else lg+'/index.html'); s=open(fn,encoding='utf-8').read()
    i=s.find('<div class="sect"><h3>'+{'hu':'Ágazatcsoportok','en':'Sector groups','fr':'Groupes de secteurs','de':'Branchengruppen'}[lg]+'</h3>')
    if i<0:
        m=re.search(r'<div class="sect"><h3>[^<]*</h3>\$\{MAKRO\.map',s); i=m.start()
    sect=f'<div class="sect"><h3>{h}</h3><label class="chk"><input type="checkbox" id="pcchk" ${{pcOn?\'checked\':\'\'}}><span class="dot" style="background:#fff;border:2px solid #5b1f86"></span>{lab}</label><p class="muted">{txt}</p></div>\n   '
    s=s[:i]+sect+s[i:]
    m=re.search(r'(?<!await )pcLoad\(\);',s); assert m, lg
    s=s[:m.start()]+"pcLoad().then(()=>{ if(VIEW!=='varos') return; setVis(['perp'],pcOn); }); { const pc=document.getElementById('pcchk'); if(pc) pc.onchange=()=>{ pcOn=pc.checked; try{ localStorage.setItem('hb-pc',pcOn?'1':'0'); }catch(e){} setVis(['perp'],pcOn); }; }"+s[m.end():]
    a="map.on('click','perp',e=>{ if(VIEW!=='ipartopografia') return;"; assert a in s
    s=s.replace(a,"map.on('click','perp',e=>{ if(VIEW!=='ipartopografia'&&VIEW!=='varos') return; e.originalEvent._done=1;",1)
    s=s.replace("a nevek a keresőben megtalálhatók, a térképen csak a kiválasztott találat jelenik meg","külön kapcsolható forráscsoportként pontokkal, ágazatcsoport szerint színezve; a nevek a keresőben is megtalálhatók")
    s=s.replace("names can be found with the search, and only the selected hit is shown on the map","a separate source group that can be switched on, points coloured by sector group; names can also be found with the search")
    s=s.replace("les noms se trouvent par la recherche, seul le résultat choisi s’affiche sur la carte","groupe de sources activable séparément, points colorés par groupe de secteurs ; les noms se trouvent aussi par la recherche")
    s=s.replace("Namen sind über die Suche auffindbar, auf der Karte erscheint nur der gewählte Treffer","eigene zuschaltbare Quellengruppe, Punkte nach Branchengruppe eingefärbt; Namen sind auch über die Suche auffindbar")
    open(fn,'w',encoding='utf-8').write(s); print(lg, s.count('id="pcchk"'))
