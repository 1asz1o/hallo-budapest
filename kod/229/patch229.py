# 229 – részvénytársaságok: továbbélés, vezetők, házak az adatlapon; kereshetőség az első fülön; továbbélési ábra (beágyazott SVG) – 4 nyelv
import json, re
S = '/home/claude/fs/site/'
d = json.load(open('/home/claude/fs/srv/data/reszvenytarsasagok_1906_1909.json'))
TB = {(r['csoport'], r['kategoria']): r for r in d['tovabbeles']['tablazat']}
pct = lambda r, k: round(r[k] / r['n'] * 100)
L = {
 'hu': dict(tag='részvénytársaság 1906–09', tov='Kimutatható később', vez='Vezetők a telefonkönyvben', haz='Házai a házjegyzékben', hz='ház', ker='ker.', nohely='A társaság nem köthető helyhez; az adatlap a térkép közepén nyílik.',
   ev=['1917/21', '1929 után', '1936 után', '1941 után'], igen='van', nem='nincs adat',
   all='mind (585)', big='legnagyobb tőkéjű harmad', small='legkisebb tőkéjű harmad', ytitle='a társaságok %-a',
   ttl='Mennyi mutatható ki később az 1906–1909-es budapesti részvénytársaságokból?',
   h4='Továbbélés, vezetők, házak',
   p=lambda: (f"A 585 társaság nevét összevetettük a későbbi forrásokkal: az 1917-es, 1929-es és 1936-os telefonkönyv cégtételeivel, az 1921-es Cégmutatóval, az 1941-es cégtelefonkönyvvel, a közjegyzői okiratok cégsorával (1920–1944) és az 1926-os és 1933-as házjegyzékek cégtulajdonosaival. "
              f"1917/21-ig a társaságok {pct(TB[('ossz','mind')],'1917')}%-a, 1929 utánig {pct(TB[('ossz','mind')],'1929')}%-a, 1936 utánig {pct(TB[('ossz','mind')],'1936')}%-a, 1941 utánig {pct(TB[('ossz','mind')],'1941')}%-a mutatható ki. Ezek alsó becslések: a névváltozást, az összeolvadást és a beolvadást a kapcsolás nem követi, és a kisebb cégek a forrásokban ritkábban szerepelnek.</p>"
              f"<ul><li><b>Tőke.</b> A legnagyobb tőkéjű harmad {pct(TB[('toke','nagy')],'1936')}%-a mutatható ki 1936 után, a legkisebb tőkéjű harmadnak csak {pct(TB[('toke','kicsi')],'1936')}%-a.</li>"
              f"<li><b>Ágazat</b> (1936 után kimutatható): nyomdaipar {pct(TB[('agazat','Nyomdaipar')],'1936')}%, élelmiszeripar {pct(TB[('agazat','Malom-, sör-, cukor-, élelmiszeripar')],'1936')}%, pénzintézetek {pct(TB[('agazat','Pénzintézet')],'1936')}%, vas- és gépipar {pct(TB[('agazat','Vas-, gép-, villamossági ipar')],'1936')}%, egyéb ipar {pct(TB[('agazat','Egyéb ipar')],'1936')}%, kereskedelem és vegyes {pct(TB[('agazat','Kereskedelem, vegyes')],'1936')}%.</li>"
              "<li><b>Házak.</b> Az 1926-os házjegyzékben 45 társaságnak 106, az 1933-asban 56 társaságnak 219 háza azonosítható; a legtöbb az Ingatlanforgalmi és Építkezési Rt.-é (1933: 27), a Dreher serfőzdéké (20), a Danubius hajó- és gépgyáré (16) és az Első budapesti gőzmalomé (12).</li>"
              "<li><b>Vezetők.</b> A telefonkönyvek ritkán nevezik meg együtt a személyt és a céget; 32 társasághoz 35 ellenőrzött kapcsolat van (1906: 7, 1917: 30), ezek az adatlapon láthatók.</li></ul>"),
   cap='A kör pontjai az egyes időpontokig kimutatható társaságok arányát mutatják (a 585 társaság %-ában), a tőke szerinti harmadokra bontva. A tőke a társaság 1906–1909 közötti legnagyobb részvénytőkéje. Források: telefonkönyvek 1917, 1929, 1936; Cégmutató 1921; cégtelefonkönyv 1941; közjegyzői cégsor 1920–1944; házjegyzékek 1926, 1933.',
   srch='A részvénytársaságok (1906–1909) neve is kereshető.'),
 'en': dict(tag='joint-stock co. 1906–09', tov='Traceable later', vez='Managers in the directory', haz='Houses in the house registers', hz='houses', ker='dist.', nohely='The company cannot be located; its record opens at the map centre.',
   ev=['1917/21', 'after 1929', 'after 1936', 'after 1941'], igen='yes', nem='no record',
   all='all (585)', big='largest-capital third', small='smallest-capital third', ytitle='% of companies',
   ttl='How many of the 1906–1909 Budapest joint-stock companies can be traced later?',
   h4='Survival, managers, houses',
   p=lambda: (f"We compared the names of the 585 companies with later sources: the firm entries of the 1917, 1929 and 1936 directories, the 1921 Company Index, the 1941 business directory, the company series of the notarial deeds (1920–1944) and the corporate owners in the 1926 and 1933 house registers. "
              f"{pct(TB[('ossz','mind')],'1917')}% of the companies can be traced to 1917/21, {pct(TB[('ossz','mind')],'1929')}% to after 1929, {pct(TB[('ossz','mind')],'1936')}% to after 1936 and {pct(TB[('ossz','mind')],'1941')}% to after 1941. These are lower bounds: the linkage does not follow renamings, mergers or absorptions, and smaller firms appear less often in the sources.</p>"
              f"<ul><li><b>Capital.</b> {pct(TB[('toke','nagy')],'1936')}% of the largest-capital third can be traced after 1936, against only {pct(TB[('toke','kicsi')],'1936')}% of the smallest-capital third.</li>"
              f"<li><b>Sector</b> (traceable after 1936): printing {pct(TB[('agazat','Nyomdaipar')],'1936')}%, food industry {pct(TB[('agazat','Malom-, sör-, cukor-, élelmiszeripar')],'1936')}%, financial institutions {pct(TB[('agazat','Pénzintézet')],'1936')}%, iron and engineering {pct(TB[('agazat','Vas-, gép-, villamossági ipar')],'1936')}%, other industry {pct(TB[('agazat','Egyéb ipar')],'1936')}%, trade and miscellaneous {pct(TB[('agazat','Kereskedelem, vegyes')],'1936')}%.</li>"
              "<li><b>Houses.</b> 106 houses of 45 companies can be identified in the 1926 house register and 219 houses of 56 companies in 1933; most belonged to the Ingatlanforgalmi és Építkezési Rt. (1933: 27), the Dreher breweries (20), the Danubius ship and engine works (16) and the First Budapest Steam Mill (12).</li>"
              "<li><b>Managers.</b> The directories rarely name a person together with the firm; there are 35 checked links for 32 companies (1906: 7, 1917: 30), shown in the company record.</li></ul>"),
   cap='The points show the share of companies traceable up to each date (% of the 585 companies), split into capital thirds. Capital is the company’s largest share capital in 1906–1909. Sources: directories 1917, 1929, 1936; Company Index 1921; business directory 1941; notarial company series 1920–1944; house registers 1926, 1933.',
   srch='The joint-stock companies (1906–1909) can be searched by name too.'),
 'fr': dict(tag='société anonyme 1906–09', tov='Retrouvée plus tard', vez='Dirigeants dans l’annuaire', haz='Immeubles dans les registres', hz='immeubles', ker='arr.', nohely='La société ne peut être localisée ; la fiche s’ouvre au centre de la carte.',
   ev=['1917/21', 'après 1929', 'après 1936', 'après 1941'], igen='oui', nem='aucune trace',
   all='toutes (585)', big='tiers au plus fort capital', small='tiers au plus faible capital', ytitle='% des sociétés',
   ttl='Combien des sociétés anonymes budapestoises de 1906–1909 retrouve-t-on plus tard ?',
   h4='Survie, dirigeants, immeubles',
   p=lambda: (f"Nous avons comparé les noms des 585 sociétés aux sources ultérieures : les entrées d’entreprises des annuaires de 1917, 1929 et 1936, le Répertoire des firmes de 1921, l’annuaire professionnel de 1941, la série des firmes des actes notariés (1920–1944) et les propriétaires sociétés des registres d’immeubles de 1926 et 1933. "
              f"On retrouve {pct(TB[('ossz','mind')],'1917')} % des sociétés jusqu’en 1917/21, {pct(TB[('ossz','mind')],'1929')} % après 1929, {pct(TB[('ossz','mind')],'1936')} % après 1936 et {pct(TB[('ossz','mind')],'1941')} % après 1941. Ce sont des bornes inférieures : le rapprochement ne suit ni les changements de nom, ni les fusions ou absorptions, et les petites firmes figurent moins souvent dans les sources.</p>"
              f"<ul><li><b>Capital.</b> {pct(TB[('toke','nagy')],'1936')} % du tiers au plus fort capital est retrouvé après 1936, contre {pct(TB[('toke','kicsi')],'1936')} % seulement du tiers au plus faible capital.</li>"
              f"<li><b>Secteur</b> (retrouvé après 1936) : imprimerie {pct(TB[('agazat','Nyomdaipar')],'1936')} %, agroalimentaire {pct(TB[('agazat','Malom-, sör-, cukor-, élelmiszeripar')],'1936')} %, établissements financiers {pct(TB[('agazat','Pénzintézet')],'1936')} %, sidérurgie et mécanique {pct(TB[('agazat','Vas-, gép-, villamossági ipar')],'1936')} %, autres industries {pct(TB[('agazat','Egyéb ipar')],'1936')} %, commerce et divers {pct(TB[('agazat','Kereskedelem, vegyes')],'1936')} %.</li>"
              "<li><b>Immeubles.</b> On identifie 106 immeubles de 45 sociétés dans le registre de 1926 et 219 immeubles de 56 sociétés dans celui de 1933 ; les plus nombreux appartenaient à l’Ingatlanforgalmi és Építkezési Rt. (1933 : 27), aux brasseries Dreher (20), aux chantiers Danubius (16) et au Premier moulin à vapeur de Budapest (12).</li>"
              "<li><b>Dirigeants.</b> Les annuaires nomment rarement ensemble la personne et la firme ; on compte 35 liens vérifiés pour 32 sociétés (1906 : 7, 1917 : 30), visibles dans la fiche.</li></ul>"),
   cap='Les points indiquent la part des sociétés retrouvées jusqu’à chaque date (en % des 585 sociétés), par tiers de capital. Le capital est le capital social le plus élevé de la société en 1906–1909. Sources : annuaires 1917, 1929, 1936 ; Répertoire des firmes 1921 ; annuaire professionnel 1941 ; série notariale 1920–1944 ; registres d’immeubles 1926, 1933.',
   srch='Les sociétés anonymes (1906–1909) sont aussi recherchables par leur nom.'),
 'de': dict(tag='Aktiengesellschaft 1906–09', tov='Später nachweisbar', vez='Leiter im Telefonbuch', haz='Häuser in den Häuserverzeichnissen', hz='Häuser', ker='Bez.', nohely='Die Gesellschaft ist nicht verortbar; das Datenblatt öffnet sich in der Kartenmitte.',
   ev=['1917/21', 'nach 1929', 'nach 1936', 'nach 1941'], igen='ja', nem='kein Nachweis',
   all='alle (585)', big='kapitalstärkstes Drittel', small='kapitalschwächstes Drittel', ytitle='% der Gesellschaften',
   ttl='Wie viele der Budapester Aktiengesellschaften von 1906–1909 sind später nachweisbar?',
   h4='Fortbestand, Leiter, Häuser',
   p=lambda: (f"Die Namen der 585 Gesellschaften wurden mit späteren Quellen abgeglichen: den Firmeneinträgen der Telefonbücher 1917, 1929 und 1936, dem Firmenverzeichnis 1921, dem Branchentelefonbuch 1941, der Firmenreihe der Notariatsurkunden (1920–1944) und den Firmeneigentümern der Häuserverzeichnisse 1926 und 1933. "
              f"Bis 1917/21 sind {pct(TB[('ossz','mind')],'1917')} % der Gesellschaften nachweisbar, nach 1929 {pct(TB[('ossz','mind')],'1929')} %, nach 1936 {pct(TB[('ossz','mind')],'1936')} %, nach 1941 {pct(TB[('ossz','mind')],'1941')} %. Das sind Untergrenzen: Umbenennungen, Fusionen und Übernahmen verfolgt die Verknüpfung nicht, und kleinere Firmen erscheinen in den Quellen seltener.</p>"
              f"<ul><li><b>Kapital.</b> Vom kapitalstärksten Drittel sind nach 1936 noch {pct(TB[('toke','nagy')],'1936')} % nachweisbar, vom kapitalschwächsten nur {pct(TB[('toke','kicsi')],'1936')} %.</li>"
              f"<li><b>Branche</b> (nach 1936 nachweisbar): Druckgewerbe {pct(TB[('agazat','Nyomdaipar')],'1936')} %, Nahrungsmittelindustrie {pct(TB[('agazat','Malom-, sör-, cukor-, élelmiszeripar')],'1936')} %, Geldinstitute {pct(TB[('agazat','Pénzintézet')],'1936')} %, Eisen- und Maschinenindustrie {pct(TB[('agazat','Vas-, gép-, villamossági ipar')],'1936')} %, sonstige Industrie {pct(TB[('agazat','Egyéb ipar')],'1936')} %, Handel und Gemischtes {pct(TB[('agazat','Kereskedelem, vegyes')],'1936')} %.</li>"
              "<li><b>Häuser.</b> Im Häuserverzeichnis 1926 lassen sich 106 Häuser von 45 Gesellschaften, 1933 219 Häuser von 56 Gesellschaften zuordnen; die meisten gehörten der Ingatlanforgalmi és Építkezési Rt. (1933: 27), den Dreher-Brauereien (20), der Danubius Schiffs- und Maschinenfabrik (16) und der Ersten Budapester Dampfmühle (12).</li>"
              "<li><b>Leiter.</b> Die Telefonbücher nennen Person und Firma selten zusammen; für 32 Gesellschaften gibt es 35 geprüfte Verbindungen (1906: 7, 1917: 30), sichtbar im Datenblatt.</li></ul>"),
   cap='Die Punkte zeigen den Anteil der bis zum jeweiligen Zeitpunkt nachweisbaren Gesellschaften (in % der 585), nach Kapitaldritteln. Kapital ist das höchste Aktienkapital der Gesellschaft 1906–1909. Quellen: Telefonbücher 1917, 1929, 1936; Firmenverzeichnis 1921; Branchentelefonbuch 1941; notarielle Firmenreihe 1920–1944; Häuserverzeichnisse 1926, 1933.',
   srch='Auch die Aktiengesellschaften (1906–1909) sind nach Namen suchbar.'),
}
def svg(l):
    s = L[l]; X = [70, 190, 310, 430, 550]; xl = ['1906–09'] + s['ev']; Y = lambda v: 220 - v * 1.9
    ser = [('ossz', 'mind', s['all'], '#3a3a3a'), ('toke', 'nagy', s['big'], '#1f6fb4'), ('toke', 'kicsi', s['small'], '#c8641d')]
    g = [f'<svg viewBox="0 0 800 260" role="img" aria-label="{s["ttl"]}" style="width:100%;max-width:800px;font:12px Inter,system-ui,sans-serif">',
         f'<text x="10" y="16" font-weight="600" font-size="13">{s["ttl"]}</text>']
    for v in (0, 25, 50, 75, 100):
        g.append(f'<line x1="60" x2="560" y1="{Y(v)}" y2="{Y(v)}" stroke="#e4e4e4"/><text x="54" y="{Y(v)+4}" text-anchor="end" fill="#777">{v}</text>')
    g.append(f'<text x="14" y="130" transform="rotate(-90 14 130)" text-anchor="middle" fill="#777">{s["ytitle"]}</text>')
    for x, t in zip(X, xl): g.append(f'<text x="{x}" y="242" text-anchor="middle" fill="#555">{t}</text>')
    LAB = []
    for a, b, nm, col in ser:
        r = TB[(a, b)]; vals = [100] + [round(r[k] / r['n'] * 100, 1) for k in ('1917', '1929', '1936', '1941')]
        g.append(f'<polyline fill="none" stroke="{col}" stroke-width="2" points="{" ".join(f"{x},{Y(v)}" for x, v in zip(X, vals))}"/>')
        for x, v in zip(X, vals): g.append(f'<circle cx="{x}" cy="{Y(v)}" r="4" fill="{col}" stroke="#fff" stroke-width="2"><title>{nm}: {round(v)}%</title></circle>')
        LAB.append([Y(vals[-1])+4, f'{nm} · {round(vals[-1])}%', col])
    LAB.sort()
    for k in range(1, len(LAB)):
        if LAB[k][0] - LAB[k-1][0] < 15: LAB[k][0] = LAB[k-1][0] + 15
    for y, t, col in LAB: g.append(f'<text x="{X[-1]+12}" y="{y}" fill="{col}">{t}</text>')
    g.append('</svg>'); return ''.join(g)
FILES = {'hu': 'index.html', 'en': 'en/index.html', 'fr': 'fr/index.html', 'de': 'de/index.html'}
for l, fn in FILES.items():
    s = L[l]; h = open(S + fn, encoding='utf-8').read(); n0 = len(h)
    # 1) adatlap: továbbélés, vezetők, házak (a popup forrássora elé)
    m = re.search(r'(<table style="font-size:11px;margin-top:4px">.*?\$\{rows\}</table>)', h); assert m, l
    ins = ("${rtTov(t)}")
    h = h.replace(m.group(1), m.group(1) + ins, 1)
    # rtTov függvény + rtShow (kereső) az rtLoad elé
    fn_js = ("function rtTov(t){ const x=t[8]||{}; const ev=" + json.dumps(s['ev'], ensure_ascii=False) + "; let o='<div style=\"font-size:11px;margin-top:4px\"><span class=\"k\">" + s['tov'] + ":</span> '+(x.t||[]).map((v,j)=>ev[j]+': '+(v?'" + s['igen'] + "':'" + s['nem'] + "')).join(' · ')+'</div>';"
             " if(x.v&&x.v.length) o+='<div style=\"font-size:11px\"><span class=\"k\">" + s['vez'] + ":</span> '+x.v.map(v=>esc(v[1])+' ('+esc(v[2])+', '+v[0]+')').join('; ')+'</div>';"
             " if(x.h) o+='<div style=\"font-size:11px\"><span class=\"k\">" + s['haz'] + ":</span> '+Object.entries(x.h).map(([y,v])=>y+': '+v[0]+' " + s['hz'] + " ('+Object.entries(v[1]).sort((a,b)=>b[1]-a[1]).map(([k,n])=>k+'. " + s['ker'] + " '+n).join(', ')+')').join(' · ')+'</div>'; return o; }\n"
             "let RTIDX=null;\n"
             "async function rtShow(i){ await rtLoad(); const t=RT0.tetelek[i]; if(!t) return; const ll=t[0]!=null?[t[0],t[1]]:map.getCenter().toArray();"
             " if(t[0]!=null){ map.setFilter('rtp',['==',['get','i'],i]); setVis(['rtp'],true); map.moveLayer('rtp'); map.flyTo({center:ll,zoom:Math.max(map.getZoom(),15)}); }"
             " RTPOP(t,ll,t[0]==null?'<div class=\"muted\" style=\"font-size:10.5px\">" + s['nohely'] + "</div>':''); }\n")
    h = h.replace('async function rtLoad(){', fn_js + 'async function rtLoad(){', 1)
    # a kattintás-kezelő popupját függvénybe emeljük, hogy a kereső is használja
    m = re.search(r"(map\.on\('click','rtp',e=>\{ if\(VIEW!=='cegek-terkep'\) return; e\.originalEvent\._done=1; const t=RT0\.tetelek\[\+e\.features\[0\]\.properties\.i\];)(.*?)(popup\.setLngLat\(\[t\[0\],t\[1\]\]\)\.setHTML\(`)(.*?)(`\)\.addTo\(map\); \}\);)", h, re.S); assert m, l
    body, html = m.group(2), m.group(4); assert html.endswith('</div>'), l
    new = ("map.on('click','rtp',e=>{ if(VIEW!=='cegek-terkep'&&VIEW!=='varos') return; e.originalEvent._done=1; const t=RT0.tetelek[+e.features[0].properties.i]; RTPOP(t,[t[0],t[1]],''); });\n"
           "  RTPOP=(t,ll,extra)=>{" + body + "popup.setLngLat(ll).setHTML(`" + html[:-6] + "${extra}</div>`).addTo(map); };")
    h = h[:m.start()] + new + h[m.end():]
    h = h.replace('let RTIDX=null;', 'let RTIDX=null, RTPOP=null;', 1)
    # rácsnézetben a szűrő törlése
    h = h.replace("setVis(['rtp'],rtOn); if(rtOn) map.moveLayer('rtp'); }); const rc=", "map.setFilter('rtp',null); setVis(['rtp'],rtOn); if(rtOn) map.moveLayer('rtp'); }); const rc=", 1)
    h = h.replace("rc.onchange=()=>{ rtOn=rc.checked;", "rc.onchange=()=>{ rtOn=rc.checked; map.setFilter('rtp',null);", 1)
    # 2) kereső: részvénytársaság-találatok
    a = "box.innerHTML=(out.length||ph)?"
    assert a in h, l
    h = h.replace(a, ("let rh=''; if(RT0){ if(!RTIDX) RTIDX=RT0.tetelek.map(t=>fold(t[2]+' | '+(t[5]||''))+' |'); const ro=[]; for(let i=0;i<RTIDX.length&&ro.length<20;i++) if(re?re.test(RTIDX[i]):RTIDX[i].includes(q)) ro.push(i);"
                      " rh=ro.map(i=>{const t=RT0.tetelek[i]; return `<div data-r=\"${i}\">${esc(t[2])}<small>${esc(t[5]||'')}${t[5]?' · ':''}<span style=\"color:#1f6fb4;font-weight:600\">" + s['tag'] + "</span></small></div>`;}).join(''); } ph+=rh;\n  ") + a, 1)
    a = "document.getElementById('hits').onclick=e=>{const p=e.target.closest('[data-p]');"
    assert a in h, l
    h = h.replace(a, "document.getElementById('hits').onclick=e=>{const r=e.target.closest('[data-r]'); if(r){ rtShow(+r.dataset.r); return; } const p=e.target.closest('[data-p]');", 1)
    # RT0 előtöltése a városnézetben (a pcLoad mellé)
    assert h.count('pcLoad();') >= 1, l
    h = h.replace('pcLoad();', 'pcLoad(); rtLoad();', 1)
    # perp-szerű kattintás-ütközés: a rtp is blokkolja az utca-kattintást
    h = h.replace("map.queryRenderedFeatures(e.point,{layers:['perp']}).length)) return; tip.remove(); const id=e.features[0].properties.id; streetWin(id);",
                  "map.queryRenderedFeatures(e.point,{layers:['perp']}).length)||(map.getLayer('rtp')&&map.getLayoutProperty('rtp','visibility')==='visible'&&map.queryRenderedFeatures(e.point,{layers:['rtp']}).length)) return; tip.remove(); const id=e.features[0].properties.id; streetWin(id);", 1)
    # 3) szöveg + ábra a Cégállomány 1906 leírásában (a CSV-letöltés sora elé)
    m = re.search(r"(<p class=\"muted\">[^<]*<a href=\"(?:\.\./)?data/reszvenytarsasagok_1906_1909\.csv\" download>)", h); assert m, l
    blk = f"<h4>{s['h4']}</h4><p>{s['p']()}{svg(l)}<p class=\"abraal\">{s['cap']}</p>"
    h = h.replace(m.group(1), blk + m.group(1), 1)
    open(S + fn, 'w', encoding='utf-8').write(h); print(l, n0, '→', len(h))
