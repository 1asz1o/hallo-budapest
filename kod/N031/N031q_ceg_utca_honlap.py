# N031q – a Cégek fül (Cégállomány, Változások) utcaszintű nézete: „utca” gomb a rácsválasztó mellett, 4 nyelven
import json, re, sys
T={'hu':dict(u='utca',e='Egység',m='Utcánként: minden cégtétel és előfizető az 1929-es utcahálózat egy utcájához kerül (a 60 m-en belüli, azonos nevű utcához, ennek híján a 25 m-en belüli legközelebbihez). Ugyanazok a mutatók és küszöbök, mint a rácson (sűrűség legalább 10 előfizetős utcán, arányok legalább 5 cégből). A vonal vastagsága a cégek számával nő; a vonal az egész utcát jelöli, akkor is, ha a cégek csak egy szakaszán vannak.',
        v='Utcánként a viszonylagos cégsűrűség változása látható (mindkét évben legalább 10 előfizető az utcán); az újra megtalált cégek aránya csak rácsnézetben számolható.',t='Az 1921-es és az 1941-es kötettel alkotott párok csak rácson jeleníthetők meg.'),
   'en':dict(u='street',e='Unit',m='By street: each firm entry and subscriber is assigned to a street of the 1929 street network (the street of the same name within 60 m, otherwise the nearest street within 25 m). Same indicators and thresholds as on the grid (density on streets with at least 10 subscribers, shares from at least 5 firms). Line width grows with the number of firms; the line marks the whole street even if the firms are on one section only.',
        v='By street, the change in relative firm density is shown (at least 10 subscribers on the street in both years); the share of firms found again can only be computed on the grid.',t='Pairs with the 1921 or the 1941 volume can only be shown on the grid.'),
   'de':dict(u='Straße',e='Einheit',m='Straßenweise: Jeder Firmeneintrag und jeder Teilnehmer wird einer Straße des Straßennetzes von 1929 zugeordnet (der gleichnamigen Straße innerhalb von 60 m, sonst der nächstgelegenen innerhalb von 25 m). Dieselben Kennzahlen und Schwellen wie im Raster (Dichte bei mindestens 10 Teilnehmern je Straße, Anteile aus mindestens 5 Firmen). Die Linienbreite wächst mit der Zahl der Firmen; die Linie markiert die ganze Straße, auch wenn die Firmen nur an einem Abschnitt liegen.',
        v='Straßenweise wird die Veränderung der relativen Firmendichte gezeigt (in beiden Jahren mindestens 10 Teilnehmer je Straße); der Anteil wiedergefundener Firmen lässt sich nur im Raster berechnen.',t='Paare mit dem Band 1921 oder 1941 können nur im Raster angezeigt werden.'),
   'fr':dict(u='rue',e='Unité',m='Par rue : chaque entrée d’entreprise et chaque abonné est rattaché à une rue du réseau de 1929 (la rue du même nom à moins de 60 m, sinon la plus proche à moins de 25 m). Mêmes indicateurs et seuils que sur la grille (densité pour les rues d’au moins 10 abonnés, proportions à partir d’au moins 5 entreprises). L’épaisseur du trait croît avec le nombre d’entreprises ; le trait marque toute la rue, même si les entreprises n’en occupent qu’un tronçon.',
        v='Par rue, on voit l’évolution de la densité relative des entreprises (au moins 10 abonnés dans la rue les deux années) ; la part des entreprises retrouvées ne se calcule que sur la grille.',t='Les paires avec le volume de 1921 ou de 1941 ne s’affichent que sur la grille.')}
def egyszer(s,a,b,hol=''):
    n=s.count(a); assert n==1,(hol,a[:80],n); return s.replace(a,b)
def foltoz(f,lang):
    s=open(f,encoding='utf-8').read()
    if 'cegRacsHtml' in s: print(f,'már foltozva'); return
    t=T[lang]
    # 1. állapot, gombsor, kötés
    m=re.search(r"function racsBind\(ujra\)\{[^\n]*\n",s); assert m
    ins=("let CEGMOD='racs'; try{ if(localStorage.getItem('hb-cegmod')==='utca') CEGMOD='utca'; }catch(e){}\n"
         f"const CEGUTCA_T={json.dumps(t,ensure_ascii=False)};\n"
         "function cegRacsHtml(megj,tilt,valt){ return `<div class=\"sect\"><h3>${CEGUTCA_T.e}</h3><div class=\"racs\">${RACSOK.map(m=>`<button data-racs=\"${m}\" class=\"${CEGMOD==='racs'&&m===RACS?'on':''}\">${m} m</button>`).join('')}<button data-cegu=\"1\" class=\"${CEGMOD==='utca'?'on':''}\" ${tilt?'disabled title=\"'+CEGUTCA_T.t+'\"':''}>${CEGUTCA_T.u}</button></div><p class=\"muted\" style=\"margin:6px 0 0\">${CEGMOD==='utca'?(valt?CEGUTCA_T.v:CEGUTCA_T.m):megj+(tilt?' '+CEGUTCA_T.t:'')}</p></div>`; }\n"
         "function cegRacsBind(ujra){ document.querySelectorAll('#ctrl [data-racs]').forEach(b=>b.onclick=()=>{ RACS=+b.dataset.racs; CEGMOD='racs'; try{ localStorage.setItem('hb-racs',RACS); localStorage.setItem('hb-cegmod','racs'); }catch(e){} ujra(); }); const u=document.querySelector('#ctrl [data-cegu]'); if(u&&!u.disabled) u.onclick=()=>{ CEGMOD='utca'; try{ localStorage.setItem('hb-cegmod','utca'); }catch(e){} ujra(); }; }\n")
    s=s[:m.end()]+ins+s[m.end():]
    # 2. Cégállomány
    a=s.index('async function viewCegTerkep(){'); b=s.index('\nasync function',a+10); seg=s[a:b]
    seg=egyszer(seg,"await cegRacs(`ceg${CEGEV}_${RACS}.json`)","await cegRacs(`ceg${CEGEV}_${CEGMOD==='utca'?'utca':RACS}.json`)",f)
    seg=egyszer(seg,'+racsHtml(','+cegRacsHtml(',f); seg=egyszer(seg,'racsBind(viewCegTerkep)','cegRacsBind(viewCegTerkep)',f)
    s=s[:a]+seg+s[b:]
    # 3. Változások
    a=s.index('async function viewCegValt(){'); b=s.index('\nasync function',a+10); seg=s[a:b]
    m=re.search(r"const _nincsAlap=[^;]*;",seg); assert m
    seg=seg[:m.end()]+" if(_nincsAlap.length&&CEGMOD==='utca') CEGMOD='racs'; if(CEGMOD==='utca'&&CEGVA==='mg') CEGVA='dlq';"+seg[m.end():]
    m=re.search(r"\+racsHtml\('((?:[^'\\]|\\.)*)'\)",seg); assert m,f
    seg=seg[:m.start()]+f"+cegRacsHtml('{m.group(1)}',_nincsAlap.length>0,true)"+seg[m.end():]
    seg=egyszer(seg,"value=\"${k}\" ${k===CEGVA?'checked':''}>","value=\"${k}\" ${k===CEGVA?'checked':''} ${CEGMOD==='utca'&&k==='mg'?'disabled':''}>",f)
    seg=egyszer(seg,'racsBind(viewCegValt)','cegRacsBind(viewCegValt)',f)
    s=s[:a]+seg+s[b:]
    # 4. évpárok rétege
    s=egyszer(s,"async function cegPar(a,b){ const k=`cegp:${a}_${b}_${RACS}`;","async function cegPar(a,b){ const RR=CEGMOD==='utca'?'utca':RACS, k=`cegp:${a}_${b}_${RR}`;",f)
    m=re.search(r"if\(!CEGP\[RACS\]\) CEGP\[RACS\]=await fetch\(`((?:\.\./)?)data/racs/cegp_\$\{RACS\}\.json`\)\.then\(r=>r\.json\(\)\);\n  const P=CEGP\[RACS\]",s); assert m,f
    s=s[:m.start()]+f"if(!CEGP[RR]) CEGP[RR]=await fetch(`{m.group(1)}data/racs/cegp_${{RR}}.json`).then(r=>r.json());\n  const P=CEGP[RR]"+s[m.end():]
    s=egyszer(s,"properties:Object.assign(q,{id:feat.length,m:RACS})","properties:Object.assign(q,{id:feat.length,m:RR},p.sid!=null?{sid:p.sid,nev:p.nev,ker:p.ker,mai:p.mai,n:Math.max(q.jna||0,q.jnb||0,q.sna||0,q.snb||0)}:{})",f)
    # 5. felugró ablak címe és jelmagyarázat
    m=re.search(r"openWin\(`\$\{RACS\} m[^`]*`,`[^`]*\$\{cim\}",s); assert m,f
    s=s[:m.start()]+"openWin(CEGMOD==='utca'&&p.nev?`${p.nev}${p.ker?' ('+p.ker+'.)':''}`:"+s[m.start()+len('openWin('):]
    s=egyszer(s,"const HAZEGYS=()=>HAZMOD==='utca'?","const HAZEGYS=()=>((VIEW==='cegek-terkep'||VIEW==='cegek-valtozasok')?CEGMOD:HAZMOD)==='utca'?",f)
    open(f,'w',encoding='utf-8').write(s); print(f,'kész')
B=sys.argv[1]
for l in ['hu','en','de','fr']: foltoz(B+('' if l=='hu' else l+'/')+'index.html',l)
