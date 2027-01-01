"""B019 – Bűnös város fül: a kerületi arány (1000 lakosra) 1928–1944 és 1945–1949 időszakra is, a 14 kerületes beosztáson.
Használat: python B019_honlap.py <honlap gyökér>"""
import os, sys, json
ROOT = sys.argv[1]
T4 = {'hu': 'Népesség: 1928–1944 – az 1930-as népszámlálás és az 1941-es népesség átlaga; 1945–1949 – az 1949-es népesség (14 kerület, I–XIV.). Az 1941-es és 1949-es kerületi számok becslések az 1960-as népszámlálás kerületrészenkénti visszatekintő táblájából. A vádlottak a lakcímük kerülete szerint, a térképre nem tett címekkel együtt.',
      'en': 'Population: 1928–1944 – mean of the 1930 census and the 1941 population; 1945–1949 – the 1949 population (14 districts, I–XIV). The 1941 and 1949 district figures are estimates built from the retrospective sub-district table of the 1960 census. Defendants counted by the district of their address, including addresses not placed on the map.',
      'de': 'Bevölkerung: 1928–1944 – Mittel aus der Volkszählung 1930 und der Bevölkerung 1941; 1945–1949 – Bevölkerung 1949 (14 Bezirke, I–XIV). Die Bezirkszahlen für 1941 und 1949 sind Schätzungen aus der rückblickenden Tabelle der Volkszählung 1960 nach Bezirksteilen. Angeklagte nach dem Bezirk ihrer Adresse, einschließlich nicht kartierter Adressen.',
      'fr': 'Population : 1928–1944 – moyenne du recensement de 1930 et de la population de 1941 ; 1945–1949 – population de 1949 (14 arrondissements, I–XIV). Les chiffres de 1941 et 1949 par arrondissement sont des estimations tirées du tableau rétrospectif par quartier du recensement de 1960. Prévenus comptés selon l’arrondissement de leur adresse, y compris les adresses non cartographiées.'}
EDITS = [
 ("let BVK=null, BVKER=null, BVKERG=null;", "let BVK=null, BVKER=null, BVKERG=null, BVKERG14=null;"),
 ("if(!BVKERG) BVKERG=await fetch(PREF+'data/keruletek_1929_becsult.json').then(r=>r.json());",
  "if(!BVKERG) BVKERG=await fetch(PREF+'data/keruletek_1929_becsult.json').then(r=>r.json()); if(!BVKERG14) BVKERG14=await fetch(PREF+'data/keruletek_1945.json').then(r=>r.json());"),
 ("if(on&&sz&&BVKERG){", "const G=sz&&sz.k14?BVKERG14:BVKERG; if(on&&sz&&G){"),
 ("BVKERG.features.map(f=>{ const k=f.properties.kerulet_1929,", "G.features.map(f=>{ const k=f.properties.kerulet_1929||f.properties.kerulet,"),
 ("${BVT3.kerforr}</div>`; },0);", "${sz.k14?BVT4:BVT3.kerforr}</div>`; },0);"),
]
def patch(path, lang):
    s = open(path, encoding='utf-8').read()
    if 'BVKERG14' in s: print('már foltozva', path); return
    for a, b in EDITS:
        if s.count(a) != 1: raise SystemExit(f'horgony {s.count(a)}x: {a[:60]} – {path}')
    for a, b in EDITS: s = s.replace(a, b)
    s = s.replace("let BVK=null,", f"const BVT4={json.dumps(T4[lang], ensure_ascii=False)};\nlet BVK=null,", 1)
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)
for root in ('hallo-budapest', 'hallo-budapest_belso'):
    for lang in ('hu', 'en', 'de', 'fr'):
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        if os.path.exists(p): patch(p, lang)
