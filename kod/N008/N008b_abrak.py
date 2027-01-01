# N008b – ábra: (bal) ágazatok önvonzása (azonos ágazat a szomszédságban) öt évben; (jobb) tartós vonzások és taszítások ágazatpáronként
import json, collections
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = '/home/claude/N008/out/'; S = json.load(open(OUT + 'N008_stat.json'))
E = [1917, 1929, 1936, 1947, 1949]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8.5})
O = pd.DataFrame({y: S[f'teljes_{y}']['onvonzas'] for y in E}).dropna()
O = O.loc[O.mean(axis=1).sort_values().index]
yrs_att = collections.defaultdict(set); yrs_rep = collections.defaultdict(set)
for y in E:
    for a, b, _ in S[f'teljes_{y}']['vonzas']: yrs_att[tuple(sorted((a, b)))].add(y)
    for a, b, _ in S[f'teljes_{y}']['taszitas']: yrs_rep[tuple(sorted((a, b)))].add(y)
cats = list(O.index)[::-1]; n = len(cats)
RV = {'Gép-, vas- és fémipar': 'Gép- és fémipar', 'Mérnöki, műszaki és üzleti szolgáltatás': 'Mérnöki, üzleti szolg.', 'Élelmiszeripar és -kereskedelem': 'Élelmiszer', 'Elektromos ipar, rádió, telefon': 'Elektromos ipar', 'Bőr- és cipőipar': 'Bőr, cipő', 'Kereskedelem (vegyes, nagy-, bizományi)': 'Kereskedelem', 'Mezőgazdaság, bánya, energia, nyersanyag': 'Bánya, energia', 'Oktatás, kultúra, egyház, egyesület': 'Oktatás, kultúra', 'Vendéglátás, szálloda, szórakozás': 'Vendéglátás', 'Papír, nyomda, sajtó, könyv': 'Nyomda, sajtó', 'Jog, közigazgatás, hatóság': 'Jog, közigazgatás', 'Építőipar, építőanyag': 'Építőipar'}
sh = lambda c: RV.get(c, c.split(',')[0]); M = np.zeros((n, n))
for (a, b), s in yrs_att.items():
    if a in cats and b in cats: M[cats.index(a), cats.index(b)] = M[cats.index(b), cats.index(a)] = len(s)
for (a, b), s in yrs_rep.items():
    if a in cats and b in cats: M[cats.index(a), cats.index(b)] = M[cats.index(b), cats.index(a)] = -len(s)
fig = plt.figure(figsize=(14, 6.6)); g = fig.add_gridspec(1, 2, width_ratios=[1, 1.25])
ax = fig.add_subplot(g[0]); y = np.arange(len(O))
cols = ['#bbbbbb', '#8d99ae', '#33415c', '#d1495b', '#edae49']
for i, (yr, c) in enumerate(zip(E, cols)): ax.scatter(np.log2(O[yr].clip(lower=0.5)), y + (i - 2) * 0.12, s=18, color=c, label=str(yr), zorder=3)
ax.axvline(0, color='#666', lw=0.8); ax.set_yticks(y); ax.set_yticklabels(O.index, fontsize=7.6)
ax.set_xticks([0, 1, 2, 3]); ax.set_xticklabels(['1×', '2×', '4×', '8×'])
ax.set_xlabel('azonos ágazat a 10 legközelebbi szomszéd között, a véletlenhez képest'); ax.legend(fontsize=7, frameon=False, loc='lower right')
ax.set_title('Mennyire tömörül egy ágazat önmagában?', loc='left', fontsize=9.5)
ax2 = fig.add_subplot(g[1])
im = ax2.imshow(M, cmap='RdBu', vmin=-5, vmax=5)
ax2.set_xticks(range(n)); ax2.set_xticklabels([sh(c) for c in cats], rotation=60, ha='right', fontsize=7)
ax2.set_yticks(range(n)); ax2.set_yticklabels([sh(c) for c in cats], fontsize=7)
for i in range(n):
    for j in range(n):
        if M[i, j] and i != j: ax2.text(j, i, f'{int(abs(M[i, j]))}', ha='center', va='center', fontsize=6, color='white' if abs(M[i, j]) >= 3 else '#222')
cb = fig.colorbar(im, ax=ax2, fraction=0.035, pad=0.02); cb.set_label('hány évben (öt közül): kék = vonzás, piros = taszítás', fontsize=7.5)
ax2.set_title('Mely ágazatok települnek egymás mellé, és melyek kerülik egymást?', loc='left', fontsize=9.5)
fig.suptitle('Ágazati együtt-telepedés Budapesten, 1917–1949 (telefonkönyvek, szaknévsorok)', x=0.01, ha='left', fontsize=11)
fig.text(0.01, 0.005, 'Együtt-telepedési hányados (CLQ), 10 legközelebbi szomszéd; szignifikancia: 199 véletlen címkecsere, p ≤ 0,01; vonzás: CLQ ≥ 1,25, taszítás: CLQ ≤ 0,8. Csak házszámpontos tételek. © 2026 Ferenczi László, CC BY 4.0', fontsize=6.5, color='#666')
fig.tight_layout(rect=(0, 0.03, 1, 0.94)); fig.savefig(OUT + 'N008_abra1_egyutt_telepedes.png', dpi=200); plt.close(fig)
# évszám-alapú összesítés a jelentéshez
S['par_evek'] = dict(vonzas={f'{a} – {b}': sorted(s) for (a, b), s in sorted(yrs_att.items(), key=lambda x: -len(x[1])) if len(s) >= 2},
                     taszitas={f'{a} – {b}': sorted(s) for (a, b), s in sorted(yrs_rep.items(), key=lambda x: -len(x[1])) if len(s) >= 3})
json.dump(S, open(OUT + 'N008_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(S['par_evek'], ensure_ascii=False, indent=0))
