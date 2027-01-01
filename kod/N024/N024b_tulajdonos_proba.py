# N024b – független döntőbíró: a tulajdonos nevének egyezése (1931→1933 két év, a tulajdon ritkán vált)
import pandas as pd, collections, re, unicodedata
from rapidfuzz import fuzz
D = pd.read_pickle('D_hazjegyzekek.pkl'); t = D[1933].set_index('haz_id')
def nn(s): s = unicodedata.normalize('NFKD', str(s or '').lower()).encode('ascii', 'ignore').decode(); return re.sub(r'[^a-z ]', ' ', s)
idx = collections.defaultdict(set)
for hid, o, hl in zip(t.index, t.old, t.hl):
    for h in hl: idx[(o, h)].add(hid)
H = pd.read_pickle('/home/claude/N019/alap.pkl')['H']; h33 = H[H.ev == 1933]
cnt = collections.Counter(zip(h33.ker, h33.kt, h33.h))
CIM = {(k, u, h): hid for k, u, h, hid in zip(h33.ker, h33.kt, h33.h, h33.haz_id) if h == h and cnt[(k, u, h)] == 1}
ref = {hid: CIM.get((k, u, h)) for hid, k, u, h in zip(H.haz_id, H.ker, H.kt, H.h)}
def egyezik(a, b):
    a, b = nn(a), nn(b)
    return None if len(a.strip()) < 4 or len(b.strip()) < 4 else fuzz.token_set_ratio(a, b) >= 85
out = []
for ev in (1926, 1931, 1942):
    d = D[ev]; rows = []
    for r in d.itertuples():
        c = set().union(*[idx[(r.old, h)] for h in r.hl]) if r.hl else set()
        hu = next(iter(c)) if len(c) == 1 else None; cu = ref.get(r.haz_id)
        rows.append((r.haz_id, r.tulajdonos_nev, hu, cu))
    X = pd.DataFrame(rows, columns=['haz_id', 'tul', 'hrsz_link', 'cim_link'])
    X['t_h'] = [egyezik(a, t.at[b, 'tulajdonos_nev']) if isinstance(b, str) else None for a, b in zip(X.tul, X.hrsz_link)]
    X['t_c'] = [egyezik(a, t.at[b, 'tulajdonos_nev']) if isinstance(b, str) else None for a, b in zip(X.tul, X.cim_link)]
    agree = X.hrsz_link.notna() & X.cim_link.notna() & (X.hrsz_link == X.cim_link)
    dis = X.hrsz_link.notna() & X.cim_link.notna() & (X.hrsz_link != X.cim_link)
    only_h = X.hrsz_link.notna() & X.cim_link.isna()
    def rate(m, col): s = X.loc[m, col].dropna(); return f"{s.mean():.3f} (n={len(s)})"
    out.append(dict(ev=ev, egyezo_kapcs_tulaj=rate(agree, 't_h'), elter_hrsz_tulaj=rate(dis, 't_h'), elter_cim_tulaj=rate(dis, 't_c'),
                    csak_hrsz_tulaj=rate(only_h, 't_h'), csak_hrsz_n=int(only_h.sum())))
    X.to_pickle(f'X_{ev}.pkl')
print(pd.DataFrame(out).to_string(index=False))
