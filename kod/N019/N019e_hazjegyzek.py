# N019e – házjegyzékek: tulajdonosnév + házszám + kerület kapcsolás a többi házjegyzékkel (1926/1931/1933/1942), csoportszintű szavazás; holdout
import pandas as pd, numpy as np
exec(open('N019a_kapcsolasi_javitas.py').read().split('EREDM = []')[0])
own = []
for ev, f, sep in [(1926, '177_haztulajdonosok_1926.csv', ';'), (1931, '174_hazjegyzek_1931.csv', ';'), (1933, '048_haztulajdonosok_1933.csv', ';'), (1942, '172_ingatlanok_1942.csv', ',')]:
    d = pd.read_csv(I + f, sep=sep, dtype=str).drop_duplicates('haz_id').reset_index(drop=True)
    own.append(d.tulajdonos_nev.fillna('').map(lambda s: ' '.join(re.sub(r'[^a-z ]', ' ', fold(s)).split()[:2])))
H['ok'] = pd.concat(own, ignore_index=True).values
HH = H[(H.ok.str.len() >= 6) & H.h.notna()].copy(); HH['h'] = HH.h.astype(int)
def csoport(sub, forras, kulcs):
    m = szavazas(sub, kulcs, forras)
    if 'ker2' in m: pass
    rows = []
    for k, g in m.groupby(['ker', 'kor', 'kt']):
        vc = g.groupby('cel2')['index'].nunique().sort_values(ascending=False)
        rows.append(k + (vc.index[0], int(vc.iloc[0]), vc.iloc[0] / vc.sum(), sub[(sub.ker == k[0]) & (sub.kor == k[1]) & (sub.kt == k[2])].shape[0]))
    return pd.DataFrame(rows, columns=['ker', 'kor', 'kt', 'cel', 'tam', 'arany', 'rekord'])
# holdout: a hiteles csoportok; a csoporton belüli rekordok más jegyzékbeli párjai
D = csoport(HH[HH['all'] != 'ell'], HH, ['ok', 'h', 'ker'])
saj = dict(zip(zip(HH.ker, HH.kor, HH.kt), HH.cel)); D['jo'] = [saj[(a, b, c)] == d for a, b, c, d in zip(D.ker, D.kor, D.kt, D.cel)]
for tam in (1, 2, 3, 5):
    for ar in (.6, .8):
        s = D[(D.tam >= tam) & (D.arany >= ar)]; print(f'holdout tam>={tam} arany>={ar}: n={len(s)} pontosság={100*s.jo.mean():.1f}%')
U = csoport(HH[HH['all'] == 'ell'], HH, ['ok', 'h', 'ker'])
U['nev'] = [NEVE.get((a, b, c), c) for a, b, c in zip(U.ker, U.kor, U.cel)]
U['alak'] = [HH[(HH.ker == a) & (HH.kor == b) & (HH.kt == c)].alak.mode().iloc[0] for a, b, c in zip(U.ker, U.kor, U.kt)]
ok = U[(U.tam >= 2) & (U.arany >= .8)]
osszes_ell = H[H['all'] == 'ell']
print('ellenőrizendő házjegyzéki rekord:', len(osszes_ell), 'csoport:', osszes_ell.groupby(['ker', 'kor', 'kt']).ngroups)
fel = osszes_ell.merge(ok[['ker', 'kor', 'kt']], on=['ker', 'kor', 'kt'])
print('feloldott csoport:', len(ok), 'rekord:', len(fel))
pd.set_option('display.width', 200)
print(ok.sort_values('rekord', ascending=False).head(30)[['ker', 'kor', 'alak', 'nev', 'tam', 'arany', 'rekord']].to_string(index=False))
D.to_pickle('H_holdout.pkl'); U.to_pickle('H_jeloltek.pkl')
