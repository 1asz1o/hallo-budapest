# B009 – Bűnös város: színezés 1919-es szerep szerint; a felugró ablakban szerep és munkahely/intézmény
# Használat: python B009_honlap_szerepek.py <08_honlap mappa vagy egy hallo-budapest mappa szülője>
import sys, os, json
ROOT = sys.argv[1]
SZIN = ['#b2182b', '#ef6548', '#67000d', '#2166ac', '#e6ab02', '#a6761d', '#66a61e', '#7570b3', '#e7298a', '#1b9e77', '#984ea3', '#525252', '#bdbdbd']
T = {
 'hu': dict(szinez='Színezés', sz_kat='ügytípus szerint', sz_sz='1919-es szerep szerint (az ügyleírásból)', szerep='1919-es szerep', munk='Munkahely, intézmény',
            leg='Vádlottak 1919-es szerep szerint', nincs='Ebben az időszakban nincs 1919-es szerephez kötött ügy.',
            szerepek=['vöröskatona', 'vörösőr', 'különítményes (Cserny, Szamuely, Bandl)', 'házbizalmi', 'munkástanácstag', 'üzemi vezető (termelőbiztos)', 'szakszervezeti bizalmi',
                      'politikai megbízott, nyomozó', 'forradalmi törvényszék', 'népbiztossági alkalmazott', 'iskola, közoktatás', 'pártszervező, agitátor', 'egyéb 1919-es szerep'],
            megj='A szerep az ügyleírás kulcsszavaiból adódik (például „… Vöröskatona ellen”, „Házbizalmi ellen”); a besorolás alsó becslés. Szerep szerint színezve csak a szerephez köthető ügyek pontjai látszanak.', loc='hu-HU'),
 'en': dict(szinez='Colour by', sz_kat='type of case', sz_sz='role in 1919 (from the case description)', szerep='Role in 1919', munk='Workplace, institution',
            leg='Defendants by role in 1919', nincs='No case linked to a 1919 role in this period.',
            szerepek=['Red Army soldier', 'Red Guard', 'detachment member (Cserny, Szamuely, Bandl)', 'house trustee', 'workers’ council member', 'factory manager (production commissar)',
                      'trade-union shop steward', 'political commissioner, investigator', 'revolutionary tribunal', 'People’s Commissariat employee', 'school, education', 'party organiser, agitator', 'other 1919 role'],
            megj='The role is derived from keywords of the case description (e.g. “… against a Red Army soldier”, “against a house trustee”); the classification is a lower bound. When coloured by role, only points of cases linked to a role are shown.', loc='en-GB'),
 'de': dict(szinez='Einfärbung', sz_kat='nach Art des Verfahrens', sz_sz='nach Rolle 1919 (aus der Fallbeschreibung)', szerep='Rolle 1919', munk='Arbeitsplatz, Institution',
            leg='Angeklagte nach Rolle 1919', nincs='In diesem Zeitraum gibt es keine Verfahren mit einer Rolle von 1919.',
            szerepek=['Rotarmist', 'Rotgardist', 'Mitglied einer Sondertruppe (Cserny, Szamuely, Bandl)', 'Hausvertrauensmann', 'Arbeiterratsmitglied', 'Betriebsleiter (Produktionskommissar)',
                      'gewerkschaftlicher Vertrauensmann', 'politischer Beauftragter, Ermittler', 'Revolutionstribunal', 'Angestellter eines Volkskommissariats', 'Schule, Unterricht', 'Parteiorganisator, Agitator', 'sonstige Rolle 1919'],
            megj='Die Rolle ergibt sich aus Schlüsselwörtern der Fallbeschreibung (z. B. „… gegen Rotarmist“, „gegen Hausvertrauensmann“); die Zuordnung ist eine Untergrenze. Bei Einfärbung nach Rolle werden nur Punkte von Verfahren mit Rolle gezeigt.', loc='de-DE'),
 'fr': dict(szinez='Coloration', sz_kat='par type d’affaire', sz_sz='par rôle en 1919 (d’après la description)', szerep='Rôle en 1919', munk='Lieu de travail, institution',
            leg='Accusés par rôle en 1919', nincs='Aucune affaire liée à un rôle de 1919 pour cette période.',
            szerepek=['soldat de l’Armée rouge', 'garde rouge', 'membre d’un détachement (Cserny, Szamuely, Bandl)', 'délégué d’immeuble', 'membre d’un conseil ouvrier', 'directeur d’usine (commissaire à la production)',
                      'délégué syndical', 'commissaire politique, enquêteur', 'tribunal révolutionnaire', 'employé d’un commissariat du peuple', 'école, enseignement', 'organisateur, agitateur', 'autre rôle de 1919'],
            megj='Le rôle est déduit de mots-clés de la description (p. ex. « … contre un soldat de l’Armée rouge », « contre un délégué d’immeuble ») ; le classement est une borne inférieure. En coloration par rôle, seuls les points des affaires liées à un rôle sont affichés.', loc='fr-FR'),
}
def patch(path, lang):
    t = T[lang]; s = open(path, encoding='utf-8').read()
    if 'BVT2' in s: print('már javítva', path); return
    J = lambda x: json.dumps(x, ensure_ascii=False)
    R = [
     ("let BV=null, BUNEV='1919–1920', BVMOD='pont'; const BVKI=new Set();",
      "let BV=null, BUNEV='1919–1920', BVMOD='pont'; const BVKI=new Set();\nlet BVSZ='kat'; const BVSKI=new Set(); const BVSZSZIN=" + J(SZIN) + "; const BVT2=" + J(t) + ";"),
     ("properties:{i,k:p[3],q:p[4]}", "properties:{i,k:p[3],q:p[4],s:(p[10]??-1)}"),
     ("const flt=()=>{ map.setFilter('bv',['!',['in',['get','k'],['literal',[...BVKI]]]]); map.setFilter('bv-heat',['!',['in',['get','k'],['literal',[...BVKI]]]]);",
      "const flt=()=>{ const F=BVSZ==='szerep'?['all',['>=',['get','s'],0],['!',['in',['get','s'],['literal',[...BVSKI]]]]]:['!',['in',['get','k'],['literal',[...BVKI]]]]; map.setFilter('bv',F); map.setFilter('bv-heat',F);\n    map.setPaintProperty('bv','circle-color',BVSZ==='szerep'?['match',['get','s'],...BVSZSZIN.flatMap((c,k)=>[k,c]),'#999']:['match',['get','k'],...BVSZIN.flatMap((c,k)=>[k,c]),'#999']);"),
     ("  document.getElementById('ctrl').innerHTML=`<div class=\"sect\"><h3>${BVT.ctrl_h}</h3>",
      "  if(BVSZ==='szerep'){ const ds={}; fp.features.forEach(f=>{ if(f.properties.s>=0) ds[f.properties.s]=(ds[f.properties.s]||0)+1; });\n"
      "    l.innerHTML=`<b>${BVT2.leg}, ${nev}</b><div class=\"muted\" style=\"margin-bottom:3px\">${BVT.legk}</div>`+(Object.keys(ds).length?BVT2.szerepek.map((x,k)=>ds[k]?`<div class=\"chk mlt\" data-bs=\"${k}\" style=\"cursor:pointer;${BVSKI.has(k)?'opacity:.35;text-decoration:line-through':''}\"><span style=\"display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px;vertical-align:-1px;background:${BVSZSZIN[k]}\"></span>${esc(x)} <span class=\"muted\">${ds[k].toLocaleString(BVT2.loc)}</span></div>`:'').join(''):`<div class=\"muted\">${BVT2.nincs}</div>`)+`<div class=\"muted\" style=\"margin-top:4px\">${BVT.halv}</div>`;\n"
      "    l.querySelectorAll('[data-bs]').forEach(e=>e.onclick=()=>{ const k=+e.dataset.bs; BVSKI.has(k)?BVSKI.delete(k):BVSKI.add(k); viewBunos(); }); }\n"
      "  document.getElementById('ctrl').innerHTML=`<div class=\"sect\"><h3>${BVT.ctrl_h}</h3>"),
     ("<p class=\"muted\">${BVT.ctrl_p}</p></div>`;",
      "<p class=\"muted\">${BVT.ctrl_p}</p></div><div class=\"sect\"><h3>${BVT2.szinez}</h3><label class=\"chk\"><input type=\"radio\" name=\"bvsz\" value=\"kat\" ${BVSZ==='kat'?'checked':''}> ${BVT2.sz_kat}</label><label class=\"chk\"><input type=\"radio\" name=\"bvsz\" value=\"szerep\" ${BVSZ==='szerep'?'checked':''}> ${BVT2.sz_sz}</label><p class=\"muted\">${BVT2.megj}</p></div>`;\n"
      "  document.querySelectorAll('input[name=bvsz]').forEach(i=>i.onchange=()=>{ BVSZ=i.value; viewBunos(); });"),
     ("<div><span class=\"k\">${BVT.ev}:</span> ${p[2]}</div>",
      "<div><span class=\"k\">${BVT.ev}:</span> ${p[2]}</div>${p[10]>=0?`<div><span class=\"k\">${BVT2.szerep}:</span> ${esc(BVT2.szerepek[p[10]])}</div>`:''}${p[11]&&BV.munk&&BV.munk[p[11]]?`<div><span class=\"k\">${BVT2.munk}:</span> ${esc(BV.munk[p[11]])}</div>`:''}"),
    ]
    for a, b in R:
        c = s.count(a)
        if c != 1: sys.exit(f'HIBA {path}: {a[:70]} {c}x')
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)
for root in [r for r in ('hallo-budapest', 'hallo-budapest_belso') if os.path.isdir(os.path.join(ROOT, r))]:
    for lang in ('hu', 'en', 'de', 'fr'):
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        if os.path.exists(p): patch(p, lang)
