# N010b – ábra: mi történt azokkal a telefonvonalakkal, amelyek a következő kötetben ugyanazon a címen, ugyanazon a számon szerepelnek
import json
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S = json.load(open('/home/claude/N010/out/N010_stat.json'))['B']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
K = [('vonalatvetel_szemely', 'másik személy vette át', '#d1495b'), ('ozvegyi', 'a feleség / özvegy nevére került', '#edae49'),
     ('cegesites', 'magánszemélyről cégre', '#33415c'), ('cegbol_maganszemely', 'cégről magánszemélyre', '#8d99ae'),
     ('cegnev_valtozas', 'másik cég vagy intézmény', '#00798c'), ('allamositas', 'állami / nemzeti vállalat', '#66a182'),
     ('vezeteknev_valtozas', 'vezetéknév-változás (azonos utónév)', '#a05195')]
P = [p for p in S if p != '1945→1946']
fig, ax = plt.subplots(figsize=(10, 5.2))
y = np.arange(len(P))[::-1]; left = np.zeros(len(P))
tot = np.array([sum(v for k, v in S[p].items() if k in [x[0] for x in K] + ['folytonos', 'egyeb', 'bizonytalan_ocr']) for p in P])
for k, lab, c in K:
    v = np.array([S[p].get(k, 0) for p in P]) / tot * 100
    ax.barh(y, v, left=left, color=c, label=lab, height=0.62); left += v
for yi, l, n in zip(y, left, tot): ax.text(l + 0.4, yi, f'{l:.0f}%  (n = {n:,})'.replace(',', ' '), va='center', fontsize=8)
ax.set_yticks(y); ax.set_yticklabels(P); ax.set_xlim(0, 34); ax.set_xlabel('a következő kötetben azonos címen és számon szereplő vonalak %-a')
ax.spines[['top', 'right']].set_visible(False); ax.legend(fontsize=7.5, frameon=False, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=4)
fig.suptitle('Ki vette át a telefonvonalat? Névváltás azonos címen és hívószámon, 1906–1950', x=0.01, ha='left', fontsize=10.5)
import textwrap
fig.text(0.01, 0.005, '\n'.join(textwrap.wrap('A vonalak 65–77%-a ugyanazon a néven folytatódik, 4–10%-uk nem sorolható be (nem ábrázolva). A számozás 1936 és 1945 között megváltozott, ezért ott nincs pár; az 1946-os kötet az 1945-ös tételeket is tartalmazza, ezért az 1945→1946-os pár kimarad. © 2026 Ferenczi László, CC BY 4.0', 190)), fontsize=6.3, color='#666')
fig.tight_layout(rect=(0, 0.05, 1, 0.9)); fig.savefig('/home/claude/N010/out/N010_abra1_vonalatvetel.png', dpi=200)
