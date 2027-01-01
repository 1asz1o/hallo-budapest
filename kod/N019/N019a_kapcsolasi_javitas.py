# N019a – ellenőrizendő utcanév-csoportok gépi feloldása kapcsolással (nem betűhasonlósággal):
#  T: telefonkönyv – ugyanaz a hívószám + házszám más kötetben, ahol az utcanév már hiteles vagy elfogadott;
#  N: telefonkönyv – ugyanaz az előfizetőnév (első két szó) + házszám + kerület más kötetben;
#  H: házjegyzék – ugyanaz a helyrajzi szám ugyanabban a kerületben egy másik házjegyzékben (1926/1931/1933/1942);
#  S: házjegyzék – sorrend: a jegyzék utcánként, ábécérendben halad; a hibás fejléc előtti és utáni hiteles utca közé eső,
#     betűben is hasonló törzsnév (csak egyetlen jelölt esetén).
# Minden módszert holdouttal mérünk: a már hiteles csoportokra ugyanígy jósolunk, és megnézzük, a saját nevüket kapják-e vissza.
import pandas as pd, numpy as np, re, json, collections, sys
from rapidfuzz import fuzz
sys.path.insert(0, '/home/claude/N017'); from kulcs import bont, fold
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
exec(open('/home/claude/N017/N017a_utcanev_leltar.py').read().split('L = []')[0].split("A = pd.read_pickle")[0])   # importok
src = open('/home/claude/N017/N017a_utcanev_leltar.py').read()
exec(src[src.index('def kor('):src.index('L = []')])                                                                 # kor(), tisztit()
L = pd.read_pickle('/home/claude/N017/leltar.pkl'); T = pd.read_pickle('/home/claude/N017/torzs.pkl'); G = pd.read_pickle('/home/claude/N017/valtozatok.pkl')
O = pd.read_pickle('/home/claude/N016/out_a.pkl')
IG = pd.read_csv('/home/claude/N018/N018_idogep_ellenorzes.csv')
igok = set(zip(IG.loc[IG.idogep_ellenorzes == 'kerulet_egyezik', 'Kerület'].fillna(''), IG.loc[IG.idogep_ellenorzes == 'kerulet_egyezik', 'Korszak'],
               IG.loc[IG.idogep_ellenorzes == 'kerulet_egyezik', 'Leggyakoribb alak']))
# --- csoportállapot: torzs / elfogadott (cél = hiteles kulcs) / ellenőrizendő
ELL = {'nem_illesztheto', 'gyenge_hasonlosag', 'tobb_jelolt', 'ocr_valoszinu', 'helynev_nem_utca', 'tul_rovid'}
ALL = {}; NEVE = {}
for r in T[T.torzs].itertuples(): ALL[(r.ker, r.kor, r.kt)] = ('torzs', r.kt); NEVE[(r.ker, r.kor, r.kt)] = r.alak
for r in G.itertuples():
    k = (r.ker, r.kor, r.kt)
    if (r.ker, r.kor, r.alak) in igok: ALL[k] = ('elfogadott', r.kt); NEVE[k] = r.alak
    elif r.osztaly in ELL: ALL[k] = ('ell', None)
    elif r.osztaly in ('ervenyes_ritka_nev',): ALL[k] = ('elfogadott', r.kt); NEVE[k] = r.alak
    else: ALL[k] = ('elfogadott', r.torzs_kulcs); NEVE[(r.ker, r.kor, r.torzs_kulcs)] = NEVE.get((r.ker, r.kor, r.torzs_kulcs), r.torzsnev)
for r in T.itertuples(): NEVE.setdefault((r.ker, r.kor, r.kt), r.alak)
def allapot(ker, ko, kt): return ALL.get((ker, ko, kt), ('torzs', kt))
# --- telefonkönyvi rekordok
P = L[L.forras == 'telefonkonyv'].copy()
P['tel'] = O.tel.iloc[P.index].astype(str).str.replace(r'\D', '', regex=True).values
P['nk'] = O.nev.iloc[P.index].astype(str).map(lambda s: ' '.join(re.sub(r'[^a-z ]', ' ', fold(s)).split()[:2])).values
st = [allapot(a, b, c) for a, b, c in zip(P.ker, P.kor, P.kt)]
P['all'] = [s[0] for s in st]; P['cel'] = [s[1] for s in st]
P = P[P.h.notna()]
P['h'] = P.h.astype(int)
# --- házjegyzéki rekordok (sorrenddel és helyrajzi számmal)
H = []
for ev, f, sep in [(1926, '177_haztulajdonosok_1926.csv', ';'), (1931, '174_hazjegyzek_1931.csv', ';'), (1933, '048_haztulajdonosok_1933.csv', ';'), (1942, '172_ingatlanok_1942.csv', ',')]:
    d = pd.read_csv(I + f, sep=sep, dtype=str).drop_duplicates('haz_id').reset_index(drop=True)
    H.append(pd.DataFrame(dict(ev=ev, sor=np.arange(len(d)), haz_id=d.haz_id, ker=d.kerulet.fillna('').str.strip().str.upper(), alak=d.utca.map(tisztit),
                               h=pd.to_numeric(d.hazszam.astype(str).str.extract(r'^\s*(\d+)')[0], errors='coerce'),
                               hrsz=d.helyrajzi_szam.astype(str).str.extract(r'(\d+(?:/\d+)?)')[0])))
H = pd.concat(H, ignore_index=True); H['kor'] = H.ev.map(kor)
BT = {a: bont(a) for a in H.alak.unique()}; H['kt'] = H.alak.map(lambda a: '#'.join(BT[a]))
st = [allapot(a, b, c) for a, b, c in zip(H.ker, H.kor, H.kt)]
H['all'] = [s[0] for s in st]; H['cel'] = [s[1] for s in st]

def szavazas(rek, kulcs_oszlopok, forras, csak_mas_ev=True):
    """rek: rekordok 'all','cel' oszlopokkal. A kulcs szerint összekapcsolt, más évből való, hiteles/elfogadott rekordok célutcái."""
    extra = [c for c in ['ev', 'kor', 'cel', 'ker'] if c not in kulcs_oszlopok]
    ok = forras[forras['all'] != 'ell'][kulcs_oszlopok + extra].rename(columns={c: c + '2' for c in extra})
    m = rek.reset_index().merge(ok, on=kulcs_oszlopok, how='inner')
    if csak_mas_ev: m = m[m.ev != m.ev2]
    return m
def csoport_dontes(m, min_tam=2, min_arany=.8):
    out = {}
    for k, g in m.groupby(['ker', 'kor', 'kt']):
        azonos = g[g.kor2 == g.kor]                                 # elsőként azonos korszak: a név nem változhatott
        use = azonos if len(azonos) else g
        vc = use.groupby('cel2')['index'].nunique().sort_values(ascending=False)   # rekordonként egy szavazat
        tam, osz = vc.iloc[0], vc.sum()
        out[k] = (vc.index[0], int(tam), round(tam / osz, 2), 'azonos_korszak' if len(azonos) else 'mas_korszak')
    return out
def merni(nev, rek, kulcs, forras, **kw):
    """holdout: a hiteles csoportok rekordjaira jóslunk, a célt (cel) ismerjük"""
    m = szavazas(rek[rek['all'] != 'ell'], kulcs, forras)
    d = csoport_dontes(m, **kw)
    sajat = {k: c for k, c in zip(zip(rek.ker, rek.kor, rek.kt), rek.cel)}
    jo = [(v[0] == sajat[k]) for k, v in d.items() if v[3] == 'azonos_korszak']
    jo2 = [(v[0] == sajat[k]) for k, v in d.items() if v[3] == 'mas_korszak']
    return dict(modszer=nev, csoport_azonos_korszak=len(jo), pontossag_azonos=round(100 * np.mean(jo), 1) if jo else None,
                csoport_mas_korszak=len(jo2), pontossag_mas=round(100 * np.mean(jo2), 1) if jo2 else None)
EREDM = []; MER = []
for nev, rek, kulcs, forras, kw in [
        ('T_hivoszam_hazszam', P[P.tel.str.len() >= 4], ['tel', 'h'], P[P.tel.str.len() >= 4], dict(min_tam=1, min_arany=.8)),
        ('N_nev_hazszam_kerulet', P[P.nk.str.len() >= 6], ['nk', 'h', 'ker'], P[P.nk.str.len() >= 6], dict(min_tam=1, min_arany=.8)),
        ('H_helyrajzi_szam', H[H.hrsz.notna() & (H.ker != '')], ['hrsz', 'ker'], H[H.hrsz.notna() & (H.ker != '')], dict(min_tam=2, min_arany=.8))]:
    MER.append(merni(nev, rek, kulcs, forras, **kw))
    m = szavazas(rek[rek['all'] == 'ell'], kulcs, forras)
    for k, v in csoport_dontes(m, **kw).items(): EREDM.append((nev,) + k + v)
M = pd.DataFrame(MER); print(M.to_string(index=False))
R = pd.DataFrame(EREDM, columns=['modszer', 'ker', 'kor', 'kt', 'cel', 'tamogatas', 'arany', 'kapcsolat'])
R.to_pickle('jeloltek_TNH.pkl'); M.to_csv('N019_holdout_TNH.csv', index=False)
pd.to_pickle(dict(P=P, H=H, NEVE=NEVE, ALL=ALL), 'alap.pkl')
print(R.groupby(['modszer', 'kapcsolat']).size())
