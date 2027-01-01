# N031a – Történeti térképek fül: (1) az 1929-es pontréteg kapcsolójának eltávolítása;
# (2) az itt választott alaptérkép (és átlátszósága) minden fülön érvényes, a „Nincs” választás mindenütt kikapcsolja;
# (3) a MAPIRE-ajánlás (bevezető mondat és link) eltávolítása. Minden nyelv, nyilvános és belső változat.
import re, sys
L = {
 'hu': dict(nincs='Nincs – a honlap saját alaptérképe', nincs_s='Duna, főutak, kerülethatárok',
            megj='Az itt választott alaptérkép minden fülön érvényes; a „Nincs” választásával mindenütt kikapcsol.',
            mondat=r'Georeferált történeti Budapest-alaptérkép jelenleg.*?mezőbe beilleszthető\.',
            uj='Georeferált történeti térkép csempe- vagy WMS-címe a „Saját alaptérkép hozzáadása” mezőbe illeszthető be.'),
 'en': dict(nincs='None – the site’s own base map', nincs_s='Danube, main roads, district boundaries',
            megj='The base map chosen here applies on every tab; choosing “None” switches it off everywhere.',
            mondat=r'A georeferenced historical basemap of Budapest cannot.*?field\.',
            uj='The tile or WMS address of a georeferenced historical map can be pasted into the “Add your own basemap” field.'),
 'de': dict(nincs='Keine – die eigene Grundkarte der Seite', nincs_s='Donau, Hauptstraßen, Bezirksgrenzen',
            megj='Die hier gewählte Grundkarte gilt auf allen Reitern; mit „Keine“ wird sie überall ausgeschaltet.',
            mondat=r'Eine georeferenzierte historische Grundkarte von Budapest.*?eingefügt werden\.',
            uj='Die Kachel- oder WMS-Adresse einer georeferenzierten historischen Karte kann in das Feld „Eigene Grundkarte hinzufügen“ eingefügt werden.'),
 'fr': dict(nincs='Aucun – fond de carte propre au site', nincs_s='Danube, grands axes, limites d’arrondissement',
            megj='Le fond de carte choisi ici s’applique à tous les onglets ; « Aucun » le désactive partout.',
            mondat=r'Aucun fond historique géoréférencé de Budapest.*?de carte »\.',
            uj='L’adresse de tuiles ou WMS d’une carte historique géoréférencée peut être collée dans le champ « Ajouter son propre fond de carte ».'),
}
def patch(s, nyelv):
    t = L[nyelv]; n = {}
    def rep(old, new, kulcs, regex=False, count=1):
        nonlocal s
        if regex: s2, k = re.subn(old, new, s, count=count, flags=re.S)
        else: k = s.count(old); s2 = s.replace(old, new)
        assert k >= 1, (nyelv, kulcs); n[kulcs] = k; s = s2
    i = s.index('const TORTENETI_TERKEPEK = ['); j = s.index('];', i) + 2
    s = s[:j] + "\nlet ALAPT='', ALAPT_OP=.85;   // a Történeti térképek fülön választott alaptérkép – minden fülön érvényes\n" \
        "function alaptAlkalmaz(){ if(!map||!map.getLayer) return; TORTENETI_TERKEPEK.forEach(t=>{ const L='t_'+t.id; if(map.getLayer(L)){ setVis([L],t.id===ALAPT); map.setPaintProperty(L,'raster-opacity',ALAPT_OP); } }); }" + s[j:]
    rep("TORTENETI_TERKEPEK.forEach(t=>setVis(['t_'+t.id],false));", "alaptAlkalmaz();", 'reset')
    rep("${st.map(t=>`<div class=\"layerrow\"><input type=\"radio\" name=\"alat\" value=\"${t.id}\" ${t.url?'':'disabled'} ${t.aktiv&&t.url?'checked':''}>",
        f"<div class=\"layerrow\"><input type=\"radio\" name=\"alat\" value=\"\" ${{ALAPT?'':'checked'}}><div>{t['nincs']}<small>{t['nincs_s']}</small></div></div>"
        "${st.map(t=>`<div class=\"layerrow\"><input type=\"radio\" name=\"alat\" value=\"${t.id}\" ${t.url?'':'disabled'} ${t.id===ALAPT&&t.url?'checked':''}>", 'radio')
    rep(r'(<input class="rng" type="range" id="op" min="0" max="100") value="85"></label>',
        r'\1 value="${Math.round(ALAPT_OP*100)}"></label><p class="muted">' + t['megj'] + '</p>', 'op', regex=True)
    rep(r'<label class="chk"><input type="checkbox" id="ptson">[^<]*</label>', '', 'ptson_html', regex=True)
    rep("document.getElementById('ptson').onchange=e=>setVis(['pts'],e.target.checked);", '', 'ptson_js')
    rep("const sel=()=>{const v=(document.querySelector('[name=alat]:checked')||{}).value; st.forEach(t=>setVis(['t_'+t.id],t.id===v));};",
        "const sel=()=>{ ALAPT=(document.querySelector('[name=alat]:checked')||{}).value||''; alaptAlkalmaz(); };", 'sel')
    rep("document.getElementById('op').oninput=e=>st.forEach(t=>map.getLayer('t_'+t.id)&&map.setPaintProperty('t_'+t.id,'raster-opacity',e.target.value/100));",
        "document.getElementById('op').oninput=e=>{ ALAPT_OP=e.target.value/100; alaptAlkalmaz(); };", 'op_js')
    rep("st.forEach(t=>t.aktiv=false); st.push(", "ALAPT=id; st.push(", 'add')
    rep("map.addLayer({id:'t_'+id,type:'raster',source:'t_'+id,paint:{'raster-opacity':.85}},'duna-glow');",
        "map.addLayer({id:'t_'+id,type:'raster',source:'t_'+id,paint:{'raster-opacity':ALAPT_OP}},'duna-glow');", 'add_op')
    rep(t['mondat'], t['uj'], 'mapire_mondat', regex=True)
    rep(r'\s*<div class="layerrow"><div><a href="https://maps\.arcanum\.com/[^"]*"[^>]*>[^<]*</a><small>[^<]*</small></div></div>', '', 'mapire_link', regex=True)
    return s, n
if __name__ == '__main__':
    for v in ['hallo-budapest', 'hallo-budapest_belso']:
        for l, ny in [('', 'hu'), ('en/', 'en'), ('de/', 'de'), ('fr/', 'fr')]:
            p = f'/home/claude/N031/site/{v}/{l}index.html'
            s = open(p, encoding='utf-8').read(); s2, n = patch(s, ny)
            open(p, 'w', encoding='utf-8').write(s2); print(v, ny, n, 'ptson maradt:', s2.count('ptson'), 'MAPIRE maradt:', s2.count('MAPIRE'))
