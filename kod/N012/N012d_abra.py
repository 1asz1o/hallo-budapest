import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
S = json.load(open('out/N012_stat.json')); W = S['em']['sulyok']
fig, ax = plt.subplots(2, 2, figsize=(13, 9))
lab = {'nm': {'3': 'név azonos', '2': 'név ≥90%', '1': 'név 80–89%'}, 'ad': {'4': 'utca+hsz azonos', '3': 'utca azonos', '2': 'csak kerület', '1': 'más cím', '9': 'cím hiányzik'},
       'oc': {'2': 'foglalkozás egyezik', '0': 'foglalkozás eltér', '9': 'foglalk. hiányzik'}, 'dr': {'1': 'mindkettő dr.', '0': 'dr. csak egyiknél', '2': 'egyik sem dr.'},
       'gp': {'0': '≤3 év különbség', '1': '4–10 év', '2': '>10 év'}, 'fr': {'1': 'ritka név (≤3)', '2': 'közepes (4–15)', '3': 'gyakori név (>15)'}}
L, V, Cc = [], [], []
cols = dict(nm='#4C78A8', ad='#F58518', oc='#54A24B', dr='#B279A2', gp='#9D755D', fr='#79706E')
for f in ['ad', 'oc', 'dr', 'gp', 'fr', 'nm']:
    for k, v in sorted(W[f].items(), key=lambda x: -x[1]): L.append(lab[f][k]); V.append(v); Cc.append(cols[f])
a = ax[0, 0]; y = np.arange(len(L))[::-1]; a.barh(y, V, color=Cc); a.set_yticks(y); a.set_yticklabels(L, fontsize=8); a.axvline(0, color='k', lw=.6)
a.set_xlabel('bizonyító erő (log₂ m/u)'); a.set_title('Mennyit nyom egy-egy egyezés a latban (EM-becslés)', fontsize=10)
a = ax[0, 1]; E = S['ellenorzes']
a.bar(['tel.-folytonos\npárok (összes)', '…ebből költözött'], [E['visszahivas'] * 100, E['visszahivas_koltozott'] * 100], color=['#4C78A8', '#F58518'])
for i, v in enumerate([E['visszahivas'], E['visszahivas_koltozott']]): a.text(i, v * 100 + 1, f'{v*100:.1f}%', ha='center')
a.set_ylim(0, 105); a.set_ylabel('ugyanabba az entitásba került (%)')
a.set_title(f"Visszahívás független próbán (n = {E['arany_parok']:,} / {E['arany_parok_koltozott']:,})".replace(',', ' '), fontsize=10)
a = ax[1, 0]; K = {k: v for k, v in S['forraskombinaciok'].items() if '+' in k}
nm = {'telefonkonyv': 'telefonkönyv', 'haztulajdon': 'háztulajdon', 'kozjegyzoi': 'közjegyzői'}
kl = [' + '.join(nm[x] for x in k.split('+')) for k in K]; a.barh(range(len(K))[::-1], list(K.values()), color='#54A24B')
a.set_yticks(range(len(K))[::-1]); a.set_yticklabels(kl, fontsize=8); a.set_xlabel('személy')
a.set_title('Több forrásban azonosított személyek', fontsize=10)
for i, v in enumerate(K.values()): a.text(v, len(K) - 1 - i, f' {v:,}'.replace(',', ' '), va='center', fontsize=8)
a = ax[1, 1]; Y = {int(k): v for k, v in S['evek_szama_eloszlas'].items()}
a.bar(list(Y), list(Y.values()), color='#4C78A8'); a.set_yscale('log'); a.set_xlabel('hány különböző kötetben/évben szerepel'); a.set_ylabel('személy (log)')
a.set_title('Személyek életútjának hossza a forrásokban', fontsize=10); a.set_xticks(list(Y))
fig.suptitle('Egységes entitásgráf: valószínűségi személyazonosítás telefonkönyv, háztulajdon és közjegyzői iratok között (1906–1950)', fontsize=12)
fig.text(.99, .005, '© Ferenczi László, CC BY 4.0 · PRIMUS/24/SSH/012', ha='right', fontsize=7, color='#666')
fig.tight_layout(rect=[0, .01, 1, .96]); fig.savefig('out/N012_abra1_kapcsolas.png', dpi=150)
