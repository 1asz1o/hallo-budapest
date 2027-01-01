"""B005 – (B004 + vádlottnevek) a honlap „Bűnös város” fülének adatfájlja (data/bunos_varos.json) a B003 táblákból."""
import csv, json, collections, sys
SRC = '/home/claude/bunugy/out'
U = {r['id']: r for r in csv.DictReader(open(f'{SRC}/B003_ugy.csv', encoding='utf-8-sig'))}
KAT = ['politikai_1919', 'politikai', 'sajto_becsulet', 'gazdasagi', 'vagyon_elleni', 'szemely_elleni', 'nepbirosag_igazolas', 'egyeb', 'ismeretlen']
PONT = ['hazszam', 'hazszam_kozeli', 'utca_kozep']
SZ = [('1890–1918', 1890, 1918), ('1919–1920', 1919, 1920), ('1921–1927', 1921, 1927), ('1928–1944', 1928, 1944), ('1945–1949', 1945, 1949)]
jog, fog, jelz, nev = {}, {}, {}, {}
def idx(d, v):
    v = (v or '').strip()
    if v not in d: d[v] = len(d)
    return d[v]
P = []; osszes = collections.Counter(); ossz_kat = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(f'{SRC}/B003_ugy_szemely_geo.csv', encoding='utf-8-sig')):
    if not r['ev'].isdigit(): continue
    e = int(r['ev'])
    if not 1890 <= e <= 1949: continue
    sz = next(s for s, a, b in SZ if a <= e <= b)
    osszes[sz] += 1; ossz_kat[sz][r['kategoria']] += 1
    if not r['lat']: continue
    fg = r['foglalkozas'] if 'védett' not in r['foglalkozas'] else ''
    P.append([round(float(r['lon']), 5), round(float(r['lat']), 5), e, KAT.index(r['kategoria']), PONT.index(r['geo_pontossag']),
              idx(jog, r['jogcim'][:120]), idx(fog, fg[:80]), int(r['id']), idx(jelz, U[r['id']]['jelzet']), idx(nev, '' if 'védett' in r['nev'] else r['nev'][:120])])
geo = collections.Counter(next(s for s, a, b in SZ if a <= p[2] <= b) for p in P)
out = {'kat': KAT, 'pont': PONT, 'szeletek': [[s, a, b] for s, a, b in SZ],
       'osszes': osszes, 'geo': geo, 'osszes_kat': ossz_kat,
       'jog': list(jog), 'fog': list(fog), 'jelzet': list(jelz), 'nev': list(nev), 'p': P}
json.dump(out, open('bunos_varos.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(P), dict(osszes), dict(geo))
