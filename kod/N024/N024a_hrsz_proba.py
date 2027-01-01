# N024a – helyrajzi szám alapú házösszekötés (1926/1931/1942 → 1933) próbája.
# Referencia: a cím szerinti egyértelmű kapcsolás (kerület + javított utcakulcs + házszám), ahol mindkettő létezik.
import pandas as pd, re, json, collections
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
F = {1926: ('177_haztulajdonosok_1926.csv', ';'), 1931: ('174_hazjegyzek_1931.csv', ';'), 1933: ('048_haztulajdonosok_1933.csv', ';'), 1942: ('172_ingatlanok_1942.csv', ',')}
BUDA = {'I', 'II', 'III', 'XI', 'XII'}
def hn(s):
    s = re.sub(r'\s+', '', str(s or '')).replace('.', '').replace(',', '/')
    return s if re.match(r'^\d+(/\d+)?$', s) else None
def hlista(row):
    out = set()
    if 'hrsz_mind' in row and isinstance(row['hrsz_mind'], str):
        try: out |= {hn(x) for x in json.loads(row['hrsz_mind'])}
        except Exception: pass
    out.add(hn(row['helyrajzi_szam'])); out.discard(None); return out
D = {ev: pd.read_csv(I + f, sep=s, dtype=str).drop_duplicates('haz_id') for ev, (f, s) in F.items()}
for d in D.values():
    d['ker'] = d.kerulet.fillna('').str.strip().str.upper(); d['old'] = d.ker.map(lambda k: 'B' if k in BUDA else ('P' if k else ''))
    d['hl'] = [hlista(r) for r in d[['helyrajzi_szam'] + (['hrsz_mind'] if 'hrsz_mind' in d else [])].to_dict('records')]
    d['h1'] = d.helyrajzi_szam.map(hn)
# 1933-as index: (oldal, hrsz) és (ker, hrsz) → haz_id-k
t = D[1933]
idx_side, idx_ker, idx_any, idx_torzs = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
for hid, o, k, hl in zip(t.haz_id, t.old, t.ker, t.hl):
    for h in hl:
        idx_side[(o, h)].add(hid); idx_ker[(k, h)].add(hid); idx_any[h].add(hid); idx_torzs[(o, h.split('/')[0])].add(hid)
# referencia: cím szerinti kapcsolás az N022-ből
K = pd.read_pickle('/home/claude/N022/hazkapcsolas_N022.pkl')
H = pd.read_pickle('/home/claude/N019/alap.pkl')['H']
h33 = H[H.ev == 1933]; cnt = collections.Counter(zip(h33.ker, h33.kt, h33.h))
CIM = {(k, u, h): hid for k, u, h, hid in zip(h33.ker, h33.kt, h33.h, h33.haz_id) if h == h and cnt[(k, u, h)] == 1}
ref = {hid: CIM.get((k, u, h)) for hid, k, u, h in zip(H.haz_id, H.ker, H.kt, H.h)}
res = []
for ev in (1926, 1931, 1942):
    d = D[ev]
    for nev, fn in [('oldal+hrsz', lambda r: set().union(*[idx_side[(r.old, h)] for h in r.hl]) if r.hl else set()),
                    ('kerulet+hrsz', lambda r: set().union(*[idx_ker[(r.ker, h)] for h in r.hl]) if r.hl else set()),
                    ('hrsz (városi)', lambda r: set().union(*[idx_any[h] for h in r.hl]) if r.hl else set()),
                    ('oldal+törzsszám', lambda r: set().union(*[idx_torzs[(r.old, h.split('/')[0])] for h in r.hl]) if r.hl else set())]:
        c = [fn(r) for r in d.itertuples()]
        uniq = [next(iter(x)) if len(x) == 1 else None for x in c]
        rr = [ref.get(h) for h in d.haz_id]
        both = [(u, r) for u, r in zip(uniq, rr) if u and r]
        res.append(dict(ev=ev, modszer=nev, haz=len(d), hrsz_van=int(d.hl.map(bool).sum()), egyertelmu=sum(u is not None for u in uniq),
                        tobb_jelolt=sum(len(x) > 1 for x in c), proba_n=len(both), pontossag=round(sum(u == r for u, r in both) / max(1, len(both)), 4)))
R = pd.DataFrame(res); print(R.to_string(index=False)); R.to_csv('N024_hrsz_proba.csv', index=False)
pd.to_pickle(D, 'D_hazjegyzekek.pkl')
