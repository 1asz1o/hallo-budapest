import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
S = json.load(open('N014_stat.json')); R = S['kotetenkent']
y = [r['ev'] for r in R]; x = np.arange(len(y)); w = .27
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
a = ax[0]
for i, (k, l, c) in enumerate([('eredeti_%', 'első geokódolás', '#BBBBBB'), ('honlapi_allapot_%', 'a honlap mostani állapota', '#9ECAE1'), ('uj_%', 'az átnevezések felderítése után', '#3182BD')]):
    a.bar(x + (i - 1) * w, [r[k] for r in R], w, label=l, color=c)
a.set_xticks(x); a.set_xticklabels(y); a.set_ylim(80, 100); a.set_ylabel('térképre helyezett budapesti tétel (%)'); a.legend(fontsize=8, loc='lower left')
a.set_title('Lokalizált tételek aránya kötetenként', fontsize=10)
a = ax[1]
a.plot(y, [r['hazszam_eredeti_%'] for r in R], 'o-', color='#BBBBBB', label='első geokódolás')
a.plot(y, [r['hazszam_uj_%'] for r in R], 'o-', color='#3182BD', label='az átnevezések felderítése után')
a.set_ylabel('pontos házszámra helyezett tétel (%)'); a.legend(fontsize=8); a.set_title('Házszámpontos tételek aránya', fontsize=10); a.set_xticks(y); a.tick_params(axis='x', labelsize=8)
fig.suptitle('Utcaátnevezések felderítése: mennyivel több cím kerül a térképre?', fontsize=12)
fig.text(.99, .005, '© Ferenczi László, CC BY 4.0 · PRIMUS/24/SSH/012', ha='right', fontsize=7, color='#666')
fig.tight_layout(rect=[0, .02, 1, .94]); fig.savefig('N014_abra1_lokalizacio.png', dpi=150)
