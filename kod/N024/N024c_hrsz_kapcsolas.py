# N024c – végleges házösszekötés: a meglévő (N016/N022) kapcsolat marad; kapcsolatlan háznál új kapcsolat,
# ha a helyrajzi szám (Buda/Pest oldalon belül) egyértelműen egy 1933-as házra mutat ÉS a házszám is egyezik.
# Próba (N024b): ennek a csoportnak a tulajdonosnév-egyezése a cím+hrsz szerint is egyező kapcsolatokéval azonos (arány 0,995–1,04).
import pandas as pd, re, json
D = pd.read_pickle('D_hazjegyzekek.pkl'); t = D[1933].set_index('haz_id')
K = pd.read_pickle('/home/claude/N022/hazkapcsolas_N022.pkl')
def h1(s):
    m = re.match(r'\s*(\d+)', str(s or '')); return int(m.group(1)) if m else None
st, out = [], []
for ev in (1926, 1931, 1942):
    X = pd.read_pickle(f'X_{ev}.pkl'); d = D[ev].set_index('haz_id')
    X['heq'] = [isinstance(b, str) and h1(d.at[a, 'hazszam']) is not None and h1(d.at[a, 'hazszam']) == h1(t.at[b, 'hazszam']) for a, b in zip(X.haz_id, X.hrsz_link)]
    k = K[K.ev == ev].set_index('haz_id').haz1933_N022.fillna('')
    X['regi'] = X.haz_id.map(k).fillna('')
    uj = (X.regi == '') & X.heq
    X['haz1933_N024'] = X.regi.where(~uj, X.hrsz_link)
    X['modszer_N024'] = ['hrsz+hazszam' if u else ('korabbi' if r else '') for u, r in zip(uj, X.regi)]
    hv = d.loc[X.haz_id].helyrajzi_szam.notna().values
    st.append(dict(ev=ev, haz=len(X), hrsz_van=int(hv.sum()), kapcsolt_elotte=int((X.regi != '').sum()), uj_hrsz_hazszam=int(uj.sum()),
                   kapcsolt_utana=int((X.haz1933_N024 != '').sum()),
                   arany_elotte=round((X.regi != '').mean(), 3), arany_utana=round((X.haz1933_N024 != '').mean(), 3),
                   hrsz_es_kapcsolt=round(((X.haz1933_N024 != '') & hv).sum() / max(1, hv.sum()), 3)))
    out.append(X[['haz_id', 'haz1933_N024', 'modszer_N024']].assign(ev=ev))
S = pd.DataFrame(st); print(S.to_string(index=False)); S.to_csv('N024_kapcsolas_stat.csv', index=False)
pd.concat(out).to_csv('N024_hazkapcsolas.csv', index=False, encoding='utf-8-sig')
