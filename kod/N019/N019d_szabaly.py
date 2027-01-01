# N019d – az elfogadási szabály összerakása és alkalmazása az ellenőrizendő rekordokra
import pandas as pd, numpy as np, json
exec(open('N019a_kapcsolasi_javitas.py').read().split('EREDM = []')[0])
RES = pd.read_pickle('rekordszint.pkl')
T_, N_ = RES['T'], RES['N']
X = P[['ev', 'kor', 'ker', 'kt', 'all', 'cel', 'alak']].join(T_[['cel2', 'kotet', 'egyhangu', 'azonos_korszak']].add_suffix('_t')).join(N_[['cel2', 'kotet', 'egyhangu', 'azonos_korszak']].add_suffix('_n'))
r1 = X.cel2_t.notna() & (X.cel2_t == X.cel2_n) & (X.egyhangu_t == True) & (X.egyhangu_n == True)
r2 = (X.kotet_t >= 3) & (X.egyhangu_t == True) & (X.azonos_korszak_t == True) & ~(X.cel2_n.notna() & (X.cel2_n != X.cel2_t))
r3 = (X.kotet_n >= 2) & (X.egyhangu_n == True) & (X.azonos_korszak_n == True) & ~(X.cel2_t.notna() & (X.cel2_t != X.cel2_n))
X['szabaly'] = np.select([r1, r2, r3], ['T=N', 'T≥3 kötet', 'N≥2 kötet'], '')
X['javaslat'] = np.where(r1 | r2, X.cel2_t, np.where(r3, X.cel2_n, None))
h = X[(X['all'] != 'ell') & (X.szabaly != '')]
M = h.groupby('szabaly').apply(lambda g: pd.Series({'n': len(g), 'pontossag_%': round(100 * (g.javaslat == g.cel).mean(), 1)}))
M.loc['összesen'] = [len(h), round(100 * (h.javaslat == h.cel).mean(), 1)]
print('HOLDOUT (hiteles rekordok)'); print(M)
U = X[X['all'] == 'ell']
print('ellenőrizendő telefonkönyvi rekord:', len(U), '| ebből feloldva:', (U.szabaly != '').sum())
print(U[U.szabaly != ''].groupby('szabaly').size())
# minta
pd.set_option('display.width', 200)
s = U[U.szabaly != ''].sample(25, random_state=3)
s = s.assign(javasolt_nev=[NEVE.get((k, ko, j), j) for k, ko, j in zip(s.ker, s.kor, s.javaslat)])
print(s[['ev', 'ker', 'alak', 'javasolt_nev', 'szabaly']].to_string())
X.to_pickle('X_dontes.pkl'); M.to_csv('N019_holdout_szabaly.csv')
