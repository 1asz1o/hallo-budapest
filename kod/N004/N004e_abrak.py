# N004e – ábrák: (1) a bérötöd-lejtő ágazatonként három kötetpárban; (2) kerületi tőkeáramlás 1933 / 1938 / 1942
import json
import pandas as pd, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = '/home/claude/N004/'; CRED = '© 2026 Ferenczi László, CC BY 4.0'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
S = json.load(open(OUT + 'N004b2_stat.json'))
D = pd.DataFrame(S['lejto']['szemelyes']['lejto']).T.sort_values('1929x1933')
fig, ax = plt.subplots(figsize=(7.4, 6.2))
y = np.arange(len(D)); col = {'1929x1933': '#33415c', '1936x1933': '#d1495b', '1936x1942': '#edae49'}
lab = {'1929x1933': 'telefonkönyv 1929 × házak 1933', '1936x1933': 'telefonkönyv 1936 × házak 1933', '1936x1942': 'telefonkönyv 1936 × házak 1942 (I–X. ker.)'}
for i, (c, off) in enumerate(zip(D.columns, (-0.22, 0, 0.22))):
    ax.scatter(D[c], y + off, s=30, color=col[c], label=lab[c], zorder=3)
for i in y: ax.plot(D.iloc[i].values, [i - 0.22, i, i + 0.22], color='#bbb', lw=0.8, zorder=2)
ax.axvline(0, color='#666', lw=0.8)
ax.set_yticks(y); ax.set_yticklabels(D.index)
ax.set_xlabel('ln(lift a legfelső bérötödben ÷ lift a legalsóban)\n← olcsó házakban gyakoribb   |   drága házakban gyakoribb →')
r = S['lejto']['szemelyes']
fig.suptitle('Ki lakott drága és olcsó házakban? A házszintű rétegződés tartóssága\nSzemélyes előfizetők, kerületen belüli összevetés', x=0.01, ha='left', fontsize=10)
ax.legend(loc='lower right', fontsize=7.5, frameon=False)
fig.text(0.01, 0.005, f"Spearman-ρ az ágazati lejtők között: 1929↔1936 (azonos házak) {r['rho_1929_1936']}; 1929↔1936/1942 {r['rho_1929_1936_42']}. {CRED}", fontsize=6.5, color='#666')
fig.tight_layout(rect=(0, 0.02, 1, 0.94)); fig.savefig(OUT + 'abrak/N004_abra1_berotod_lejto.png', dpi=200); plt.close(fig)

C = json.load(open(OUT + 'N004c_stat.json'))
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV']
fig, axs = plt.subplots(1, 3, figsize=(10.5, 4.2), sharey=False)
for ax, (k, t, key) in zip(axs, [('1933', '1933 (régi kerületek)\nnettó bérjövedelem, millió pengő/év', 'netto_export_berjovedelem_pengo'),
                                 ('1938', '1938 (új kerületek)\nnettó házszám', 'netto_export_db'),
                                 ('1942', '1942 (új kerületek, I–X. ker. házai)\nnettó bérjövedelem, millió pengő/év', 'netto_export_berjovedelem_pengo')]):
    v = pd.Series(C[k][key]).reindex(ROM).dropna()
    if 'ber' in key: v = v / 1e6
    ax.barh(range(len(v)), v.values, color=['#33415c' if x > 0 else '#d1495b' for x in v.values])
    ax.set_yticks(range(len(v))); ax.set_yticklabels(v.index); ax.invert_yaxis(); ax.axvline(0, color='#666', lw=0.8)
    ax.set_title(t, fontsize=8.5, loc='left')
fig.suptitle('Tőkeáramlás: a máshol lakó magántulajdonosok kerületei (+ „exportőr”, – „importőr”)', x=0.01, ha='left', fontsize=10)
fig.text(0.01, 0.005, 'Pozitív: a kerület lakói más kerületekben birtokolnak többet, mint fordítva. Egyszerűsített lakcím-hozzárendelés (N004c); a kötetek kerületi kerete eltér. ' + CRED, fontsize=6.3, color='#666')
fig.tight_layout(rect=(0, 0.03, 1, 0.93)); fig.savefig(OUT + 'abrak/N004_abra2_tokearamlas_idoben.png', dpi=200); plt.close(fig)
print('ok')
