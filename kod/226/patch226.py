import re,sys
LBL={'hu':('Peremvárosi pontok ágazatcsoport szerint (lila keretes; mint az „Éjszakai város” színei)','A pontokra kattintva a név, a szakma és a cím látszik.','peremváros 1931'),
     'en':('Suburban points by sector group (purple outline; same colours as “Night city”)','Click a point to see the name, trade and address.','suburb 1931'),
     'fr':('Points de banlieue par groupe de secteurs (contour violet ; mêmes couleurs que « Ville de nuit »)','Cliquez sur un point pour voir le nom, le métier et l’adresse.','banlieue 1931'),
     'de':('Vorortpunkte nach Branchengruppe (violetter Rand; Farben wie in „Nächtliche Stadt“)','Ein Klick auf einen Punkt zeigt Name, Gewerbe und Adresse.','Vorort 1931')}
for lg in ['hu','en','fr','de']:
    fn='index.html' if lg=='hu' else lg+'/index.html'; s=open(fn,encoding='utf-8').read(); n0=len(s)
    lab,hint,tag=LBL[lg]
    # 1 remove varos section
    i=s.find('id="pcchk"'); j=s.rfind('<div class="sect">',0,i); k=s.find('</div>',i)+6
    s=s[:j]+s[k:].lstrip('\n ').join(['',''])[0:0]+s[k:] if False else s[:j]+s[k:]
    # 2 varos: load data only, no layer, no handler
    old=re.search(r"pcLoad\(\)\.then\(\(\)=>\{ if\(VIEW!=='varos'\) return; setVis\(\['perp'\],pcOn\); \}\); \{ const pc=document\.getElementById\('pcchk'\);.*?search\(q\.value\); \}; \}",s,re.S)
    assert old, lg; s=s[:old.start()]+"pcLoad();"+s[old.end():]
    # 3 search: always include, tag colour
    assert 'if(PC&&pcOn){' in s; s=s.replace('if(PC&&pcOn){','if(PC){',1)
    s=s.replace('<span style="color:#ff9f43">','<span style="color:#7b3fa0;font-weight:600">',1)
    # 4 layer paint: makro colours, purple ring; click only on ipartopo
    s=s.replace("'circle-color':'#ff9f43','circle-opacity':.9,'circle-stroke-color':'#3a2a12','circle-stroke-width':.6}",
                "'circle-color':['match',['get','m'],...MAKRO.flatMap((m,i)=>[i,m.szin]),'#d8dee9'],'circle-opacity':.95,'circle-stroke-color':'#5b1f86','circle-stroke-width':['interpolate',['linear'],['zoom'],11,.8,15,1.6]}",1)
    s=s.replace("properties:{i}}).filter(Boolean)};\n  map.addSource('perp'","properties:{i,m:(()=>{const a=AG.indexOf(PC.agazatok[t[5]]);return a>=0&&makroOf[a]!=null?makroOf[a]:-1;})()}}).filter(Boolean)};\n  map.addSource('perp'",1)
    assert "makroOf[a]:-1;})()}}).filter" in s, lg
    s=s.replace("map.on('click','perp',e=>{ if(VIEW!=='varos') return;","map.on('click','perp',e=>{ if(VIEW!=='ipartopografia') return;",1)
    # 5 ipartopo: checkbox + show
    i=s.find('id="permchk"'); p=s.find('</p>',i)+4
    s=s[:p]+f'<label class="chk" style="margin-top:6px"><input type="checkbox" id="pcchk" ${{pcOn?\'checked\':\'\'}}><span class="dot" style="background:#fff;border:2px solid #5b1f86"></span>{lab}</label><p class="muted" style="margin:4px 0 0">{hint}</p>'+s[p:]
    a="setVis(['perem'],permOn);"
    i=s.find(a, s.find('await permLoad();')); assert i>0
    s=s[:i+len(a)]+" await pcLoad(); if(VIEW!=='ipartopografia') return; setVis(['perp'],pcOn); if(map.getLayer('perp')) map.moveLayer('perp'); { const q2=document.getElementById('pcchk'); if(q2) q2.onchange=()=>{ pcOn=q2.checked; try{ localStorage.setItem('hb-pc',pcOn?'1':'0'); }catch(e){} setVis(['perp'],pcOn); if(pcOn) map.moveLayer('perp'); }; }"+s[i+len(a):]
    s=s.replace('<span style="color:#7b3fa0;font-weight:600">peremváros 1931</span>',f'<span style="color:#7b3fa0;font-weight:600">{tag}</span>') if lg!='hu' else s
    open(fn,'w',encoding='utf-8').write(s); print(lg,n0,len(s))
