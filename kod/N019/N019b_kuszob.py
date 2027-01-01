# N019b – küszöbök kalibrálása holdouton: támogatás, arány, T és N egyezése, betűhasonlóság (vázszinten), házszám-sorozat egyezése
import pandas as pd, numpy as np, sys
from rapidfuzz import fuzz
exec(open('N019a_kapcsolasi_javitas.py').read().split('EREDM = []')[0])
def reszletes(rek, kulcs, forras, holdout):
    sub = rek[rek['all'] != 'ell'] if holdout else rek[rek['all'] == 'ell']
    m = szavazas(sub, kulcs, forras)
    rows = []
    for k, g in m.groupby(['ker', 'kor', 'kt']):
        az = g[g.kor2 == g.kor]; use = az if len(az) else g
        vc = use.groupby('cel2')['index'].nunique().sort_values(ascending=False)
        n_rek = sub[(sub.ker == k[0]) & (sub.kor == k[1]) & (sub.kt == k[2])].shape[0] if False else None
        rows.append(k + (vc.index[0], int(vc.iloc[0]), vc.iloc[0] / vc.sum(), len(az) > 0))
    D = pd.DataFrame(rows, columns=['ker', 'kor', 'kt', 'cel', 'tam', 'arany', 'azonos'])
    if holdout:
        sajat = dict(zip(zip(sub.ker, sub.kor, sub.kt), sub.cel)); D['jo'] = [sajat[(a, b, c)] == d for a, b, c, d in zip(D.ker, D.kor, D.kt, D.cel)]
    return D
def hason(kt, cel): return fuzz.ratio(kt.split('#')[0], cel.split('#')[0])
out = {}
for nev, rek, kulcs in [('T', P[P.tel.str.len() >= 4], ['tel', 'h']), ('N', P[P.nk.str.len() >= 6], ['nk', 'h', 'ker'])]:
    for ho in (True, False):
        D = reszletes(rek, kulcs, rek, ho); D['sim'] = [hason(a, b) for a, b in zip(D.kt, D.cel)]; out[(nev, ho)] = D
for nev in 'TN':
    D = out[(nev, True)]
    print('==', nev, 'holdout', len(D))
    for tam in (1, 2, 3):
        for ar in (.6, .8, 1.0):
            for sim in (0, 40, 55):
                s = D[(D.tam >= tam) & (D.arany >= ar) & (D.sim >= sim)]
                print(f'tam>={tam} arany>={ar} sim>={sim}: n={len(s)} pontosság={100*s.jo.mean():.1f}%  (azonos korszak {100*s[s.azonos].jo.mean():.1f}%)')
# T és N együtt
A = out[('T', True)].merge(out[('N', True)], on=['ker', 'kor', 'kt'], suffixes=('_t', '_n'))
s = A[A.cel_t == A.cel_n]; print('T=N egyezik holdout: n', len(s), 'pontosság', round(100 * s.jo_t.mean(), 1))
pd.to_pickle(out, 'reszletes.pkl')
