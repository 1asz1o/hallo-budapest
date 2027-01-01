# 250b – közös ponton álló előfizetők: a pontra kattintva (és keresésből megnyitva) a buborék
# felsorolja az ugyanazon a ponton álló további előfizetőket is; négy nyelv.
# Használat: python3 honlap_fix250b.py <oldalak könyvtára>   (helyben módosít)
import os, sys
D = sys.argv[1]
PAGES = [('index.html', 'hu'), ('en/index.html', 'en'), ('de/index.html', 'de'), ('fr/index.html', 'fr')]
LBL = {'hu': "n=>`Ugyanezen a ponton további ${n} előfizető:`",
       'en': "n=>`${n} more ${n===1?'subscriber':'subscribers'} at this point:`",
       'de': "n=>`${n} ${n===1?'weiterer Teilnehmer':'weitere Teilnehmer'} an diesem Punkt:`",
       'fr': "n=>`${n} ${n===1?'autre abonné':'autres abonnés'} à ce point :`"}
LOC = {'hu': 'hu', 'en': 'en', 'de': 'de', 'fr': 'fr'}
CSS = '.pptb{margin-top:6px}.pptl{max-height:170px;overflow:auto;margin-top:3px;border-top:1px solid #e3ded3;padding-top:2px}.pptl div{cursor:pointer;padding:2px 0;font-size:12px;line-height:1.3}.pptl div:hover{text-decoration:underline}'
def rep(s, a, b, tag):
    assert s.count(a) == 1, (tag, s.count(a)); return s.replace(a, b)
for path, L in PAGES:
    p = os.path.join(D, path); s = open(p, encoding='utf-8').read()
    s = rep(s, "map.on('click','pts',e=>{e.originalEvent._done=1;showEntry(e.features[0].properties.i,false);});",
            "map.on('click','pts',e=>{e.originalEvent._done=1; const ix=[...new Set(e.features.map(f=>f.properties.i))]; showEntry(ix[0],false,ix.slice(1));});", 'kattintás')
    s = rep(s, "function showEntry(i,fly){\n  const t=D.tetelek[i]; if(!t) return;",
            "let PTIX=null; const PTLBL=" + LBL[L] + ";\n"
            "function ptTobb(i,more){ const t=D.tetelek[i]; if(!PTIX||PTIX.D!==D){ PTIX=new Map(); PTIX.D=D; D.tetelek.forEach((u,j)=>{ if(u[0]==null) return; const k=u[0]+','+u[1]; const a=PTIX.get(k); if(a) a.push(j); else PTIX.set(k,[j]); }); }\n"
            "  const s=new Set(PTIX.get(t[0]+','+t[1])||[]); (more||[]).forEach(j=>{ if(D.tetelek[j]) s.add(j); }); s.delete(i); return [...s]; }\n"
            "function showEntry(i,fly,more){\n  const t=D.tetelek[i]; if(!t) return;", 'showEntry fej')
    s = rep(s, "  const f=k=>jv[k]!=null?jv[k]:t[k];\n",
            "  const f=k=>jv[k]!=null?jv[k]:t[k];\n"
            "  const nv=j=>{ const u=D.tetelek[j], w=JOV[EV+'_'+u[9]]||{}; return [w[2]!=null?w[2]:u[2], w[3]!=null?w[3]:u[3]]; };\n"
            f"  const tb=ptTobb(i,more).sort((a,b)=>String(nv(a)[0]).localeCompare(String(nv(b)[0]),'{LOC[L]}'));\n"
            "  const tobb=tb.length?`<div class=\"pptb\"><div class=\"k\">${PTLBL(tb.length)}</div><div class=\"pptl\">${tb.map(j=>{ const [a,b]=nv(j); return `<div data-pi=\"${j}\">${esc(a)}${b?` <span class=\"k\">· ${esc(b)}</span>`:''}</div>`; }).join('')}</div></div>`:'';\n", 'tobb')
    s = rep(s, '<div id="nyjslot"></div>', '${tobb}<div id="nyjslot"></div>', 'beszúrás')
    s = rep(s, "  popup.setLngLat([t[0],t[1]]).setHTML(html).addTo(map);\n",
            "  popup.setLngLat([t[0],t[1]]).setHTML(html).addTo(map);\n"
            "  popup.getElement()?.querySelectorAll('[data-pi]').forEach(el=>el.onclick=()=>showEntry(+el.dataset.pi,false,tb.concat([i])));\n", 'kattintható lista')
    i = s.find('</style>'); assert i > 0; s = s[:i] + CSS + s[i:]
    open(p, 'w', encoding='utf-8').write(s); print(path, 'kész')
