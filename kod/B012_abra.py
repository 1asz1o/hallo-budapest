import json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
R = json.load(open(sys.argv[1])); out = sys.argv[2]
fig, ax = plt.subplots(1, 3, figsize=(16, 6), gridspec_kw={'width_ratios': [1.3, 1.2, .9]}, layout='constrained')
L = ['rt. igazgatóság', 'rt./kft. cégjegyző', 'egyéb cég jegyzője (szövetkezet, kkt., egyéni cég)', 'egyéni cégtulajdonos (saját néven)']
lab = ['rt. igazgatósági\ntag, igazgató', 'rt./kft.\ncégjegyző', 'szövetkezet, kkt.,\negyéni cég jegyzője', 'egyéni cég\ntulajdonosa', 'KONTROLL:\n1936-os telefon-\nelőfizetők']
for i, (K, c) in enumerate([('1945–1949', '#8e1b1b'), ('1950–1956', '#d98880')]):
    d = R['korszak'][K]; vals = [d['reteg_perben'][l]['arany'] for l in L] + [d['kontroll_1936_telefon']['arany']]
    x = np.arange(len(vals)); ax[0].barh(x + (i - .5) * .38, vals, .38, color=c, label=K)
    for xx, v in zip(x, vals): ax[0].text(v + .2, xx + (i - .5) * .38, f'{v:.1f}', va='center', fontsize=7)
ax[0].set_yticks(np.arange(5)); ax[0].set_yticklabels(lab, fontsize=8); ax[0].invert_yaxis(); ax[0].set_xlabel('a csoport %-a, aki vádlott lett')
ax[0].axhspan(3.55, 4.45, color='#eee', zorder=0); ax[0].legend(fontsize=8, loc='lower right')
ax[0].set_title('A két háború közötti cégvezetők a bíróság előtt\n(ritka nevűek; azonos párosítási szabály)', fontsize=10)
d = R['korszak']['1945–1949']['vadtipus']
T = ['háborús és népellenes bűntett (népbíróság)', 'igazolási eljárás', 'a demokratikus államrend elleni (1946:VII.)', 'egyéb']
tl = ['háborús és népellenes\nbűntett (népbíróság)', 'igazolási\neljárás', 'demokratikus\nállamrend elleni', 'egyéb']
y = np.arange(len(T))
ax[1].barh(y - .2, [d[t]['mindenki'] for t in T], .4, color='#999', label='minden vádlott')
ax[1].barh(y + .2, [d[t]['elit'] for t in T], .4, color='#8e1b1b', label='a cégelit tagjai')
ax[1].set_yticks(y); ax[1].set_yticklabels(tl, fontsize=8); ax[1].invert_yaxis(); ax[1].set_xlabel('%'); ax[1].legend(fontsize=8)
ax[1].set_title('Milyen eljárásban? (1945–1949)', fontsize=10)
ev = R['korszak']['1945–1949']['evek']; Y = sorted(ev)
ax[2].bar(range(len(Y)), [100 * ev[y]['elit'] / ev[y]['mindenki'] for y in Y], color='#8e1b1b')
for y in Y: ax[2].text(Y.index(y), 100 * ev[y]['elit'] / ev[y]['mindenki'] + .08, f"{ev[y]['elit']}", ha='center', fontsize=8)
ax[2].set_xticks(range(len(Y))); ax[2].set_xticklabels(Y); ax[2].set_ylabel('a cégelit aránya a vádlottak között, %'); ax[2].set_title('Mikor? (az oszlopok felett: fő)', fontsize=10)
fig.supxlabel( 'Forrás: BFL Büntetőügyek; BFL közjegyzői cégjegyzési okiratok 1920–1944; budapesti telefonkönyvek. Névpárosítás ritka nevekre; becsült pontosság kb. 2/3, '
         'ezért az abszolút arányok felülbecsültek, a kontrollhoz mért különbség a lényeg.', fontsize=7.5, color='#555')
plt.savefig(out, dpi=130)
