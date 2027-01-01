import sys, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
K = pd.read_csv(sys.argv[1]); out = sys.argv[2]
fig, ax = plt.subplots(1, 3, figsize=(13, 5.2), sharey=True)
y = range(len(K))[::-1]
def bar(a, cols, labs, colors, title, xl):
    w = 0.38
    for i, (c, l, co) in enumerate(zip(cols, labs, colors)):
        a.barh([v + (w/2 if i == 0 else -w/2) for v in y], K[c], height=w, color=co, label=l)
    a.set_title(title, loc='left', fontsize=10.5); a.set_xlabel(xl, fontsize=9); a.grid(axis='x', alpha=.3)
    if len(cols) > 1: a.legend(fontsize=8, frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2)
bar(ax[0], ['tel_evi_lemorz_1917_29', 'tel_evi_lemorz_1929_36'], ['1917→1929', '1929→1936'], ['#9fc5e8', '#1b6ca8'],
    'A) Telefon: éves lemorzsolódás', '% / év (felismerésre korrigálva)')
bar(ax[1], ['tul_evi_valt_1926_31', 'tul_evi_valt_1931_33'], ['1926→1931', '1931→1933'], ['#f6c08f', '#c26a1b'],
    'B) Háztulajdonos-váltás (azonos házak)', '% / év')
ax[2].barh(list(y), K.ures_uzlet_szorzo_29_33.clip(upper=10), color='#7a7a7a', height=.6)
for v, s in zip(y, K.ures_uzlet_szorzo_29_33):
    ax[2].text(min(s, 10) + .15, v, f'{s:.1f}×' + (' (kis alap)' if s > 10 else ''), va='center', fontsize=8)
ax[2].set_title('C) Üres üzlethelyiségek 1929→1933', loc='left', fontsize=10.5); ax[2].set_xlabel('szorzó (Szigeti, 31. tábla)', fontsize=9); ax[2].set_xlim(0, 14)
ax[0].set_yticks(list(y)); ax[0].set_yticklabels([k + '.' for k in K.kerulet])
fig.text(.01, .01, 'Kerületek 1930 előtti határokkal. A: V001-párosítás; B: 1926–1931–1933-ban egyaránt kapcsolt házak (n = 5 867). CC BY 4.0, Ferenczi László', fontsize=8)
plt.tight_layout(rect=[0, .05, 1, 1]); plt.savefig(out, dpi=150)
