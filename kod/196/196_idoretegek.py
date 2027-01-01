# 196 – a 076 kiegészítve az 1945–47-es idősíkokkal (csak az új kötetek fájljait írja)
# 076 – idősík-rétegek általános építése (a 069–071 lépések összevonása tetszőleges számú kötetre)
# Bemenet: kötetenként geokódolt tételtábla; kimenet: data/elofizetok_<év>.json (a 1929-es kivételével), data/idoretegek.json
from rapidfuzz import process as rf_process, fuzz as rf_fuzz
import json, math, collections, re, unicodedata, sys
SITE = '/home/claude/work/site/data/'
K = {}; exec(open('/home/claude/w06/069_agazat_1906.py').read().split("T = json.load")[0], K)   # egységes kulcsszavas ágazati besorolás
besorol = K['besorol']
MAKRO_AG = [[0, 4, 6], [2, 14, 15, 16], [1, 7, 8, 10, 12, 18], [5, 9], [3], [11, 17], [13], [19, 20], [-1]]
makro = {a: i for i, g in enumerate(MAKRO_AG) for a in g}
E29 = json.load(open(SITE + 'elofizetok_1929.json'))
AG = E29['agazatok']

# ---------- kötetek ----------
KOTETEK = [
    dict(ev=1906, cimke='1906. november', forras='Távbeszélő hálózatok előfizetőinek … betűrendes névsora, 1906. november', szaknevsor=False, geo='/home/claude/w06/tetelek_1906_geo.json'),
    dict(ev=1917, cimke='1917', forras='A budapesti és a környékbeli távbeszélő-hálózatok … betűrendes névsora, 1917', szaknevsor=True, geo='/home/claude/w17/tetelek_1917_geo.json',
         megj='A szaknévsor (576–861. o.) még nincs feldolgozva; az ágazat a névben szereplő foglalkozásból becsült.'),
    dict(ev=1929, cimke='1929. május', forras='Budapesti távbeszélő-névsor, 1929. május (betűrendes rész és szaknévsor)', szaknevsor=True, geo=None),
    dict(ev=1936, cimke='1936. május', forras='Budapesti távbeszélő-névsor, 1936. május (betűrendes rész, 31–406. o.)', szaknevsor=True, geo='/home/claude/w36/tetelek_1936_geo.json',
         megj='Szövegréteg nélküli szkennelésből, saját OCR-rel (Tesseract, hun); a nevekben és címekben több az olvasási hiba. A szaknévsor (415–620. o.) még nincs feldolgozva.'),
    dict(ev=1945, cimke='1945. október (+ pótfüzet)', forras='Budapesti távbeszélő-névsor, 1945. október és pótfüzete (betűrendes rész)', szaknevsor=False, geo='/home/claude/w45/tetelek_1945_geo.json',
         megj='Az ostrom utáni első teljesebb névsor és pótfüzete együtt (a pótfüzet azonos hívószámú tétele felülírja az alapkötetét). Hungaricana szövegréteg nélküli szkenneléséből saját OCR-rel (006–007, 196). A hívószámok egy része központnév + rövid szám (pl. Teréz 79). A környékbeli települések (Újpest, Kispest stb.) tételei nincsenek a térképen.'),
    dict(ev=1946, cimke='1946. január (kumulált)', forras='Budapesti távbeszélő-névsor, 1945. október + pótfüzet + 1946. januári pótfüzet', szaknevsor=False, geo='/home/claude/w46/tetelek_1946_geo.json',
         megj='Kumulált állapot: az 1945. októberi kötet és két pótfüzete (az újabb azonos hívószámú tétel felülírja a korábbit). A megszűnt állomásokat a pótfüzetek nem jelölik, ezért az állapot felülbecsülhet. Saját OCR (196).'),
    dict(ev=1947, cimke='1947. január', forras='Budapesti távbeszélő-névsor, 1947. január (betűrendes rész, 27–228. o.)', szaknevsor=True, geo='/home/claude/w47/tetelek_1947_geo.json',
         megj='Saját OCR (006, 196); a szaknévsor (229–382. o.) nyers OCR-ben megvan, tételesen nincs feldolgozva. Az 1945 utáni utcanevek egy részét adatvezérelt konkordancia köti a mai nevekhez (109).'),
    dict(ev=1948, cimke='1948. március', forras='Budapesti távbeszélő-névsor, 1948. március (betűrendes rész, 29–326. o.)', szaknevsor=True, geo='/home/claude/w48/tetelek_1948_geo.json',
         megj='Saját OCR-rel feldolgozott szkennelés; az 1945 utáni utcaneveket csak részben lehetett mai névhez kötni (kézi konkordancia), ezért több cím maradt térkép nélkül. A szaknévsor (331–561. o.) még nincs feldolgozva.'),
    dict(ev=1949, cimke='1949. december', forras='Budapesti távbeszélő-névsor, 1949. december (betűrendes rész, 45–369. o.)', szaknevsor=True, geo='/home/claude/w49/tetelek_1949_geo.json',
         megj='Saját OCR-rel feldolgozott szkennelés; az 1945 utáni utcaneveket csak részben lehetett mai névhez kötni. A 29–44. oldali pótlást és a szaknévsort (377–558. o.) nem dolgoztuk fel.'),
    dict(ev=1950, cimke='1950. december', forras='Budapesti távbeszélő-névsor, 1950. december (betűrendes rész, 60–563. o.)', szaknevsor=False, geo='/home/claude/w50/tetelek_1950_geo.json',
         megj='Saját OCR-rel feldolgozott szkennelés; Nagy-Budapest 22 kerülettel (1950. január 1-jétől). A lapszéli hirdetéscsíkok miatt automatikus hasábfelismeréssel készült.'),
]
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode().replace('cz', 'c')

MAI = {}   # tétel-azonosító → mai utcanév (utcaszintű folytonossághoz, 105)
_U29 = {f['properties']['id']: f['properties'].get('mai') for f in json.load(open(SITE + 'utcak_1929.json'))['features']}
def rekordok(k):
    """egységes rekord: [lon, lat, név, jelleg, cím, tel, ágazat (állomásjelleg), rovat, házszámpontos, id, utca_id, foglalkozás-ágazat] + kulcsszavas ágazat"""
    if k['ev'] == 1929:
        for t in E29['tetelek']:
            if t[10] is not None and t[10] >= 0 and t[8] and _U29.get(t[10]): MAI[t[9]] = _U29[t[10]]
        return [(t, besorol(t[3] or t[2] or '')[0]) for t in E29['tetelek']]
    T = json.load(open(k['geo'])); out = []
    for i, t in enumerate(T):
        if t['szakasz'] != 'budapest' or not t.get('lat'): continue
        a, kw = besorol(t['teljes_nev'])
        cim = (t['kerulet_geo'] + '. ' if t['kerulet_geo'] else '') + (t.get('cim_jav') or t['cim'])   # 102: OCR-javított utcanév
        rec = [round(t['lon'], 5), round(t['lat'], 5), t['teljes_nev'], '', cim, t['szam'], a, ('becsült: ' + kw) if a >= 0 else '',
               1 if t['geo_pontossag'] == 'hazszam' else 0, f"{k['ev']}-{t['oldal']:04d}-{i:05d}", -1, besorol(t['teljes_nev'], lakas=False)[0]]   # [11] foglalkozás-ágazat (148)
        if t.get('mai_utca') and t.get('geo_pontossag') == 'hazszam': MAI[rec[9]] = t['mai_utca']
        out.append((rec, a))
    return out

UJ = {1945, 1946, 1947}   # 196: csak az új kötetek fájljai íródnak; a régiek (javítások, szaknévsori kapcsolás) változatlanok
R = {k['ev']: rekordok(k) for k in KOTETEK}
for k in KOTETEK:
    if k['ev'] in UJ:
        json.dump(dict(agazatok=AG, mezok=E29['mezok'], tetelek=[r for r, a in R[k['ev']]], ev=k['ev']),
                  open(SITE + f"elofizetok_{k['ev']}.json", 'w'), ensure_ascii=False, separators=(',', ':'))
    k['fajl'] = f"data/elofizetok_{k['ev']}.json"; k['tetel'] = len(R[k['ev']])

# ---------- összekötés (név) ----------
PREF = re.compile(r'^(?:(?:özv|dr|ifj|id|br|báró|gróf|gr)\.?,?\s+)+', re.I)
STOPW = {'es', 'tarsa', 'tarsai', 'fia', 'fiai', 'testverek', 'magyar', 'budapesti', 'rt', 'r', 't', 'a', 'az', 'kir', 'm', 'reszvenytarsasag', 'dr', 'ozv', 'ifj', 'czeg', 'ceg'}
def kulcs(n):
    n = PREF.sub('', (n or '').strip(" .,'\"„«»")).strip()
    n = re.split(r'\s+[–-]\s+|\(|,', n)[0]
    w = [x for x in re.findall(r'[a-z]+', fold(n)) if x not in STOPW and len(x) > 1]
    return ' '.join(w[:2]) if len(w) >= 2 else None
def tav(a, b): return math.hypot((a[0] - b[0]) * 111320 * math.cos(math.radians(47.5)), (a[1] - b[1]) * 111320)

CELLA = int(__import__("os").environ.get("CELLA", 200))   # cellaméret méterben (100 óta: egységes EOV-rács, 50/100/200/500 m)
from pyproj import Transformer
_F = Transformer.from_crs(4326, 23700, always_xy=True).transform; _B = Transformer.from_crs(23700, 4326, always_xy=True).transform
def cell(lon, lat):
    x, y = _F(lon, lat); return f'{int(x // CELLA)},{int(y // CELLA)}'
def _poli(k):
    a, b = map(int, k.split(',')); x0, y0 = a * CELLA, b * CELLA
    cs = [[round(v, 6) for v in _B(x, y)] for x, y in ((x0, y0), (x0 + CELLA, y0), (x0 + CELLA, y0 + CELLA), (x0, y0 + CELLA))]; return [cs + [cs[0]]]
def par(A, B):
    idx = collections.defaultdict(list)
    for j, (r, a) in enumerate(R[B]):
        kk = kulcs(r[2] or r[3])
        if kk: idx[kk].append(j)
    buck = collections.defaultdict(list)
    for kk in idx: buck[kk[:3]].append(kk)
    ku = collections.defaultdict(collections.Counter)
    ki = collections.defaultdict(collections.Counter); be = collections.Counter(); st = collections.Counter()
    kl = collections.defaultdict(collections.Counter); kc = collections.defaultdict(collections.Counter); sg = {'lak': collections.Counter(), 'ceg': collections.Counter()}
    for r, a in R[A]:
        kk = kulcs(r[2] or r[3]); c = idx.get(kk, []) if kk else []
        if kk and not c:                     # OCR-tűrés: közel azonos névkulcs ugyanabban a 3 betűs csoportban (rapidfuzz ≥ 90)
            m = rf_process.extractOne(kk, buck.get(kk[:3], []), scorer=rf_fuzz.ratio, score_cutoff=90)
            if m: c = idx[m[0]]
        if not c or len(c) > 6: k = 'nincs'
        else:
            j = min(c, key=lambda j: tav(r[:2], R[B][j][0][:2])); d = tav(r[:2], R[B][j][0][:2])
            k = 'marad' if d <= 100 else ('kozel' if d <= 1000 else 'tavol'); be[cell(*R[B][j][0][:2])] += 1
        ki[cell(r[0], r[1])][k] += 1; st[k] += 1
        if MAI.get(r[9]): ku[MAI[r[9]]][k] += 1
        g = 'ceg' if a >= 0 else 'lak'                 # ágazatba sorolt (cég, szakma) vagy besorolatlan (főként lakás)
        (kc if g == 'ceg' else kl)[cell(r[0], r[1])][k] += 1; sg[g][k] += 1
    return dict(ki={c: dict(v) for c, v in ki.items()}, ki_lak={c: dict(v) for c, v in kl.items()}, ki_ceg={c: dict(v) for c, v in kc.items()},
                ki_utca={u: dict(v) for u, v in ku.items()}, osszes={'mind': dict(st), 'lak': dict(sg['lak']), 'ceg': dict(sg['ceg'])}, be=dict(be),
                modszer='név (vezetéknév + utónév / cégnév első két érdemi szava) egyezése; ≤ 6 jelölt esetén a legközelebbi cím'), dict(st)
evek = [k['ev'] for k in KOTETEK]
parok = [(evek[i], evek[i + 1]) for i in range(len(evek) - 1)] + ([(evek[0], evek[-1])] if len(evek) > 2 else [])
parok.insert(parok.index((1947, 1948)), (1936, 1948))   # 196: a korábbi 1936→1948 pár megmarad
PAR = {}; PST = {}
for A, B in parok:
    PAR[f'{A}-{B}'], PST[f'{A}-{B}'] = par(A, B)

# ---------- cellák ----------
C = collections.defaultdict(lambda: {str(e): {'n': 0, 'm': [0] * 9} for e in evek})
for e in evek:
    for r, a in R[e]:
        c = C[cell(r[0], r[1])][str(e)]; c['n'] += 1; c['m'][makro.get(a, 8)] += 1
feat = []
for k, v in C.items():
    if max(x['n'] for x in v.values()) < 1: continue   # 200 m-nél minden cella marad, hogy a városi összesítés ne torzuljon
    feat.append({'type': 'Feature', 'id': len(feat), 'properties': {'k': k, 'r': v}, 'geometry': {'type': 'Polygon', 'coordinates': _poli(k)}})
json.dump({p: v.pop('ki_utca') for p, v in PAR.items()}, open(SITE + 'utca_folytonossag.json', 'w'), ensure_ascii=False, separators=(',', ':'))
RET = [{kk: k[kk] for kk in ('ev', 'cimke', 'fajl', 'tetel', 'forras', 'szaknevsor', 'megj') if kk in k} for k in KOTETEK]
json.dump(dict(retegek=RET, osszes={str(e): len(R[e]) for e in evek}, makro_agazat=MAKRO_AG,
               agazat_modszer='egységes kulcsszavas besorolás a foglalkozásnevekből minden évre (069), hogy az évek összevethetők legyenek',
               parok=PAR, cellak={'type': 'FeatureCollection', 'features': feat}),
          open(SITE + ('racs/idoretegek_%d.json' % CELLA if __import__('os').environ.get('CELLA') else 'idoretegek.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
osz = {e: [sum(f['properties']['r'][str(e)]['m'][g] for f in feat) for g in range(9)] for e in evek}
ker = {}
for e in evek:
    cc = collections.Counter((re.match(r'(X|IX|VIII|VII|VI|V|IV|III|II|I)\.', r[4]) or [None, '?'])[1] for r, a in R[e]); n = sum(cc.values())
    ker[e] = {k: round(100 * v / n, 1) for k, v in cc.items()}
json.dump(dict(cellak=len(feat), tetel={e: len(R[e]) for e in evek}, makro=osz, parok=PST, kerulet_szazalek=ker), open('/home/claude/work/v47/196_076_stat.json', 'w'), ensure_ascii=False, indent=1)
print(len(feat), 'cella;', {e: len(R[e]) for e in evek}); print(PST)
for e in evek: print(e, [round(100 * x / len(R[e])) for x in osz[e]])
