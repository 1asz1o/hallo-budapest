# V004 – Összehasonlító vizsgálatok II.: válság előtti kontroll (1926→1931) és a mutatók kerületi/térbeli összevetése
# Bemenet (projektmappa): 12_ingatlan_cimtar/177_haztulajdonosok_1926.csv, 174_hazjegyzek_1931.csv, 048_haztulajdonosok_1933.csv,
#   174c_palya_1931_1942.csv, 177b_stat.json; 04_adat_ocr/… telefonkötetek; 08_honlap/hallo-budapest/data/elofizetok_1929.json
# Kód-újrahasznosítás: 03_kod/V001_elofizetok_1929_1936.py (párosítás), 03_kod/V002_cegek_kivonulasa.py (cégtípus),
#   12_ingatlan_cimtar/173b_tulajdonosvaltas_idozites.py (tulajdonos_valt szabály – itt szó szerint megismételve)
import sys, re, json, math, collections, unicodedata, importlib.util, csv, os
import pandas as pd
from rapidfuzz import fuzz
from scipy.stats import spearmanr
P = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/AI_BP_TELEFON/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/v3/out/'
os.makedirs(OUT, exist_ok=True)
I = P + '12_ingatlan_cimtar/'
KER = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']

# ---------- tulajdonosváltás-szabály (173b) ----------
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
CIM = r'(?:(?:özv|dr|ifj|id|idősb|ifjabb|néhai|néh|br|báró|gr|gróf|hg|herczeg|herceg|v|vitéz|kk|kisk|kiskorú|kiskorúak|tb|m\. kir)\.?\s+)+'
def torzs(n):
    n = re.sub(r'^' + CIM, '', (n or '').strip(), flags=re.I)
    n = re.sub(r'^[a-záéíóöőúüű]+i\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', n)
    n = re.split(r'\s+és\s+|,|\(|\s+sz\.\s', n)[0]
    return re.sub(r'[^a-z]', '', fold(n))[:10]
def valt(n1, t1, n2, t2):
    if t1 == t2 == 'kozt': return False
    x, y = torzs(n1), torzs(n2)
    if not x or not y: return None
    return max(fuzz.ratio(x, y), fuzz.ratio(x[:6], y[:6])) < 75

# ---------- típusjavítás: a „-rt” végű keresztnevek nem cégek (V002, 4. pont) ----------
VAL = (r'\br\.?\s*-?\s*t\b|r\.-t|\brt\b|a\.-g|bank|társ|tars|gyár|gyar|vállalat|kft|egyesület|alap|szövetkezet|intézet|biztosít|'
       r'takarék|egylet|testület|község|részv|üzem|művek|müvek|unió|\bkör\b|cég|ezég|consort|kompánia|kirendeltség|és fiai|& |testvérek|fürdő')
def tipjav(nev, tip):
    if tip == 'ceg' and not re.search(VAL, nev or '', flags=re.I): return 'magan'
    return tip
TIPR = {'maganszemely': 'magan', 'hazaspar': 'magan', 'tulajdonostarsak': 'magan', 'hagyatek': 'magan', 'ceg': 'ceg',
        'fovaros': 'kozt', 'allam': 'kozt', 'egyhazi': 'kozt', 'egyesulet': 'kozt'}

# cégtípus (V002)
src = open(P + '03_kod/V002_cegek_kivonulasa.py', encoding='utf-8').read()
g = {'re': re, 'unicodedata': unicodedata}; exec(src[src.index('def ascii_'):src.index('kj[\'kulcs\']')], g)
ctip = g['tipus']

h26 = pd.read_csv(I + '177_haztulajdonosok_1926.csv', sep=';', dtype=str)
h31 = pd.read_csv(I + '174_hazjegyzek_1931.csv', sep=';', dtype=str).set_index('haz_id')
h33 = pd.read_csv(I + '048_haztulajdonosok_1933.csv', sep=';', dtype=str, encoding='utf-8-sig').set_index('haz_id')
for c in ('emelet', 'amb_pengo'): h33[c] = pd.to_numeric(h33[c], errors='coerce')

# ---------- A) hármas minta: ugyanazok a házak 1926 → 1931 → 1933 ----------
T = h26[h26.haz1931.notna() & h26.haz1933.notna() & (h26.biztos33 == 'True')].copy()
T = T[T.haz1931.isin(h31.index) & T.haz1933.isin(h33.index)]
T = T[h31.loc[T.haz1931, 'nev_gyanus'].values != 'True']
T['n26'] = T.tulajdonos_nev; T['t26'] = [tipjav(n, t) for n, t in zip(T.n26, T.tulajdonos_tipus)]
T['n31'] = h31.loc[T.haz1931, 'tulajdonos_nev'].values
T['t31'] = [tipjav(n, t) for n, t in zip(T.n31, h31.loc[T.haz1931, 'tulajdonos_tipus'].values)]
T['n33'] = h33.loc[T.haz1933, 'tulajdonos_nev'].values
T['t33'] = [TIPR.get(t, 'magan') for t in h33.loc[T.haz1933, 'tulajdonos_tipus'].values]
T['emelet'] = h33.loc[T.haz1933, 'emelet'].values; T['amb'] = h33.loc[T.haz1933, 'amb_pengo'].values
T['v1'] = [valt(a, b, c, d) for a, b, c, d in zip(T.n26, T.t26, T.n31, T.t31)]
T['v2'] = [valt(a, b, c, d) for a, b, c, d in zip(T.n31, T.t31, T.n33, T.t33)]
T = T[T.v1.notna() & T.v2.notna()]
T['v1'] = T.v1.astype(bool); T['v2'] = T.v2.astype(bool)
EV = {'1926–1931': 5.0, '1931–1933': 2.0}   # a kötetek adatállapota: 1926 (1926-os kötet), 1931 (Franklin), 1933 (1933-as kötet)
def evesit(p, ev): return 100 * (1 - (1 - p) ** (1 / ev))
S = dict(harmas_minta=len(T))
szak = {}
for nev, (ta, tb, na, nb, v) in {'1926–1931': ('t26', 't31', 'n26', 'n31', 'v1'), '1931–1933': ('t31', 't33', 'n31', 'n33', 'v2')}.items():
    ev = EV[nev]; d = T
    ceg0 = (d[ta] == 'ceg').sum(); mag0 = (d[ta] == 'magan').sum()
    ki = d[(d[ta] == 'ceg') & (d[tb] == 'magan') & d[v]]; be = d[(d[ta] == 'magan') & (d[tb] == 'ceg') & d[v]]
    maradt = d[(d[ta] == 'ceg') & (d[tb] == 'ceg') & ~d[v]]
    r = dict(evek=ev, valtas_pct=round(100 * d[v].mean(), 1), valtas_evi_pct=round(evesit(d[v].mean(), ev), 2),
             ceg_allomany_kezdet=int(ceg0), ceg_arany_kezdet_pct=round(100 * ceg0 / len(d), 2),
             ki_ceg_magan=len(ki), ki_evi_pct_ceg_allomanybol=round(evesit(len(ki) / ceg0, ev), 2),
             be_magan_ceg=len(be), be_evi_pct_magan_allomanybol=round(evesit(len(be) / mag0, ev), 3),
             netto_ki_minus_be=len(ki) - len(be),
             ki_foldszintes_pct=round(100 * (ki.emelet == 0).mean(), 1), marad_foldszintes_pct=round(100 * (maradt.emelet == 0).mean(), 1),
             ki_amb_median_1933=float(ki.amb.median()), marad_amb_median_1933=float(maradt.amb.median()),
             ki_elado_tipus=collections.Counter(ctip(n) for n in ki[na]).most_common(),
             ki_top_elado=collections.Counter(re.sub(r'\s+', ' ', n).strip()[:60] for n in ki[na]).most_common(8),
             valtas_keruletenkent_evi={k: round(evesit(d[d.kerulet == k][v].mean(), ev), 2) for k in KER})
    szak[nev] = r
S['szakaszok'] = szak

# ---------- B) telefon: kerületi megmaradás 1917→1929 és 1929→1936 (V001-párosítás) ----------
spec = importlib.util.spec_from_file_location('v001', P + '03_kod/V001_elofizetok_1929_1936.py')
v001 = importlib.util.module_from_spec(spec); sys.argv = [sys.argv[0], P, OUT]; spec.loader.exec_module(v001)
TEL = {}; FELISM = {}
for a, b in ((1917, 1929), (1929, 1936)):
    A = v001.betolt(a); B = v001.betolt(b, cel=True)
    mod, par = v001.parosit(A, B); nc, hc = v001.kontroll_cim(A, B, mod); FELISM[f'{a}-{b}'] = hc / nc
    cnt = collections.defaultdict(lambda: [0, 0])
    for i, x in enumerate(A):
        if not x['k']: continue
        k = (x['ker'] or '?').strip().rstrip('.')
        cnt[k][0] += 1; cnt[k][1] += mod[i] is not None
    TEL[f'{a}-{b}'] = {k: v for k, v in cnt.items() if k in KER}
    if (a, b) == (1929, 1936):
        E = json.load(open(P + '08_honlap/hallo-budapest/data/elofizetok_1929.json')); geo = {t[9]: t for t in E['tetelek']}
        TC = collections.defaultdict(lambda: [0, 0])
        for i, x in enumerate(A):
            gg = geo.get(x['id'])
            if x['k'] and gg: c = TC[v001.cella(gg[0], gg[1])]; c[0] += 1; c[1] += mod[i] is not None
S['telefon_felismeres'] = {k: round(v, 3) for k, v in FELISM.items()}
def tel_evi_lemorz(per, k, ev):
    n, m = TEL[per][k]; r = min(1.0, (m / n) / FELISM[per])        # felismerési hibára korrigált megmaradás
    return 100 * (1 - r ** (1 / ev)), n
# ---------- Szigeti 31. tábla, 177b bérarány ----------
URES = {'I': (38, 117), 'II': (47, 82), 'III': (18, 70), 'IV': (65, 220), 'V': (98, 401), 'VI': (68, 354), 'VII': (52, 388),
        'VIII': (45, 349), 'IX': (26, 199), 'X': (2, 49)}
BER = json.load(open(I + '177b_stat.json'))['ber_keruletenkent_1933_per_1917']
rows = []
for k in KER:
    l1, n1 = tel_evi_lemorz('1917-1929', k, 12); l2, n2 = tel_evi_lemorz('1929-1936', k, 7)
    rows.append(dict(kerulet=k, tel_n_1917=n1, tel_evi_lemorz_1917_29=round(l1, 2), tel_n_1929=n2, tel_evi_lemorz_1929_36=round(l2, 2),
                     tel_valsagtobblet_pp=round(l2 - l1, 2),
                     tul_evi_valt_1926_31=szak['1926–1931']['valtas_keruletenkent_evi'][k], tul_evi_valt_1931_33=szak['1931–1933']['valtas_keruletenkent_evi'][k],
                     tul_gyorsulas_pp=round(szak['1931–1933']['valtas_keruletenkent_evi'][k] - szak['1926–1931']['valtas_keruletenkent_evi'][k], 2),
                     ures_uzlet_szorzo_29_33=round(URES[k][1] / URES[k][0], 2), ures_uzlet_1933=URES[k][1], ber_1933_per_1917=BER.get(k)))
K = pd.DataFrame(rows); K.to_csv(OUT + 'V004_keruletek.csv', index=False)
kor = {}
for a, b in [('tel_valsagtobblet_pp', 'ures_uzlet_szorzo_29_33'), ('tel_evi_lemorz_1929_36', 'ures_uzlet_szorzo_29_33'),
             ('tel_evi_lemorz_1929_36', 'tul_evi_valt_1931_33'), ('tel_valsagtobblet_pp', 'tul_gyorsulas_pp'),
             ('tul_gyorsulas_pp', 'ures_uzlet_szorzo_29_33'), ('tel_evi_lemorz_1929_36', 'ber_1933_per_1917'),
             ('tul_evi_valt_1931_33', 'ber_1933_per_1917')]:
    kk = K[K.kerulet != 'X'] if 'ures' in b else K          # X.: az üres üzletek alapja 2 – kihagyva
    r, p = spearmanr(kk[a], kk[b]); kor[f'{a} ~ {b}'] = dict(rho=round(r, 2), p=round(p, 3), n=len(kk))
S['kerulet_korrelaciok_spearman'] = kor

# ---------- C) 500 m-es cellák: telefon-megmaradás 1929→36 vs. tulajdonosváltás 1931→33 (174c, biztos) ----------
pal = pd.read_csv(I + '174c_palya_1931_1942.csv', dtype=str, sep=None, engine='python')
pal = pal[(pal.biztos == 'True') & pal.lat.notna()]
HC = collections.defaultdict(lambda: [0, 0])
for lo, la, v in zip(pal.lon.astype(float), pal.lat.astype(float), pal.valt_31_33 == 'True'):
    c = HC[v001.cella(lo, la)]; c[0] += 1; c[1] += v
C = [(TC[c][1] / TC[c][0], HC[c][1] / HC[c][0], TC[c][0], HC[c][0]) for c in TC if TC[c][0] >= 20 and HC.get(c, [0])[0] >= 15]
r, p = spearmanr([x[0] for x in C], [x[1] for x in C])
S['cellak_500m'] = dict(n=len(C), rho_telefon_megmaradas_vs_tulajdonosvaltas_31_33=round(r, 2), p=round(p, 4))
with open(OUT + 'V004_cellak_500m.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['tel_megmaradas_29_36', 'tul_valtas_31_33', 'tel_n', 'haz_n'])
    w.writerows([[round(a, 3), round(b, 3), n, m] for a, b, n, m in C])
json.dump(S, open(OUT + 'V004_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(S, ensure_ascii=False, indent=1, default=str)); print(K.to_string())
