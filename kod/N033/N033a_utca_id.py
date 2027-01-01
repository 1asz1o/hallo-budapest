# N033a – a 108-as utcához rendelés újrafuttatása a végleges (N031) pontokon
# 108 – a nem 1929-es kötetek tételeinek hozzárendelése az utcavonalakhoz (utcak_1929.json), hogy az utcára kattintós lekérdezés minden idősíkban működjön
# Szabály: a tétel pontjához legközelebbi olyan utcaszakasz, amelynek neve (1929-es alak, változatai vagy mai neve) a tétel címében álló utcanévvel
# egyezik (ékezet, cz/c és típusjel nélkül; legfeljebb 2 betű eltérés), 80 m-en belül. Ha nincs ilyen, a tétel nem kap utcát (t[10] = -1).
# Ha a tétel utcaneve ismert (az 1929-es rétegben vagy ma létező) utcanév, csak pontos névegyezés számít (különben pl. Birs → Bíró, Ráday → Radna tévesen).
# Az átnevezési konkordancia (109) szerinti mai név is egyezésnek számít (pl. 1950: Sztálin-út → Andrássy út).
# Átnevezett utcák (pl. 1950: Sztálin út, Tolbuchin körút): a névvel nem egyező tételeket kerület + utcanév szerint csoportosítjuk; ha a csoport
# pontjainak legalább 60%-a ugyanahhoz a 25 m-en belüli szakaszhoz esik legközelebb, a csoport 80 m-en belüli pontjai azt a szakaszt kapják.
# A t[10] mezőt írja; az 1929-es kötethez nem nyúl. A 076 után, a 106/107 után futtatandó.
import json, re, unicodedata, collections
from rapidfuzz.distance import Levenshtein
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
from pyproj import Transformer
D = '/home/claude/N033/w/site/data/'
EVEK = (1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950)   # N033: minden év, a végleges (N031) pontokon
TR = Transformer.from_crs(4326, 23700, always_xy=True).transform
TIP = re.compile(r'[-\s]*(utcza|utca|u\.?|út|ut|útja|tér|tere|körút|krt\.?|köz|sor|sétány|fasor|rakpart|rkp\.?|part|lejtő|lépcső|dűlő|liget|park|telep|kert|udvar|árok|híd|hegy|ösvény)\.?$', re.I)
def torzs(x):
    x = (x or '').strip()
    x = re.sub(r'^[IVX]+\.\s*', '', x)                   # kerületjel
    x = re.sub(r'\s*\d.*$', '', x)                        # házszám és utána
    x = TIP.sub('', x.strip(' ,.-'))
    x = unicodedata.normalize('NFKD', x.lower()).encode('ascii', 'ignore').decode().replace('cz', 'c')
    return re.sub(r'[^a-z]', '', x)
U = json.load(open(D + 'utcak_1929.json'))['features']
import shapely
GEOM = [shapely.transform(shape(f['geometry']), lambda xy: __import__('numpy').column_stack(TR(xy[:, 0], xy[:, 1]))) for f in U]
NEV = [{torzs(f['properties']['nev']), torzs(f['properties'].get('mai') or '')} | {torzs(v) for v in f['properties'].get('valtozatok') or []} for f in U]
NEV = [{n for n in s if len(n) >= 3} for s in NEV]
FA = STRtree(GEOM)
# ismert utcanevek (az 1929-es réteg nevei és változatai + a mai OSM-utcanevek): ha a tétel utcaneve ismert név, csak pontos névegyezéssel kaphat szakaszt
ISMERT = set().union(*NEV)
for l in open('/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv', encoding='utf-8'):
    f = l.split('\t')
    if len(f) > 4 and f[0] != '@type' and f[4]: ISMERT.add(torzs(f[4]))
# átnevezési konkordancia (109): (kerület, korabeli név) → mai utca; a korabeli név törzséhez a mai név törzsét is elfogadjuk
KONK = collections.defaultdict(set)
try:
    for k, v in json.load(open('/home/claude/N033/w/code/109_konkordancia.json')).items():
        ker, nev = k.split('|', 1); KONK[(ker, torzs(nev))].add(torzs(v[0])); KONK[('', torzs(nev))].add(torzs(v[0]))
except FileNotFoundError: pass
import pandas as pd
_n=pd.read_csv('/home/claude/N033/N033_potty_athelyezes_naplo.csv',sep=';',dtype=str) if False else None
stat = {}
import csv
MOZG29=set()
for r in csv.DictReader(open('/home/claude/N033/N033_potty_athelyezes_naplo.csv',encoding='utf-8-sig'),delimiter=';'):
    if r.get('ev')=='1929': MOZG29.add(r.get('id') or r.get('site_id') or r.get('uj_id'))
for r in csv.DictReader(open('/home/claude/N033/N033r_bekebelezett_naplo.csv',encoding='utf-8-sig'),delimiter=';'):   # N033r: városterületre visszahelyezett 1929-es pontok
    if r['ev']=='1929' and r['eredmeny'].startswith('áthelyezve'): MOZG29.add(r['id'])
print('1929 mozgatott/új:',len(MOZG29))
for ev in EVEK:
    E = json.load(open(D + f'elofizetok_{ev}.json'))
    n = ok = 0
    REGI = {t[9]: t[10] for t in E['tetelek']}
    for t in E['tetelek']:
        if ev == 1929 and t[9] not in MOZG29: continue
        t[10] = -1
        if t[0] is None or t[1] is None: continue
        n += 1
        tz = torzs(t[4])
        if len(tz) < 3: continue
        ker = (re.match(r'^([IVX]+)\.', (t[4] or '').strip()) or [None, ''])[1]
        alt = KONK.get((ker, tz)) or KONK.get(('', tz)) or set()
        p = Point(TR(t[0], t[1]))
        jo = []
        for i in FA.query(p.buffer(80)):
            if any(tz == m or m in alt or (tz not in ISMERT and len(tz) >= 6 and Levenshtein.distance(tz, m) <= 2) for m in NEV[i]):
                jo.append((GEOM[i].distance(p), int(i)))
        if jo:
            d, i = min(jo)
            if d <= 80: t[10] = U[i]['properties']['id']; ok += 1
    # átnevezett utcák: csoportszintű többségi hozzárendelés
    CS = collections.defaultdict(list)
    for t in E['tetelek']:
        if t[10] == -1 and t[0] is not None and (ev != 1929 or t[9] in MOZG29):
            k = (re.match(r'^([IVX]+)\.', (t[4] or '').strip()) or [None, ''])[1], torzs(t[4])
            if len(k[1]) >= 3 and k[1] not in ISMERT: CS[k].append(t)   # ismert (ma is létező) név: nem rendeljük más nevű szakaszhoz
    atn = 0
    for k, ts in CS.items():
        if len(ts) < 3: continue
        szav = collections.Counter(); pts = []
        for t in ts:
            p = Point(TR(t[0], t[1])); pts.append(p)
            jel = [(GEOM[i].distance(p), int(i)) for i in FA.query(p.buffer(25))]
            if jel: szav[min(jel)[1]] += 1
        if not szav: continue
        i, db = szav.most_common(1)[0]
        if db >= 0.6 * len(ts):
            for t, p in zip(ts, pts):
                if GEOM[i].distance(p) <= 80: t[10] = U[i]['properties']['id']; ok += 1; atn += 1
    json.dump(E, open(D + f'elofizetok_{ev}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    valt = sum(1 for t in E['tetelek'] if REGI.get(t[9]) != t[10])
    stat[ev] = dict(terkepen=n, utcahoz_rendelve=ok, ebbol_atnevezett=atn, arany=round(ok / max(1, n), 3), utca_id_valtozott=valt)
print(json.dumps(stat, ensure_ascii=False)); json.dump(stat, open('/home/claude/N033/N033a_utca_id_stat.json','w'), indent=1)
