# N017b – minden nem-törzs utcanév-alak (kerület, korszak, kulcs) besorolása
# 1) érvényes ritka név: a kulcs pontosan egyezik egy mai OSM-utcanévvel vagy Időgép-névvel (nem hiba, csak ritka a forrásokban);
# 2) egyébként hozzárendelés egy törzsnévhez: szerkesztési távolság (betűk és OCR-váz szerint) + hasonlósági pontszám + házszám-átfedés;
#    jelöltek: azonos kerület és korszak, ha ott nincs: szomszédos korszak, kerületjel nélkül városszinten.
import pandas as pd, numpy as np, re, json, collections, sys
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein as LV
sys.path.insert(0, '/home/claude/N017'); from kulcs import bont
L = pd.read_pickle('leltar.pkl'); T = pd.read_pickle('torzs.pkl')
P = pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv', sep='\t', dtype=str, usecols=['addr:street']).dropna()
OSMK = set('#'.join(bont(u)) for u in P['addr:street'].unique())
IDG = json.load(open('/home/claude/N015/idogep_valaszok.json')); IDK = set('#'.join(bont(h[1])) for v in IDG.values() for h in v)
def vaz(k, alt=False):   # OCR-váz: gyakori felismerési tévesztések egy osztályba
    k = k.replace('rn', 'm').replace('cz', 'c').replace('y', 'i')
    k = k.replace('ii', 'n' if alt else 'u')                    # ii = ü vagy n (Doiiáti = Donáti)
    k = re.sub(r'[ljt1f]', 'i', k); k = k.replace('e', 'c').replace('0', 'o').replace('h', 'b').replace('s', 'z'); k = re.sub(r'(.)\1+', r'\1', k); return k
def hnorm(k):   # csak helyesírási különbségek: cz/c, y/i, ts/cs, kettőzött betű
    k = k.replace('cz', 'c').replace('ts', 'cs').replace('y', 'i'); return re.sub(r'(.)\1+', r'\1', k)
EXPL_U = re.compile(r'(?:\butc?z?a|\bucca|\bu\.?\s*$|-u\.?\s*$)', re.I)
def tipus_ok(tp, ctp, alak, calak):   # utca ↔ más típus csak akkor, ha az „utca” nincs kiírva (OCR elvesztette a típusszót)
    if tp == ctp: return True
    if tp == 'U' and not EXPL_U.search(alak): return True
    if ctp == 'U' and not EXPL_U.search(calak): return True
    return False
def megengedett(n): return 1 if n < 9 else (2 if n < 14 else 3)        # megengedett szerkesztési távolság a kulcs hossza szerint (5 betű alatt csak pontos)
T['vaz'] = T.kt.str.split('#').str[0].map(vaz)
# törzslista-tisztítás: a rendszeres (egy kötetben ismétlődő) OCR-hiba is bekerülhet a törzsbe (Rrzsébet-körút, Rákóosi-út).
# Ha egy törzsnév kulcsa megengedett távolságon belül van egy ugyanabban a kerületben és korszakban legalább 5-ször több tételű törzsnévhez,
# és sem OSM, sem Időgép nem ismeri, sem két házjegyzék nem igazolja, kikerül a törzsből és változatként sorolódik be.
T['ismert'] = T.kt.isin(OSMK | IDK) | (T.hj_jegyzekek >= 2)
demot = 0
for (kr, ko), g in T[T.torzs].groupby(['ker', 'kor']):
    g = g.sort_values('tetel', ascending=False); nagy = []
    for r in g.itertuples():
        k = r.kt.split('#')[0]
        if not r.ismert and len(k) >= 5:
            for b in nagy:
                bk = b.kt.split('#')[0]
                if b.tetel >= 5 * r.tetel and (r.kt.split('#')[1] == b.kt.split('#')[1] or 'U' in (r.kt[-1], b.kt[-1])) and \
                   LV.distance(k, bk) <= megengedett(len(k)) and r.hj_jegyzekek == 0:      # csak betűszintű távolság, és házjegyzék nem igazolja
                    T.loc[r.Index, 'torzs'] = False; demot += 1; break
            else: nagy.append(r); continue
            continue
        nagy.append(r)
print('törzsből kivett rendszeres OCR-változat:', demot)
TZ = T[T.torzs]
idx = collections.defaultdict(list); idx_v = collections.defaultdict(list)
for r in TZ.itertuples(): idx[(r.ker, r.kor)].append(r); idx_v[r.kor].append(r)
SZOMSZ = {'1930_elott': ['1930_1949'], '1930_1949': ['1930_elott', '1950'], '1950': ['1930_1949']}
def legjobb(k, tp, cands, hs, alak=''):
    v1, v2 = vaz(k), vaz(k, True); sc = []
    for c in cands:
        ck, ctp = c.kt.split('#')
        if not tipus_ok(tp, ctp, alak, c.alak): continue          # egyértelműen eltérő típus (utca ≠ tér) nem illeszthető
        d = LV.distance(k, ck)
        if len(k) >= 6: d = min(d, LV.distance(v1, c.vaz), LV.distance(v2, c.vaz))   # OCR-váz csak hosszabb neveknél (Tass ≠ Jász)
        s = max(fuzz.ratio(k, ck), fuzz.ratio(v1, c.vaz) - 2, fuzz.ratio(v2, c.vaz) - 2) - (3 if ctp != tp else 0)
        if s >= 70 or d <= megengedett(len(k)): sc.append((d, -s, c))
    sc = [x for x in sc if x[0] == 0 or -x[1] >= 72]                      # túl alacsony hasonlóság rövid kulcsnál (Tinyi ≠ Fő) nem jelölt
    if not sc: return None
    sc.sort(key=lambda x: (x[0], x[1])); d, s, c = sc[0]; s = -s
    masik = next((x for x in sc[1:] if x[2].kt != c.kt and x[2].vaz != c.vaz), None)   # ugyanannak az utcának más írásmódja nem versenytárs
    egyedi = masik is None or masik[0] > d
    gap = s - (-masik[1] if masik else 0)
    ov = len(hs & c.hazszamok) / len(hs) if hs else None
    return d, s, c, egyedi, gap, ov
T['torzsbol_kivett'] = T.torzs.ne(T.torzs) ; G = T[~T.torzs].copy(); out = []
for r in G.itertuples():
    k, tp = r.kt.split('#'); hs = r.hazszamok
    if r.kt in OSMK or r.kt in IDK:
        out.append(('ervenyes_ritka_nev', r.alak, r.kt, 100, None, None, None, 'OSM/Időgép')); continue
    if len(k) < 3: out.append(('tul_rovid', None, None, None, None, None, None, '')); continue
    m = legjobb(k, tp, idx.get((r.ker, r.kor), []), hs, r.alak); hol = 'azonos_kerulet'
    if m is None or m[0] > megengedett(len(k)):
        alt = [c for kr in SZOMSZ[r.kor] for c in idx.get((r.ker, kr), [])]
        m2 = legjobb(k, tp, alt, hs, r.alak)
        if m2 and (m is None or m2[0] < m[0]): m, hol = m2, 'szomszed_korszak'
    if (m is None or m[0] > megengedett(len(k))) and not r.ker:
        m2 = legjobb(k, tp, idx_v[r.kor], hs, r.alak)
        if m2 and (m is None or m2[0] < m[0]): m, hol = m2, 'kerulet_nelkul_varosi'
    if m is None or m[0] > megengedett(len(k)):                         # utolsó lépés: bármely kerület ugyanabban a korszakban (jelölve)
        m2 = legjobb(k, tp, idx_v[r.kor], hs, r.alak)
        if m2 and m2[0] <= megengedett(len(k)) and (m is None or m2[0] < m[0]): m, hol = m2, 'mas_kerulet'
    if m is None: out.append(('nem_illesztheto', None, None, None, None, None, None, '')); continue
    d, s, c, egyedi, gap, ov = m
    tav_ok = d <= megengedett(len(k))
    ck0 = c.kt.split('#')[0]
    if k == ck0 or hnorm(k) == hnorm(ck0): cls = 'helyesirasi_valtozat'
    elif tav_ok and egyedi and ((len(k) >= 7 and (ov is None or ov >= .5 or len(hs) < 2)) or (ov is not None and ov >= .5 and len(hs) >= 2)): cls = 'ocr_biztos'
    elif tav_ok and egyedi: cls = 'ocr_valoszinu'
    elif tav_ok or s >= 85: cls = 'tobb_jelolt' if not egyedi else 'ocr_valoszinu'
    else: cls = 'gyenge_hasonlosag'
    if hol != 'azonos_kerulet' and cls == 'ocr_biztos': cls = 'ocr_valoszinu'                       # kerület/korszak eltérés: ellenőrizendő
    if hol == 'mas_kerulet' and s < 85: cls = 'gyenge_hasonlosag'                                    # más kerületi jelölt csak erős hasonlóságnál
    if cls == 'gyenge_hasonlosag' and hol != 'mas_kerulet' and ov is not None and ov >= .5 and s >= 75: cls = 'ocr_valoszinu'  # házszámok egyeznek: valószínű OCR-hiba
    if cls in ('ocr_valoszinu', 'tobb_jelolt') and ov == 0 and len(hs) >= 2: cls = 'gyenge_hasonlosag' # a házszámok ellentmondanak
    out.append((cls, c.alak, c.kt, round(s, 1), int(d), round(gap, 1), None if ov is None else round(ov, 2), hol))
cols = ['osztaly', 'torzsnev', 'torzs_kulcs', 'hasonlosag', 'szerk_tavolsag', 'kulonbseg_2_jelolttol', 'hazszam_atfedes', 'jelolt_helye']
for i_, c_ in enumerate(cols): G[c_] = [x[i_] for x in out]
NEMUTCA = r'(?:pályaudvar|p\. ?u\b|telep|dűlő|dülő|bazár|csarnok|kórház|laktanya|fürdő|liget|sziget|hegy\b|völgy\b|major|puszta|kerület|temető|gyár|kikötő|vásár|piac)'
G.loc[G.osztaly.isin(['nem_illesztheto', 'gyenge_hasonlosag', 'tul_rovid']) & G.alak.str.contains(NEMUTCA, case=False, regex=True), 'osztaly'] = 'helynev_nem_utca'
print(G.groupby('osztaly').agg(csoport=('tetel', 'size'), tetel=('tetel', 'sum')).sort_values('tetel', ascending=False))
G.drop(columns=['hazszamok']).to_pickle('valtozatok.pkl')
