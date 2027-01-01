# N004a – telefonkönyvi tételek (1929, 1936) összekötése a házakkal (1933, 1942); bérlők kijelölése
# Egységes eljárás minden kötetpárra: cím (kerület + normalizált utcanév + házszám), utcanév-fuzzy a kerületen belül,
# végül koordináta (legközelebbi házszámpontos ház 12 m-en belül). Bérlő: nem a tulajdonos, vezetékneve sem azonos vele.
import json, re, sys, unicodedata, collections
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
from rapidfuzz import process, fuzz

BASE = '/mnt/user-data/uploads/AI_BP_TELEFON/'
OUT = '/home/claude/N004/'
# az 1930-as kerületrendezés: az 1936-os új kerületek mely régi (1929/1933-as) kerületekből jöttek létre
REGI = {'XI': ['I'], 'XII': ['I', 'II'], 'XIII': ['VI', 'V'], 'XIV': ['VII', 'X'], 'II': ['I'], 'I': ['II'], 'X': ['VII'], 'VII': ['X'], 'V': ['VI'], 'VI': ['V']}
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV']

fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
TIP = r'(utca|utja|ut|u|korut|krt|ter|tere|rakpart|rkp|sor|koz|fasor|lejto|lepcso|setany|park|liget|dulo|sugarut|telep)'
def nstreet(s):
    s = fold(s)
    s = re.sub(r'[^a-z ]', ' ', s)
    s = re.sub(r'\b' + TIP + r'\b', ' ', s)
    return re.sub(r'\s+', '', s)
def hn_list(h):
    nums = [int(x) for x in re.findall(r'\d+', str(h or ''))][:6]
    if len(nums) == 2 and nums[1] - nums[0] in (2, 4, 6): nums = list(range(nums[0], nums[1] + 1, 2))
    return nums
def sur(n):
    n = re.sub(r'^(?:(?:özv|dr|ifj|id|néhai|kk|br|gr|v|vitéz|b)\.?\s+)+', '', str(n or '').strip(), flags=re.I)
    m = re.match(r"([A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű\-']{3,})", n); return fold(m.group(1)) if m else ''
ORG = re.compile(r'r\.?\s?-?t\b|\brt\.|\bkft|társ|tars\.|váll|gyár|gyar\b|bank|szövetk|egyesül|egylet|intézet|hivatal|iroda|igazgatós|szerk|kiadó|üzem|telep|\bés\s+fia|&|testvérek|társulat|szövetség|kamara|rész\.|r\.-t|műhely|raktár|osztály|minisztér|kórház|iskola|templom|plébánia|hitközs|klub|kör\b|szálló|kávéház|vendéglő|mozgó|nyomda|biztosító|pénztár|kereskedelmi|ipari|rt$', re.I)

# ---------- ágazat: szaknévsor > foglalkozásból becsült (a 183b szabályai, mindkét évre egyformán) ----------
src = open(BASE + '03_kod/037_agazati_besorolas.py', encoding='utf-8').read().split("if __name__")[0]
G = {}; exec(src, G); sector = G['sector']
EXTRA_SRC = open(BASE + '07_szaknevsor/183b_rovat_agazat_kapcsolas.py', encoding='utf-8').read()
EXTRA_SRC = EXTRA_SRC[EXTRA_SRC.index('EXTRA = '):EXTRA_SRC.index('def sector2')]
exec(EXTRA_SRC, G); EX = G['EX']
def sector2(t):
    a = sector(t)
    if a != 'Besorolatlan': return a
    for n, c in EX:
        if c.search(t): return n
    return a

def load_tel(ev):
    S = json.load(open(BASE + f'08_honlap/hallo-budapest/data/elofizetok_{ev}.json'))
    M = S['mezok']; A = S['agazatok']; rows = []
    for r in S['tetelek']:
        d = dict(zip(M, r))
        rov = str(d.get('rovatok') or '')
        szak = (ev == 1929 and d['agazat'] >= 0 and rov) or rov.startswith('szaknévsor')
        ag = A[d['agazat']] if isinstance(d['agazat'], int) and d['agazat'] >= 0 else ''
        if ev == 1929 and not szak:                 # 1929: nincs foglalkozás-becslés a honlapi táblában -> ugyanazzal a szabállyal pótoljuk
            t = ' '.join(x for x in (d.get('jelleg'), d.get('nev')) if x)
            ag = sector2(t)
        d['ag_szak'] = ag if szak else ''
        d['agazat_nev'] = ag
        d['forras_ag'] = 'szaknevsor' if szak else 'becsult'
        m = re.match(r'^\s*([IVX]+)\.?\s+(.*?)\s*(\d+)', d['cim'] or '')
        d['ker'], d['utca'], d['hsz'] = (m.group(1), m.group(2), int(m.group(3))) if m else ('', '', None)
        d['szervezet'] = bool(ORG.search((d['nev'] or '') + ' ' + (d.get('jelleg') or '')))
        rows.append(d)
    T = pd.DataFrame(rows); T['ev'] = ev
    T.loc[T.agazat_nev.isin(['Besorolatlan', 'Magánszemélyek és egyéb']), 'agazat_nev'] = ''
    T.loc[T.ag_szak.isin(['Besorolatlan', 'Magánszemélyek és egyéb']), 'ag_szak'] = ''
    return T

def load_haz(ev):
    if ev == 1933:
        H = pd.read_csv(BASE + '12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', sep=';', dtype=str)
        H = H[H.tetel_tipus == 'ingatlan'].copy()
        H['ber'] = pd.to_numeric(H.amb_pengo, errors='coerce').fillna(0) + pd.to_numeric(H.akb_pengo, errors='coerce').fillna(0)
        H['pontos'] = H.geo_pontossag.eq('hazszam')
    else:
        H = pd.read_csv(BASE + '12_ingatlan_cimtar/172_ingatlanok_1942.csv', dtype=str)
        H = H[H.tetel_tipus == 'ingatlan'].copy()
        H['ber'] = pd.to_numeric(H.ak_pengo, errors='coerce').fillna(0) + pd.to_numeric(H.am_pengo, errors='coerce').fillna(0)
        H['pontos'] = H.geo_pontossag.isin(['hazszam']) & H.kapcs_biztos.eq('True')
    H['lat'] = pd.to_numeric(H.lat, errors='coerce'); H['lon'] = pd.to_numeric(H.lon, errors='coerce')
    tipmap = {'maganszemely': 'magánszemély', 'hazaspar': 'házaspár', 'tulajdonostarsak': 'tulajdonostársak', 'ceg': 'cég', 'fovaros': 'főváros',
              'egyesulet': 'egyesület', 'allam': 'állam', 'egyhazi': 'egyházi', 'hagyatek': 'hagyaték'}
    H['tip'] = H.tulajdonos_tipus.map(tipmap).fillna(H.tulajdonos_tipus)
    return H

def link(T, H, ev_t, ev_h):
    addr = {}; streets = collections.defaultdict(set)
    for r in H.itertuples():
        k = nstreet(r.utca)
        if not k: continue
        streets[r.kerulet].add(k)
        for n in hn_list(r.hazszam): addr.setdefault((r.kerulet, k, n), r.haz_id)
    streets = {k: sorted(v) for k, v in streets.items()}
    hstreet = dict(zip(H.haz_id, H.utca.map(lambda u: nstreet(u) if isinstance(u, str) else '')))
    P = H[H.pontos & H.lat.notna()]
    xy = np.c_[(P.lon.values - 19.05) * 75500, (P.lat.values - 47.5) * 111200]; tree = cKDTree(xy); pid = P.haz_id.values
    fz = {}
    out = []
    for r in T.itertuples():
        h = None; mod = ''
        k = nstreet(r.utca) if r.utca else ''
        kers = [r.ker] + (REGI.get(r.ker, []) if ev_h == 1933 else [])
        if r.hsz is not None and k:
            for kk in kers:
                h = addr.get((kk, k, r.hsz))
                if h: mod = 'cim'; break
            if not h and len(k) >= 4:
                for kk in kers:
                    if kk not in streets: continue
                    key = (kk, k)
                    if key not in fz:
                        m = process.extractOne(k, streets[kk], scorer=fuzz.ratio, score_cutoff=88)
                        fz[key] = m[0] if m else None
                    if fz[key]:
                        h = addr.get((kk, fz[key], r.hsz))
                        if h: mod = 'cim_fuzzy'; break
        if not h and r.hazszampontos == 1 and r.lat == r.lat:
            d, i = tree.query([(r.lon - 19.05) * 75500, (r.lat - 47.5) * 111200])
            if d <= 12 and k and (fuzz.ratio(k, hstreet[pid[i]]) >= 70 or fuzz.partial_ratio(k, hstreet[pid[i]]) >= 85):
                h = pid[i]; mod = 'koord'
        out.append((h, mod))
    T = T.copy(); T['haz_id'] = [o[0] for o in out]; T['kot'] = [o[1] for o in out]
    Hi = H.set_index('haz_id')
    L = T[T.haz_id.notna()].copy()
    L['tul_nev'] = L.haz_id.map(Hi.tulajdonos_nev); L['tip'] = L.haz_id.map(Hi.tip); L['ber'] = L.haz_id.map(Hi.ber)
    L['hker'] = L.haz_id.map(Hi.kerulet)
    L['azonos_nev'] = [bool(sur(a)) and sur(a) == sur(b) for a, b in zip(L.nev, L.tul_nev)]
    st = dict(par=f'{ev_t}x{ev_h}', tetel=len(T), tetel_cimmel=int(T.hsz.notna().sum()), hazhoz=len(L),
              kotes=L.kot.value_counts().to_dict(), haz_telefonnal=int(L.haz_id.nunique()), haz_osszes=len(H),
              tulajdonos_vagy_rokon=int(L.azonos_nev.sum()))
    B = L[~L.azonos_nev].copy()
    st['berlo'] = len(B); st['berlo_agazattal'] = int((B.agazat_nev != '').sum())
    return T, B, st

if __name__ == '__main__':
    TEL = {ev: load_tel(ev) for ev in (1929, 1936)}
    HAZ = {ev: load_haz(ev) for ev in (1933, 1942)}
    ST = {}
    for et, eh in [(1929, 1933), (1936, 1933), (1936, 1942)]:
        if eh == 1942:   # az 1942-es kötet csak az I–X. kerületet tartalmazza
            T = TEL[et][TEL[et].ker.isin(ROM[:10])]
        else: T = TEL[et]
        T2, B, st = link(T, HAZ[eh], et, eh)
        ST[st['par']] = st; print(st)
        B.to_csv(OUT + f'N004a_berlok_{et}x{eh}.csv', sep=';', index=False,
                 columns=['id', 'haz_id', 'kot', 'ker', 'hker', 'nev', 'agazat_nev', 'ag_szak', 'forras_ag', 'szervezet', 'tip', 'ber', 'lat', 'lon'])
        T2[['id', 'haz_id', 'kot']].dropna().to_csv(OUT + f'N004a_telefon_haz_{et}x{eh}.csv', sep=';', index=False)
    for ev, T in TEL.items():
        ST[f'agazat_{ev}'] = dict(tetel=len(T), szaknevsor=int((T.ag_szak != '').sum()), becsult=int(((T.ag_szak == '') & (T.agazat_nev != '')).sum()),
                                 szervezet=int(T.szervezet.sum()))
    json.dump(ST, open(OUT + 'N004a_stat.json', 'w'), ensure_ascii=False, indent=1, default=int)
    print(json.dumps({k: v for k, v in ST.items() if k.startswith('agazat')}, ensure_ascii=False))
