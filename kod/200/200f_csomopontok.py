# 200f – közlekedési csomópontok (Wikidata-koordináták, Q-azonosítóval) és ipar–távolság elemzés
import json, pickle, numpy as np, collections
W = json.load(open('/home/claude/work/net/200_wikidata_kozlekedes.json'))['results']['bindings']
def pt(label):
    c = [b for b in W if b['sLabel']['value'] == label]
    assert c, label
    lon, lat = map(float, c[0]['c']['value'][6:-1].split()); return dict(q=c[0]['s']['value'].rsplit('/', 1)[1], lon=lon, lat=lat)
HUBS = [  # név, Wikidata-címke, csoport, működés kezdete (a vizsgált időszakra vonatkozó óvatos becslés)
    ('Keleti pályaudvar', 'Budapest Keleti railway station', 'szemely', 1884),
    ('Nyugati pályaudvar', 'Budapest-Nyugati pályaudvar', 'szemely', 1877),
    ('Déli pályaudvar', 'Budapest-Déli pályaudvar', 'szemely', 1861),
    ('Józsefvárosi pályaudvar', 'Budapest-Józsefváros pályaudvar', 'teher', 1867),
    ('Ferencváros állomás', 'Q1000474', 'teher', 1860),
    ('Ferencváros rendező', 'Ferencváros Keleti rendező vasútállomás', 'teher', 1900),
    ('Kőbánya felső', 'Kőbánya felső vasútállomás', 'teher', 1870),
    ('Kőbánya-Teher', 'Kőbánya-Teher vasútállomás', 'teher', 1900),
    ('Rákosrendező', 'Rákosrendező vasútállomás', 'teher', 1890),
    ('Angyalföld állomás', 'Angyalföld vasútállomás', 'teher', 1900),
    ('Kelenföld', 'Budapest-Kelenföld railway station', 'teher', 1861),
    ('Filatorigát teherpályaudvar', 'Filatorigát teherpályaudvar', 'teher', 1900),
    ('Szabadkikötő (Csepel)', 'Budapesti Szabadkikötő', 'kikoto', 1928),
]
H = []
for n, l, g, e in HUBS:
    p = pt(l); H.append(dict(nev=n, csoport=g, kezdet=e, **p))
H.append(dict(nev='Közraktárak (Fővám tér)', csoport='kikoto', kezdet=1881, q='kézi', lon=19.0625, lat=47.4842))  # a Közraktár utca rakpartja; kézi pont
json.dump(H, open('200f_csomopontok.json', 'w'), ensure_ascii=False, indent=1)
for h in H: print(h)
