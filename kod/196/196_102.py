# 102 – OCR-hibás utcanevek javítása topográfiai összevetéssel
# Elv: a mai utcához (OSM) kötött tételek korabeli utcaneveit utcánként csoportosítjuk; a hasonló alakok (OCR-változatok) közül
# a kötetben leggyakoribb, illetve az összes kötetben leggyakoribb nyomtatott alak a helyes. Így a korabeli helyesírás
# (pl. Benczur-utca, Zrinyi-utca) megmarad, csak az egyedi olvasási hibák (Kírály-utca, Józset-körút) javulnak.
# Térképre nem került tételeknél: ha a név ≥ 90%-ban egyezik a kötet egy biztos (≥ 5 előfordulású) utcanevével, azonos utcatípussal, javítjuk.
# Kimenet: a geokódolt tételtáblákban új mezők: utca_jav, cim_jav, utca_jav_mod; jelentés: 102_utcanev_javitas_<év>.csv
import json, collections, re, unicodedata, csv, sys
from rapidfuzz import fuzz, process
GEO = {1906: '/home/claude/w06/tetelek_1906_geo.json', 1917: '/home/claude/w17/tetelek_1917_geo.json', 1936: '/home/claude/w36/tetelek_1936_geo.json',
       1948: '/home/claude/w48/tetelek_1948_geo.json', 1949: '/home/claude/w49/tetelek_1949_geo.json', 1950: '/home/claude/w50/tetelek_1950_geo.json', 1945: '/home/claude/w45/tetelek_1945_geo.json', 1946: '/home/claude/w46/tetelek_1946_geo.json', 1947: '/home/claude/w47/tetelek_1947_geo.json'}
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/102'
import os; os.makedirs(OUT, exist_ok=True)
def fold(s): return unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
TIP = re.compile(r'(?:[-\s]|(?<=[a-záéíóöőúüű]))(utcza|uteza)\.?$|[-\s](utca|út|ut|tér|ter|körút|korut|rakpart|köz|koz|sor|sétány|fasor|lejtő|lépcső|dűlő|udvar|telep|liget|park|híd|kert|árok)\.?$', re.I)
def tipus(u):
    m = TIP.search(u or ''); x = fold(m.group(1) or m.group(2)) if m else ''
    return {'utcza': 'utca', 'uteza': 'utca'}.get(x, x)
def nevresz(u): return fold(TIP.sub('', u or '')).replace('cz', 'c').replace('-', ' ').strip()
from rapidfuzz.distance import Levenshtein
def kozel(x, y):   # OCR-tűrés: rövid neveknél egy, hosszabbaknál két karakter eltérés (pl. Kiráty → Király, Bzív → Szív)
    d = Levenshtein.distance(x, y); L = min(len(x), len(y))
    return d <= (2 if L >= 9 else 1 if L >= 4 else 0)
# tipikus OCR-tévesztések (betűpárok); ha két név csak ilyen cserékben tér el, ugyanaz az utca (Klanzál→Klauzál, Kívály→Király, Hársta→Hársfa)
CONF = {frozenset(p) for p in ['nu', 'tf', 'il', 'rv', 'ri', 'ec', 'sz', 'jk', 'hb', 'oc', 'ae', 'rn', 'li', 'ct', 'ft', 'ij', 'yv', 'gq', 'oe', 'ao', 'vk', 'jv']}
def ocr_par(x, y):
    if abs(len(x) - len(y)) > 1 or len(y) < 5: return False
    ops = Levenshtein.editops(x, y)
    if not ops or len(ops) > 3: return False
    for op, i, j in ops:
        if op == 'replace' and frozenset((x[i], y[j])) not in CONF: return False
        if op in ('insert', 'delete') and min(len(x), len(y)) < 7: return False   # rövid névnél betű kiesése/betoldása már más utca (Sándor ≠ Andor)
    return True
def hasonlo(a, b): return a == b or (tipus(a) == tipus(b) and (fuzz.ratio(nevresz(a), nevresz(b)) >= 85 or kozel(nevresz(a), nevresz(b))))
T = {ev: json.load(open(p)) for ev, p in GEO.items()}
# 1) minden kötetre: mai utca → korabeli alakok gyakorisága
per = {ev: collections.defaultdict(collections.Counter) for ev in T}
glob = collections.defaultdict(collections.Counter)
for ev, L in T.items():
    for t in L:
        if t.get('utca') and t.get('mai_utca'):
            per[ev][t['mai_utca']][t['utca']] += 1; glob[t['mai_utca']][t['utca']] += 1
def kanon(cnt):
    """hasonló alakok csoportjai; mindegyiknek a leggyakoribb tagja a kanonikus"""
    m = {}; kan = []
    for v, n in cnt.most_common():
        k = next((c for c in kan if hasonlo(v, c)), None)
        if k is None: kan.append(v); m[v] = v
        else: m[v] = k
    return m
G = {mu: kanon(c) for mu, c in glob.items()}
INV = collections.defaultdict(collections.Counter)   # korabeli alak → mai utcák (minden kötet)
for _ev, _L in T.items():
    for _t in _L:
        if _t.get('utca') and _t.get('mai_utca'): INV[_t['utca']][_t['mai_utca']] += 1
CKER = collections.defaultdict(set)
for _ev, _L in T.items():
    for _t in _L:
        if _t.get('utca') and _t.get('kerulet_geo'): CKER[_t['utca']].add(_t['kerulet_geo'])
def ker_ok0(k, S): return not k or k in S or any(x.startswith('V') and x.endswith(k) and len(x) > len(k) for x in S)
KEZI = {r['ocr_alak']: r['helyes_alak'] for r in csv.DictReader(open('/home/claude/work/code/102_kezi_javitasok.csv', encoding='utf-8'), delimiter=';')}
OSSZ = collections.Counter(t['utca'] for L in T.values() for t in L if t.get('utca'))   # az alak gyakorisága az összes kötetben
# --- megtartott nevű utcák (topográfiai egyezés): a tétel a geokódolás szerint egy mai utcára esik, és a korabeli név lényegében a mai név
MAITIP = re.compile(r'\s(utca|út|körút|tér|rakpart|köz|sor|sétány|fasor|lejtő|lépcső|dűlő|udvar|telep|liget|park|híd|kert|árok)$')
def mai_alap(m): return fold(MAITIP.sub('', m or '')).replace('cz', 'c').replace('-', ' ').strip()
def mai_tip(m): x = MAITIP.search(m or ''); return fold(x.group(1)) if x else ''
TIPEGY = {'ut': 'ut', 'utca': 'utca', 'korut': 'korut', 'krt': 'korut', 'ter': 'ter', 'rakpart': 'rakpart', 'rkp': 'rakpart'}
def megtartott(u, m):
    a, b = nevresz(u), mai_alap(m)
    if not a or not b: return False
    a2, b2 = fold(TIP.sub('', u or '')).replace('-', ' ').strip(), fold(MAITIP.sub('', m or '')).replace('-', ' ').strip()
    L = min(len(a), len(b)); d = min(Levenshtein.distance(a, b), Levenshtein.distance(a2, b2))
    return d <= max(2, L // 3) or max(fuzz.ratio(a, b), fuzz.ratio(a2, b2)) >= 72
def kor_norm(x):   # korabeli helyesírási változatok kiegyenlítése: cz→c, y→i, ss→s, th→t, dupla betűk
    x = x.replace('cz', 'c').replace('th', 't').replace('y', 'i')
    return re.sub(r'(.)\1', r'\1', x)
def korabeli_alak(v, m):   # v a mai név korabeli írásmódja-e (csak ékezetben vagy korabeli helyesírásban tér el)
    return kor_norm(fold(TIP.sub('', v)).replace('-', ' ').strip()) == kor_norm(fold(MAITIP.sub('', m)).strip())
def szigoru(u, m):   # szigorú névegyezés a mai utcával (legfeljebb minden ötödik betű eltér)
    a, b = nevresz(u), mai_alap(m)
    return bool(a and b) and Levenshtein.distance(a, b) <= max(1, min(len(a), len(b)) // 5)
def mai_alak(m):   # a mai név korabeli írásmódban (kötőjeles utcatípus), ha nincs korabeli alak
    x = MAITIP.search(m or ''); return (m[:x.start()] + '-' + x.group(1)) if x else m
MEGT = collections.defaultdict(collections.Counter)          # mai utca → megtartott korabeli alakok (minden kötet)
MEGT_EV = {ev: collections.defaultdict(collections.Counter) for ev in T}
for ev, L in T.items():
    for t in L:
        if t.get('utca') and t.get('mai_utca') and megtartott(t['utca'], t['mai_utca']):
            MEGT[t['mai_utca']][t['utca']] += 1; MEGT_EV[ev][t['mai_utca']][t['utca']] += 1
def helyes_alak(ev, m):
    """a megtartott nevű utca helyes korabeli alakja: a kötet leggyakoribb alakja (ha ≥ 3), különben az összes kötet leggyakoribb alakja;
    holtversenynél az, amelyik betűre (ékezettel) is egyezik a mai névvel"""
    def best(c):
        if not c: return None
        mx = max(c.values()); jel = [v for v, n in c.items() if n == mx]
        return next((v for v in jel if TIP.sub('', v).replace('-', ' ').strip() == MAITIP.sub('', m)), jel[0]), mx
    _f = lambda c: collections.Counter({v: n for v, n in (c or {}).items() if korabeli_alak(v, m)})
    b = best(_f(MEGT_EV[ev].get(m))); g = best(_f(MEGT.get(m)))
    # ha a mai névvel betűre egyező alak is számottevő (a leggyakoribb ≥ 20%-a), az a helyes: a rendszeres OCR-tévesztés (ő↔ö, í↔i) így sem győz
    for c in (_f(MEGT_EV[ev].get(m)), _f(MEGT.get(m))):
        if c:
            mx = max(c.values()); e = [v for v, n in c.items() if TIP.sub('', v).replace('-', ' ').strip() == MAITIP.sub('', m) and n >= 1]   # a mai névvel betűre egyező alak, ha egyáltalán előfordul, a helyes
            if e: return max(e, key=lambda v: c[v])
    if b and b[1] >= 3: return b[0]
    if g and g[1] >= 3: return g[0]
    return mai_alak(m)
stat = {}
for ev, L in T.items():
    P = {mu: kanon(c) for mu, c in per[ev].items()}
    rep = []; st = collections.Counter()
    for t in L: t.pop('utca_jav', None); t.pop('cim_jav', None); t.pop('utca_jav_mod', None)
    # 0) rossz utcára geokódolt tételek: a név egy, a kötetben gyakori (≥ 20) MÁSIK utcanév OCR-változata, és a hozzárendelés gyenge
    #    (nincs vagy ellentmondó kerületjel), pl. „Klanzál-utca” → Kazal utca (II.) helyett Klauzál utca (VII.). Név javítva,
    #    a hely áthelyezve, ha az azonos utca + házszám ismert, különben a hibás pont lekerül a térképről.
    GY = collections.Counter({u: sum(c.values()) for u, c in INV.items()})
    GYMAI = INV
    gyak = [c for c, n in GY.items() if n >= 20 and nevresz(c) == mai_alap(GYMAI[c].most_common(1)[0][0])]   # csak a mai névvel egyező, biztos alakok
    gnorm = {c: nevresz(c) for c in gyak}
    for t in L:
        u = t.get('utca')
        if not u or not t.get('mai_utca') or u in gnorm: continue
        eros = t.get('kerulet') and t.get('kerulet') == t.get('kerulet_geo') and szigoru(u, t['mai_utca'])
        a = nevresz(u)
        if len(a) < 5: continue
        jo = [c for c in gyak if tipus(c) == tipus(u) and a != gnorm[c] and ocr_par(a, gnorm[c]) and fuzz.ratio(a, gnorm[c]) >= 75
              and GYMAI[c].most_common(1)[0][0] != t['mai_utca']]
        if not jo: continue
        c = max(jo, key=lambda c: (fuzz.ratio(a, gnorm[c]), GY[c])); cm = GYMAI[c].most_common(1)[0][0]
        fo = INV[u].most_common(1)[0][0] if INV.get(u) else None    # az alak többségi mai utcája az összes kötetben
        if fo and fo != cm and INV[u][fo] >= 3 and INV[u][fo] >= 0.6 * sum(INV[u].values()): continue   # következetesen máshová kötött alak = valódi, más utca
        if fuzz.ratio(a, mai_alap(t['mai_utca'])) > fuzz.ratio(a, mai_alap(cm)): continue
        if eros:   # a mostani hozzárendelés is elfogadható: csak akkor váltunk, ha a jelölt tízszer gyakoribb és a kerület vele összefér
            if GY[c] < 10 * sum(MEGT.get(t['mai_utca'], {}).values() or [1]) or not ker_ok0(t.get('kerulet'), CKER.get(c, set())): continue
        t['utca_jav'] = helyes_alak(ev, cm); t['utca_jav_mod'] = 'rossz_utcara_geokodolt'; t['_athelyez'] = 1
    # 1) térképre tett tételek
    for t in L:
        u = t.get('utca')
        if not u or not t.get('mai_utca') or t.get('_athelyez'): continue
        uj, mod = u, ''
        if megtartott(u, t['mai_utca']) and (szigoru(u, t['mai_utca']) or ocr_par(nevresz(u), mai_alap(t['mai_utca'])) or korabeli_alak(u, t['mai_utca'])):
            h = helyes_alak(ev, t['mai_utca'])
            if h != u: uj, mod = h, 'mai_utcaval_egyezo_nev'
        else:   # átnevezett utca: a korabeli név OCR-változatai a kötet / kötetek konszenzusa szerint
            k = P[t['mai_utca']].get(u, u)
            if k != u and per[ev][t['mai_utca']][k] >= 2 * per[ev][t['mai_utca']][u]: uj, mod = k, 'kotet_konszenzus'
            else:
                kg = G[t['mai_utca']].get(u, u)
                if kg != u and glob[t['mai_utca']][kg] >= 3 and glob[t['mai_utca']][kg] >= 2 * glob[t['mai_utca']][u]: uj, mod = kg, 'kotetkozi_konszenzus'
        if uj != u: t['utca_jav'] = uj; t['utca_jav_mod'] = mod
    # 2) térkép nélküli tételek: a kötet (javított) helyes utcaneveihez, azonos kerületben
    biztos = collections.Counter((t.get('utca_jav') or t['utca']) for t in L if t.get('utca') and t.get('mai_utca'))
    KER = collections.defaultdict(set)
    for t in L:
        if t.get('utca') and t.get('mai_utca') and t.get('kerulet'): KER[t.get('utca_jav') or t['utca']].add(t['kerulet'])
    blista = [u for u, n in biztos.items() if n >= 3]; bnorm = {u: nevresz(u) for u in blista}
    NU = collections.Counter(t['utca'] for t in L if t.get('utca'))
    for t in L:
        u = t.get('utca')
        if not u or t.get('mai_utca') or u in biztos: continue
        u0 = u
        u = re.sub(r'^[^A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]+', '', u)                                   # elöl álló írásjel-szemét
        u = re.sub(r'^(?:[IVX]{1,4}\.?\s+)', '', u)                                            # elé ragadt kerületjel
        u = re.sub(r'-[A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]{1,3}(?:\s[A-Z]{1,2})?-(utca|út|tér|körút)$', r'-\1', u)   # a név és a típus közé ékelt szemét
        def ker_ok(k, S):   # a kerületjel OCR-hibája is megengedett: elveszett V (VII → II, VIII → III)
            return not k or k in S or any(x.startswith('V') and x.endswith(k) and len(x) > len(k) for x in S)
        cand = [c for c in blista if tipus(c) == tipus(u) and ker_ok(t.get('kerulet'), KER[c])]
        if not any(nevresz(c) == nevresz(u) for c in cand):   # csak a típus hibás (pl. Thököly-utca ↔ Thököly-út): egyetlen azonos nevű utca a kerületben
            same = [c for c in blista if nevresz(c) == nevresz(u) and ker_ok(t.get('kerulet'), KER[c])]
            if len(same) == 1 and NU[u0] <= 2 and biztos[same[0]] >= 50: t['utca_jav'] = same[0]; t['utca_jav_mod'] = 'terkep_nelkuli_illesztes'; continue
        if not cand:
            if u != u0 and u in biztos: t['utca_jav'] = u; t['utca_jav_mod'] = 'terkep_nelkuli_illesztes'
            continue
        if u in biztos and u != u0: t['utca_jav'] = u; t['utca_jav_mod'] = 'terkep_nelkuli_illesztes'; continue
        a = nevresz(u)
        # csak ékezetben eltér → mindig javítható; betűben eltér → csak ha a hibás alak ritka, a helyes sokszorosan gyakoribb
        kk = [c for c in cand if a == bnorm[c]]
        if not kk and len(a) >= 5:
            a2 = fold(TIP.sub('', u)).replace('-', ' ').strip()
            def tav(c): return min(Levenshtein.distance(a, bnorm[c]), Levenshtein.distance(a2, fold(TIP.sub('', c)).replace('-', ' ').strip()))
            kk = [c for c in cand if (tav(c) <= (2 if len(a) >= 7 else 1) or fuzz.ratio(a, bnorm[c]) >= 90 or ocr_par(a, bnorm[c]))
                  and biztos[c] >= 20 and NU[u0] * 5 <= biztos[c]]
            if len(kk) > 1: kk = [min(kk, key=lambda c: (tav(c), -biztos[c]))]
        if not kk:   # elé ragadt, nagybetűs OCR-szemét (pl. „VIABzív-utca”)
            tail = re.sub(r'^[A-ZÁÉÍÓÖŐÚÜŰ]{2,}(?=[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű])', '', u)
            if tail != u: kk = [c for c in cand if nevresz(tail) == bnorm[c] or kozel(nevresz(tail), bnorm[c])]
        if kk:
            c = max(kk, key=lambda c: (fuzz.ratio(a, bnorm[c]), biztos[c]))
            if c != u0: t['utca_jav'] = c; t['utca_jav_mod'] = 'terkep_nelkuli_illesztes'
    # 3) kézi javítások (102_kezi_javitasok.csv): mindent felülírnak; ha a tétel máshová van geokódolva, áthelyezzük
    for t in L:
        h = KEZI.get(t.get('utca'))
        if not h: continue
        t['utca_jav'] = h; t['utca_jav_mod'] = 'kezi_javitas'
        if t.get('mai_utca') and not megtartott(h, t['mai_utca']): t['_athelyez'] = 1
    for t in L:
        if t.get('utca_jav'):
            u, uj = t['utca'], t['utca_jav']; c = t.get('cim') or ''
            t['cim_jav'] = c.replace(u, uj, 1) if u in c else (uj + (' ' + t['hsz'] if t.get('hsz') else ''))
            st[t['utca_jav_mod']] += 1; rep.append((u, uj, t['utca_jav_mod']))
    # a javított, de térkép nélküli tételek helye: ugyanabban a kötetben azonos (javított) utca + házszám már házszámpontosan geokódolt tétele
    hely = {}
    for t in L:
        if t.get('lat') and t.get('geo_pontossag') == 'hazszam' and t.get('hsz') and not t.get('_athelyez'):
            hely.setdefault(((t.get('utca_jav') or t['utca']), t['hsz'].split('/')[0]), t)
    for t in L:
        if t.pop('_athelyez', None):
            h = hely.get((t['utca_jav'], (t.get('hsz') or '').split('/')[0])) if t.get('hsz') else None
            if h:
                for k in ('lat', 'lon', 'mai_utca', 'kerulet_geo'): t[k] = h.get(k)
                t['geo_pontossag'] = 'hazszam'; t['geo_modszer'] = 'utcanev_javitas+athelyezes'; st['athelyezve'] += 1
            else:
                t['lat'] = t['lon'] = None; t['geo_pontossag'] = 'nincs'; t['geo_modszer'] = 'rossz_hely_torolve'; st['rossz_hely_levéve'] += 1
    for t in L:
        if t.get('utca_jav_mod') == 'terkep_nelkuli_illesztes' and not t.get('lat') and t.get('hsz'):
            h = hely.get((t['utca_jav'], t['hsz'].split('/')[0]))
            if h:
                for k in ('lat', 'lon', 'mai_utca', 'kerulet_geo'): t[k] = h.get(k)
                t['geo_pontossag'] = 'hazszam'; t['geo_modszer'] = 'utcanev_javitas+azonos_cim'; st['uj_terkephely'] += 1
    stat[ev] = dict(tetel=len(L), javitott=sum(v for k, v in st.items() if k != 'uj_terkephely'), **st)
    cc = collections.Counter(rep)
    with open(f'{OUT}/102_utcanev_javitas_{ev}.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(['ocr_alak', 'javitott_alak', 'modszer', 'tetel'])
        for (a, b, m), n in cc.most_common(): w.writerow([a, b, m, n])
    json.dump(L, open(GEO[ev], 'w'), ensure_ascii=False)
json.dump(stat, open(f'{OUT}/102_stat.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(stat, ensure_ascii=False))
