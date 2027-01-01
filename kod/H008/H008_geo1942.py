# H008 – a H007-ben törölt koordinátájú 1942-es tételek (geo_pontossag = H007_torolve) újrahelyezése.
# 0. lépés: ha az utca + házszám az 1933-as táblában egyértelmű (más kerületben is – az 1942-es kötet 1942-es kerülethatárokat használ),
#    a kapcsolat is visszaáll (`cim_egyertelmu_H008`; biztos, ha az 1933-as háznak még nincs biztos párja).
# Címjegyzék: (kerület, utcanév-váz, első házszám) → koordináta, házszám pontosságú forrásokból:
#   1933-as ingatlan-címtár házai, valamint a geokódolt telefonkötetek 1929, 1936, 1948, 1949, 1950 (csak geo_pontossag = hazszam).
# Utcanév: pontos váz-egyezés, különben ugyanazon kerületben rapidfuzz ≥ 90 a legközelebbi vázra.
# Ha a házszám nincs meg: a legközelebbi azonos paritású házszám ugyanazon az utcán (legfeljebb ±6) → hazszam_kozeli, mint a 172b-ben.
import csv, re, sys, json, collections, unicodedata, statistics
from rapidfuzz import process, fuzz
C42, C33, OUT = sys.argv[1:4]; GEO = sys.argv[4:]
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
def vaz(u):
    u = re.sub(r'[\s\-]*(utca|uica|u\.|út|ut|útja|tér|ter|körút|korut|krt\.?|köz|koz|fasor|sor|rakpart|lejtő|sétány|dűlő|lépcső|park|híd|tere)\b.*$', '', (u or '').strip(), flags=re.I)
    return re.sub(r'[^a-z]', '', fold(u).replace('cz', 'c'))[:9]
hn1 = lambda h: (re.match(r'\d+', (h or '').strip()) or [None])[0]
IX = collections.defaultdict(list); SRC = collections.Counter()
A33 = {}; AD = collections.defaultdict(list)
for a in csv.DictReader(open(C33, encoding='utf-8-sig'), delimiter=';'):
    if a['tetel_tipus'] == 'ingatlan' and hn1(a['hazszam']): AD[(vaz(a['utca']), hn1(a['hazszam']))].append(a)
GX = collections.defaultdict(list)   # telefonkönyvi címek kerület nélkül, az egyértelműség vizsgálatához
for a in csv.DictReader(open(C33, encoding='utf-8-sig'), delimiter=';'):
    if a['tetel_tipus'] == 'ingatlan' and a['lat'] and a['geo_pontossag'] == 'hazszam' and hn1(a['hazszam']):
        IX[(a['kerulet'], vaz(a['utca']), hn1(a['hazszam']))].append((float(a['lat']), float(a['lon']), '1933'))
RC = re.compile(r'^(.*?)\s+(\d+)')
for f in GEO:
    rd = csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';')
    for r in rd:
        if 'geo_lat' in r:   # 1929
            if r.get('geo_pontossag') != 'hazszam' or not r.get('geo_lat'): continue
            ker, u, h, la, lo = r['kerulet'], r['utca'], r['hazszam'], r['geo_lat'], r['geo_lon']
        else:
            if r.get('geo_pontossag') != 'hazszam' or not r.get('lat'): continue
            m = RC.match(r.get('cim') or '')
            if not m: continue
            ker, u, h, la, lo = r['kerulet'], m.group(1), m.group(2), r['lat'], r['lon']
        if ker and hn1(h): IX[(ker, vaz(u), hn1(h))].append((float(la), float(lo), f.split('/')[-1][:20]))
        if ker and hn1(h): GX[(vaz(u), hn1(h))].append(ker)
UT = collections.defaultdict(set)
for (k, v, h) in IX: UT[k].add(v)
UT = {k: list(v) for k, v in UT.items()}
UTH = collections.defaultdict(set)
for (k, v, h) in IX: UTH[(k, v)].add(h)
R = list(csv.DictReader(open(C42, encoding='utf-8-sig'))); cols = list(R[0].keys())
st = collections.Counter()
BIZT = {r['haz1933'] for r in R if r.get('kapcs_biztos') == 'True'}
for r in R:
    if r.get('geo_pontossag') != 'H007_torolve': continue
    k, v, h = r['kerulet'], vaz(r['utca']), hn1(r['hazszam'])
    # 0) egyértelmű utca + házszám az 1933-as táblában (kerülethatáron át is): kapcsolat és hely visszaállítása
    E = AD.get((v, h), []) if h and v else []
    if len(E) == 1 and E[0]['lat']:
        a = E[0]; r['haz1933'] = a['haz_id']; r['kapcs_modszer'] = 'cim_egyertelmu_H008'
        r['kapcs_biztos'] = 'True' if a['haz_id'] not in BIZT else 'False'; BIZT.add(a['haz_id'])
        r['lat'], r['lon'], r['geo_pontossag'] = a['lat'], a['lon'], a['geo_pontossag'] or 'hazszam'; r['H007'] = (r['H007'] + ';H008_ujrakapcsolva').strip(';')
        st['ujrakapcsolva_1933_cim'] += 1; st['ujrakapcsolva_biztos'] += r['kapcs_biztos'] == 'True'; continue
    L = IX.get((k, v, h)) if h else None
    if not L and h and v and len(set(GX.get((v, h), []))) == 1:
        kk = GX[(v, h)][0]; L = IX.get((kk, v, h))
    if not L and h and v and UT.get(k):
        m = process.extractOne(v, UT[k], scorer=fuzz.ratio, score_cutoff=90)
        if m: L = IX.get((k, m[0], h))
    if L:
        la, lo = statistics.median(x[0] for x in L), statistics.median(x[1] for x in L)
        r['lat'], r['lon'] = f'{la:.6f}', f'{lo:.6f}'; r['geo_pontossag'] = 'hazszam'; r['H007'] = (r['H007'] + ';H008_geo').strip(';')
        st['ujrahelyezve'] += 1; SRC['1933' if any(x[2] == '1933' for x in L) else 'telefonkonyv'] += 1
    else:
        # szomszédos házszám ugyanazon az utcaoldalon (azonos paritás, legfeljebb ±6) – a 172b „hazszam_kozeli” szintje
        vv = v if (k, v) in UTH else (process.extractOne(v, UT.get(k, []), scorer=fuzz.ratio, score_cutoff=90) or [None])[0] if v else None
        best = None
        if h and vv and (k, vv) in UTH:
            for hh in UTH[(k, vv)]:
                d = abs(int(hh) - int(h))
                if d and d <= 6 and d % 2 == 0 and (best is None or d < best[0]): best = (d, hh)
        if best:
            L = IX[(k, vv, best[1])]
            la, lo = statistics.median(x[0] for x in L), statistics.median(x[1] for x in L)
            r['lat'], r['lon'] = f'{la:.6f}', f'{lo:.6f}'; r['geo_pontossag'] = 'hazszam_kozeli'; r['H007'] = (r['H007'] + ';H008_geo_kozeli').strip(';')
            st['ujrahelyezve_szomszed'] += 1
        else: st['nem_helyezheto'] += 1
with open(OUT + '172_ingatlanok_1942.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(R)
S = dict(st, forras=dict(SRC)); print(S); json.dump(S, open(OUT + 'H008_geo1942_stat.json', 'w'), ensure_ascii=False, indent=1)
