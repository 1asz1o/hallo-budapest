import json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
R = json.load(open(sys.argv[1])); out = sys.argv[2]
K = ['1919–1920', '1921–1944', '1945–1949', '1950–1957']
fig, ax = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={'width_ratios': [1, 1.6]})
t = [R['korszak'][k]['telefon']['arany'] for k in K]; h = [R['korszak'][k]['haztartas_telefon']['arany'] for k in K]
o = [R['korszak'][k]['haztulajdonos']['arany'] or 0 for k in K]; rv = [R['korszak'][k]['telefon']['veletlen'] for k in K]
x = np.arange(len(K))
ax[0].bar(x - .27, t, .27, color='#1f5f8b', label='saját nevén telefon a lakcímén')
ax[0].bar(x, h, .27, color='#7fb3d5', label='családtag nevén telefon a lakcímén')
ax[0].bar(x + .27, o, .27, color='#b9770e', label='a lakóház / lakcím tulajdonosa')
ax[0].set_ylim(0, 7.5); ax[0].text(3.4, 7.2, f'véletlen névpárosításnál: ≤ {max(rv):.2f}%', ha='right', fontsize=8, color='#555')
ax[0].set_xticks(x); ax[0].set_xticklabels([k + ('\n(nincs tulajd.-\njegyzék)' if k == '1950–1957' else '') for k in K], fontsize=8)
ax[0].set_ylabel('a címmel ismert vádlottak %-a'); ax[0].legend(fontsize=8, loc='upper left', bbox_to_anchor=(0, .94)); ax[0].set_title('Kinek volt telefonja, háza?', fontsize=11)
G = ['ipari munkás, segéd', 'hivatalnok, tisztviselő', 'kereskedő, önálló iparos', 'újságíró, író, művész', 'jogász, orvos, mérnök']
cols = ['#566573', '#45b39d', '#b9770e', '#8e44ad', '#c0392b']
w = .16
for j, g in enumerate(G):
    vals = [(R['foglalkozas'][k].get(g) or {}).get('arany') for k in K]
    ax[1].bar(x + (j - 2) * w, [v or 0 for v in vals], w, color=cols[j], label=g)
    for i, v in enumerate(vals):
        if v is None: ax[1].text(i + (j - 2) * w, .3, '–', ha='center', fontsize=7)
ax[1].set_xticks(x); ax[1].set_xticklabels(K); ax[1].set_ylabel('saját nevén telefon a lakcímén, %')
ax[1].legend(fontsize=8); ax[1].set_title('Telefon a vádlott foglalkozása szerint', fontsize=11)
fig.text(.01, .01, 'Forrás: BFL Büntetőügyek (Hungaricana); budapesti telefonkönyvek 1906–1950; háztulajdonosi jegyzékek 1926–1942. Párosítás: név + azonos cím + ±7 év.', fontsize=7, color='#555')
plt.tight_layout(rect=(0, .03, 1, 1)); plt.savefig(out, dpi=130)
