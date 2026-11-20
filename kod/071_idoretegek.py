# 071 – idősíkok a honlapra: 1906-os előfizetői réteg + rétegfüggetlen változási cellák (500 m) + 1906→1929 folytonosság
# Bővíthető: újabb kötet = új elem a RETEGEK listában (elofizetok_<ev>.json azonos mezőkkel), a cellák és a párok újraszámolódnak.
import json, math, collections, re, importlib.util
SITE = '/home/claude/work/site/data/'
src = open('/home/claude/w06/069_agazat_1906.py').read().split("T = json.load")[0]
K = {}; exec(src, K)                                   # egységes kulcsszavas ágazati besorolás (minden évre ugyanaz)
MAKRO_AG = [[0, 4, 6], [2, 14, 15, 16], [1, 7, 8, 10, 12, 18], [5, 9], [3], [11, 17], [13], [19, 20], [-1]]
makro = {a: i for i, g in enumerate(MAKRO_AG) for a in g}

# ---------- 1. az 1906-os réteg a honlap formátumában ----------
E29 = json.load(open(SITE + 'elofizetok_1929.json'))
T = json.load(open('/home/claude/w06/tetelek_1906_geo.json'))
tet = []
for i, t in enumerate(T):
    if t['szakasz'] != 'budapest' or not t.get('lat'): continue
    cim = (t['kerulet_geo'] + '. ' if t['kerulet_geo'] else '') + t['cim']
    tet.append([round(t['lon'], 5), round(t['lat'], 5), t['teljes_nev'], '', cim, t['szam'], t['agazat'],
                ('becsült: ' + t['agazat_kulcsszo']) if t['agazat'] >= 0 else '', 1 if t['geo_pontossag'] == 'hazszam' else 0,
                f"1906-{t['oldal']:04d}-{i:05d}", -1])
E06 = dict(agazatok=E29['agazatok'], mezok=E29['mezok'], tetelek=tet, ev=1906)
json.dump(E06, open(SITE + 'elofizetok_1906.json', 'w'), ensure_ascii=False, separators=(',', ':'))

# ---------- 2. rétegek ----------
def kulcsszo_agazat(t):            # 1906: már kulcsszavas; 1929: a 'jelleg' (foglalkozás) szövegéből ugyanazzal a szótárral
    if str(t[9]).startswith('1906'): return t[6]
    a, _ = K['besorol'](t[3] or t[2] or ''); return a
RETEGEK = [dict(ev=1906, cimke='1906. november', fajl='data/elofizetok_1906.json', tetel=len(tet), forras='Távbeszélő hálózatok előfizetőinek … betűrendes névsora, 1906. november', szaknevsor=False),
           dict(ev=1929, cimke='1929. május', fajl='data/elofizetok_1929.json', tetel=len(E29['tetelek']), forras='Budapesti távbeszélő-névsor, 1929. május (betűrendes rész és szaknévsor)', szaknevsor=True)]
DATA = {1906: E06['tetelek'], 1929: E29['tetelek']}

# ---------- 3. 500 m-es rács ----------
LAT0, LON0 = 47.40, 18.95; DLAT = 500 / 111320; DLON = 500 / (111320 * math.cos(math.radians(47.5)))
cell = lambda lon, lat: (int((lon - LON0) / DLON), int((lat - LAT0) / DLAT))
C = collections.defaultdict(lambda: {str(r['ev']): {'n': 0, 'm': [0] * 9} for r in RETEGEK})
for ev, tt in DATA.items():
    for t in tt:
        c = C[cell(t[0], t[1])][str(ev)]; c['n'] += 1; c['m'][makro.get(kulcsszo_agazat(t), 8)] += 1

# ---------- 4. folytonosság 1906 -> 1929 (070 összekötés) ----------
by29 = {t[9]: t for t in E29['tetelek']}
PAR = {}
ki = collections.defaultdict(collections.Counter); be = collections.Counter()
for t in T:
    if t['szakasz'] != 'budapest' or not t.get('lat'): continue
    c = cell(t['lon'], t['lat']); d = t.get('kapcs_tav_m')
    if t.get('kapcs_1929') and d is not None:
        k = 'marad' if d <= 100 else ('kozel' if d <= 1000 else 'tavol')
        t29 = by29[t['kapcs_1929']]; be[cell(t29[0], t29[1])] += 1
    else: k = 'nincs'
    ki[c][k] += 1
PAR['1906-1929'] = dict(ki={f'{a},{b}': dict(v) for (a, b), v in ki.items()}, be={f'{a},{b}': v for (a, b), v in be.items()},
                        modszer='név (vezetéknév + utónév / cégnév első két szava) egyezése; ≤ 6 jelölt esetén a legközelebbi; távolság a két cím között')

feat = []; tot = {str(r['ev']): sum(len(DATA[r['ev']]) for _ in [0]) for r in RETEGEK}
for (a, b), v in C.items():
    if max(x['n'] for x in v.values()) < 5: continue
    x0, y0 = LON0 + a * DLON, LAT0 + b * DLAT
    feat.append({'type': 'Feature', 'id': len(feat), 'properties': {'k': f'{a},{b}', 'r': v},
                 'geometry': {'type': 'Polygon', 'coordinates': [[[round(x0, 5), round(y0, 5)], [round(x0 + DLON, 5), round(y0, 5)], [round(x0 + DLON, 5), round(y0 + DLAT, 5)], [round(x0, 5), round(y0 + DLAT, 5)], [round(x0, 5), round(y0, 5)]]]}})
out = dict(retegek=RETEGEK, osszes={str(r['ev']): len(DATA[r['ev']]) for r in RETEGEK}, makro_agazat=MAKRO_AG,
           agazat_modszer='egységes kulcsszavas besorolás a foglalkozásnevekből minden évre (069), hogy az évek összevethetők legyenek',
           parok=PAR, cellak={'type': 'FeatureCollection', 'features': feat})
json.dump(out, open(SITE + 'idoretegek.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# összesítő a jelentéshez
m06 = [sum(f['properties']['r']['1906']['m'][i] for f in feat) for i in range(9)]
m29 = [sum(f['properties']['r']['1929']['m'][i] for f in feat) for i in range(9)]
kis = collections.Counter(); [kis.update(v) for v in ki.values()]
json.dump(dict(cellak=len(feat), makro1906=m06, makro1929=m29, folytonossag=dict(kis), tetel1906=len(tet)), open('/home/claude/w06/071_stat.json', 'w'), ensure_ascii=False, indent=1)
print(len(feat), 'cella; 1906 főcsoport', m06, '; 1929', m29, '; folytonosság', dict(kis))
