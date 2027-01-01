# N019g – házjegyzékek: két független kapcsolás egyezése (tulajdonos+házszám ↔ helyrajzi szám), holdouttal; + a sorrend-módszer
import pandas as pd, numpy as np
exec(open('N019a_kapcsolasi_javitas.py').read().split('EREDM = []')[0])
def csop(sub, forras, kulcs):
    m = szavazas(sub, kulcs, forras); rows = []
    for k, g in m.groupby(['ker', 'kor', 'kt']):
        vc = g.groupby('cel2')['index'].nunique().sort_values(ascending=False)
        rows.append(k + (vc.index[0], int(vc.iloc[0]), vc.iloc[0] / vc.sum()))
    return pd.DataFrame(rows, columns=['ker', 'kor', 'kt', 'cel', 'tam', 'arany'])
HR = H[H.hrsz.notna() & (H.ker != '')]
DH = csop(HR[HR['all'] != 'ell'], HR, ['hrsz', 'ker']); UH = csop(HR[HR['all'] == 'ell'], HR, ['hrsz', 'ker'])
DO = pd.read_pickle('H_holdout.pkl'); UO = pd.read_pickle('H_jeloltek.pkl')
k = ['ker', 'kor', 'kt']
A = DO.merge(DH, on=k, suffixes=('_o', '_h'))
saj = dict(zip(zip(H.ker, H.kor, H.kt), H.cel))
A['jo'] = [saj[(a, b, c)] == d for a, b, c, d in zip(A.ker, A.kor, A.kt, A.cel_o)]
for tam in (1, 2):
    s = A[(A.cel_o == A.cel_h) & (A.tam_o >= tam) & (A.tam_h >= tam)]; print(f'holdout O=H, tám>={tam}: n={len(s)} pontosság={100*s.jo.mean():.1f}%')
B = UO.merge(UH, on=k, suffixes=('_o', '_h'))
ok = B[(B.cel_o == B.cel_h) & (B.tam_o >= 2) & (B.tam_h >= 2)]
S = pd.read_pickle('S_eredmeny.pkl'); S = S[S.cel.notna()]
ok_s = S.groupby(['ker', 'kor', 'kt']).cel.agg(lambda s: s.mode().iloc[0]).reset_index()
OK95 = UO[(UO.tam >= 2) & (UO.arany >= .8) & (UO.sim >= 65)][k + ['cel']]
D = pd.concat([ok[k + ['cel_o']].rename(columns={'cel_o': 'cel'}).assign(m='tulajdonos=hrsz'), ok_s.assign(m='sorrend'), OK95.assign(m='tulajdonos+hasonlóság')])
# ütköző döntések kiszűrése
c = D.groupby(k).cel.nunique(); D = D[D.set_index(k).index.map(lambda x: c[x] == 1)]
D = D.groupby(k).agg(cel=('cel', 'first'), modszer=('m', lambda s: ' + '.join(sorted(set(s))))).reset_index()
ell = H[H['all'] == 'ell']; fel = ell.merge(D, on=k)
print('házjegyzéki ellenőrizendő rekord:', len(ell), '| feloldva:', len(fel), '| csoport:', len(D))
print(D.modszer.value_counts())
D.to_pickle('H_dontes.pkl')
