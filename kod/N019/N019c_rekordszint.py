# N019c – rekordszintű kapcsolás: minden egyes rekordot a más kötetekben talált párjai (azonos hívószám+házszám, ill. név+házszám+kerület)
# utcája alapján javítunk; holdout rekordszinten, a kapcsolt kötetek száma és egyetértése szerint.
import pandas as pd, numpy as np
exec(open('N019a_kapcsolasi_javitas.py').read().split('EREDM = []')[0])
def linkek(sub, kulcs, forras):
    extra = [c for c in ['ev', 'kor', 'cel', 'ker'] if c not in kulcs]
    ok = forras[forras['all'] != 'ell'][kulcs + extra].rename(columns={c: c + '2' for c in extra})
    m = sub.reset_index()[['index', 'ev', 'kor', 'ker', 'kt', 'cel', 'all'] + [c for c in kulcs if c not in ('ker',)]].merge(ok, on=kulcs, how='inner')
    m = m[m.ev != m.ev2]
    if 'ker2' in m: m = m[(m.ker2 == m.ker) | (m.ker2 == '') | (m.ker == '')]   # kerület ne mondjon ellent
    return m
def rekord_dontes(m):
    m = m.copy(); m['azonos'] = m.kor2 == m.kor
    # azonos korszakbeli párok elsőbbsége
    has = m.groupby('index').azonos.transform('max'); m = m[m.azonos | ~has]
    g = m.groupby(['index', 'cel2']).ev2.nunique().rename('kotet').reset_index()
    tot = g.groupby('index').kotet.sum(); best = g.sort_values('kotet', ascending=False).drop_duplicates('index').set_index('index')
    best['osszes'] = tot; best['egyhangu'] = best.kotet == best.osszes
    best['azonos_korszak'] = m.groupby('index').azonos.max()
    return best
RES = {}
for nev, rek, kulcs in [('T', P[P.tel.str.len() >= 4], ['tel', 'h']), ('N', P[P.nk.str.len() >= 6], ['nk', 'h', 'ker'])]:
    B = rekord_dontes(linkek(rek, kulcs, rek)); B = B.join(rek[['all', 'cel', 'ker', 'kor', 'kt']])
    RES[nev] = B
    h = B[B['all'] != 'ell']; h = h.assign(jo=h.cel2 == h.cel)
    print('==', nev, 'holdout rekord', len(h))
    for k in (1, 2, 3):
        for egy in (False, True):
            s = h[(h.kotet >= k) & (h.egyhangu | ~egy)]
            print(f'  kötet>={k} egyhangú={egy}: n={len(s)} pontosság={100*s.jo.mean():.1f}%  azonos korszak: {100*s[s.azonos_korszak].jo.mean():.1f}% (n={s.azonos_korszak.sum()})')
# T és N együtt rekordszinten
TN = RES['T'][['cel2', 'kotet', 'egyhangu', 'azonos_korszak']].join(RES['N'][['cel2', 'kotet', 'egyhangu']], how='inner', rsuffix='_n')
TN = TN.join(P[['all', 'cel']]); h = TN[TN['all'] != 'ell']
s = h[(h.cel2 == h.cel2_n) & h.egyhangu & h.egyhangu_n]; print('T=N egyhangú, holdout: n', len(s), 'pontosság', round(100 * (s.cel2 == s.cel).mean(), 1))
pd.to_pickle(RES, 'rekordszint.pkl')
