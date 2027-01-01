# N012b – valószínűségi személyazonosítás (Fellegi–Sunter, EM-mel becsült m/u-valószínűségek) és korlátos klaszterezés
import re, json, collections, sys
import numpy as np, pandas as pd
from rapidfuzz import fuzz
from rapidfuzz.process import cdist
OUT = '/home/claude/N012/out/'
D = pd.read_pickle(OUT + 'N012_rekordok.pkl').reset_index(drop=True)
P = D[~D.szervezet & D.nkey.str.count(' ').eq(1)].copy()
P['bk'] = P.giv + '|' + P.sur.str[:3]
freq = P.nkey.value_counts()
# foglalkozás-tövek (5 betűs előtagok) és ágazat
STOP = {'budap', 'lakas', 'iroda', 'uzlet', 'tulaj', 'kozpo', 'telep'}
def occ(r):
    t = set(w[:5] for w in re.findall(r'[a-z]{5,}', (r.foglalkozas or '').lower().encode('ascii', 'ignore').decode() if isinstance(r.foglalkozas, str) else '')) - STOP
    if isinstance(r.agazat, str) and r.agazat: t.add('AG:' + r.agazat)
    return frozenset(t)
P['occ'] = [occ(r) for r in P.itertuples()]
P['slot'] = P.forras + ':' + P.ev.astype(str)
idx = P.index.values
rows = []
for bk, g in P.groupby('bk'):
    if len(g) < 2: continue
    ii = g.index.values; sur = g.sur.tolist(); nk = g.nkey.tolist()
    S = cdist(sur, sur, scorer=fuzz.ratio) if len(g) > 1 else None
    for a in range(len(ii)):
        for b in range(a + 1, len(ii)):
            s = S[a, b]
            if s < 80: continue
            ra, rb = P.loc[ii[a]], P.loc[ii[b]]
            same_slot = ra.slot == rb.slot
            if same_slot and ra.forras == 'telefonkonyv': continue
            nm = 3 if nk[a] == nk[b] else (2 if s >= 90 else 1)
            if ra.utca and rb.utca and isinstance(ra.utca, str) and isinstance(rb.utca, str):
                if ra.utca == rb.utca: ad = 4 if (ra.hsz == rb.hsz and ra.hsz == ra.hsz) else 3
                elif ra.ker and rb.ker and ra.ker == rb.ker: ad = 2
                else: ad = 1
            else: ad = 9
            if same_slot and ad != 4: continue                      # ugyanazon kötetben csak az azonos lakcímű tulajdonos- / jegyzőrekord lehet ugyanaz
            oa, ob = ra.occ, rb.occ
            oc = 9 if (not oa or not ob) else (2 if oa & ob else 0)
            da, db = ra.dr, rb.dr
            dr = 1 if (da and db) else (0 if da != db else 2)
            gp = abs(ra.ev - rb.ev); gp = 0 if gp <= 3 else (1 if gp <= 10 else 2)
            f = freq.get(nk[a], 1); fr = 1 if f <= 3 else (2 if f <= 15 else 3)
            rows.append((ii[a], ii[b], nm, ad, oc, dr, gp, fr))
C = pd.DataFrame(rows, columns=['a', 'b', 'nm', 'ad', 'oc', 'dr', 'gp', 'fr'])
print('párok', len(C))
FE = ['nm', 'ad', 'oc', 'dr', 'gp', 'fr']
pat = C.groupby(FE).size().reset_index(name='n')
# ---------- EM ----------
lev = {f: sorted(C[f].unique()) for f in FE}
init_m = {'nm': {3: .8, 2: .15, 1: .05}, 'ad': {4: .45, 3: .1, 2: .1, 1: .05, 9: .3}, 'oc': {2: .3, 0: .1, 9: .6}, 'dr': {1: .2, 0: .1, 2: .7}, 'gp': {0: .5, 1: .35, 2: .15}, 'fr': {1: .4, 2: .35, 3: .25}}
m = {f: {l: init_m[f].get(l, .05) for l in lev[f]} for f in FE}
u = {f: {l: float((C[f] == l).mean()) for l in lev[f]} for f in FE}
lam = 0.1
for it in range(200):
    pm = lam * np.prod([pat[f].map(m[f]).values for f in FE], axis=0)
    pu = (1 - lam) * np.prod([pat[f].map(u[f]).values for f in FE], axis=0)
    g = pm / (pm + pu); w = pat.n.values
    lam_new = float((g * w).sum() / w.sum())
    for f in FE:
        for l in lev[f]:
            s = pat[f].values == l
            m[f][l] = max(float((g * w)[s].sum() / (g * w).sum()), 1e-6)
            u[f][l] = max(float(((1 - g) * w)[s].sum() / ((1 - g) * w).sum()), 1e-6)
    if abs(lam_new - lam) < 1e-7: break
    lam = lam_new
pat['p'] = g
C = C.merge(pat[FE + ['p']], on=FE, how='left')
EMS = dict(iteracio=it, lambda_=round(lam, 4), m={f: {str(k): round(v, 4) for k, v in m[f].items()} for f in FE}, u={f: {str(k): round(v, 4) for k, v in u[f].items()} for f in FE},
           sulyok={f: {str(k): round(float(np.log2(m[f][k] / u[f][k])), 2) for k in m[f]} for f in FE})
print(json.dumps(EMS, ensure_ascii=False))
# ---------- korlátos klaszterezés (unió csökkenő p szerint; ütközés: ugyanazon kötet két különböző lakcíme egy klaszterben, a jegyzőket és tulajdonosokat leszámítva legfeljebb 2 cím) ----------
par = list(range(len(D))); slots = {i: collections.defaultdict(set) for i in P.index}
for i in P.index:
    r = P.loc[i]; slots[i][r.slot].add((r.utca, r.hsz) if isinstance(r.utca, str) else ('?', i))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
acc = rej = 0
C = C.sort_values('p', ascending=False)
for a, b, p in zip(C.a.values, C.b.values, C.p.values):
    if p < 0.75: break
    ra, rb = find(a), find(b)
    if ra == rb: continue
    ok = True
    for sl, adr in slots[rb].items():
        if sl in slots[ra]:
            merged = {x for x in (slots[ra][sl] | adr) if x[0] != '?'}
            if len(merged) > 2: ok = False; break
    if not ok: rej += 1; continue
    par[rb] = ra
    for sl, adr in slots[rb].items(): slots[ra][sl] |= adr
    acc += 1
P['szemely_id'] = ['S' + str(find(i)) for i in P.index]
ST = dict(par_osszes=len(C), em=EMS, kapcsolat_p95=int((C.p >= .95).sum()), kapcsolat_p75=int(((C.p >= .75) & (C.p < .95)).sum()), kapcsolat_p50=int(((C.p >= .5) & (C.p < .75)).sum()),
          elfogadott_egyesites=acc, elutasitott_utkozes=rej)
cl = P.groupby('szemely_id')
sz = cl.size(); src = cl.forras.nunique(); yrs = cl.ev.nunique()
ST['szemely_rekord'] = len(P); ST['szemely_entitas'] = int(len(sz)); ST['tobb_rekordos'] = int((sz > 1).sum())
ST['tobb_forrasu'] = int((src > 1).sum()); ST['forraskombinaciok'] = cl.forras.apply(lambda s: '+'.join(sorted(set(s)))).value_counts().head(8).to_dict()
ST['evek_szama_eloszlas'] = yrs.value_counts().sort_index().head(12).to_dict()
P[['rec_id', 'szemely_id', 'nkey', 'forras', 'ev']].to_csv(OUT + 'N012_szemely_rekord_BELSO.csv', sep=';', index=False)
C.to_pickle(OUT + 'N012_parok.pkl')
P.to_pickle(OUT + 'N012_szemely_rekordok.pkl')
json.dump(ST, open(OUT + 'N012_stat_kapcsolas.json', 'w'), ensure_ascii=False, indent=1, default=int)
print(json.dumps({k: v for k, v in ST.items() if k != 'em'}, ensure_ascii=False, indent=1, default=int))
