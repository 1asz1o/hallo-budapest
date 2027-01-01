# N017c – független ellenőrzés: a változat-csoport tételeinek N016 szerinti mai utcája egyezik-e a hozzárendelt törzsnév tételeinek mai utcájával
import pandas as pd, numpy as np, json
L = pd.read_pickle('leltar.pkl'); G = pd.read_pickle('valtozatok.pkl'); O = pd.read_pickle('/home/claude/N016/out_a.pkl')
tk = L[L.forras == 'telefonkonyv'].copy()          # a leltár első blokkja a telefonkönyv, indexe = N016 sorindex
assert (tk.ev.astype(str).values == O.ev.iloc[tk.index].astype(str).values).all()
mai = O['mai_utca'].where(O['mai_utca'].notna() & (O['mai_utca'].astype(str).str.strip() != ''), None)
tk['mai'] = mai.iloc[tk.index].values
mod = tk.dropna(subset=['mai']).groupby(['ker', 'kor', 'kt']).mai.agg(lambda s: s.value_counts().index[0])
def modus(ker, kor, kt): return mod.get((ker, kor, kt))
rows = []
for r in G[G.torzs_kulcs.notna()].itertuples():
    a = modus(r.ker, r.kor, r.kt)
    b = modus(r.ker, r.kor, r.torzs_kulcs)
    if a is None or b is None: continue
    rows.append((r.osztaly, r.tetel, a == b))
V = pd.DataFrame(rows, columns=['osztaly', 'tetel', 'egyezik'])
S = V.groupby('osztaly').apply(lambda g: pd.Series({'csoport': len(g), 'egyezik_csoport_%': round(100 * g.egyezik.mean(), 1),
                                                     'tetel': g.tetel.sum(), 'egyezik_tetel_%': round(100 * (g.tetel * g.egyezik).sum() / g.tetel.sum(), 1)}))
print(S); S.to_csv('N017_fuggetlen_ellenorzes.csv'); json.dump(S.reset_index().to_dict('records'), open('ellenorzes.json', 'w'), ensure_ascii=False)
