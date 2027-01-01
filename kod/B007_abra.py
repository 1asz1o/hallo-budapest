import csv, json, collections, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = json.load(open('out/B007_eredmenyek.json'))
E = list(csv.DictReader(open('out/B007_el_vadlott_haz.csv', encoding='utf-8-sig')))
G = {r['szemely_id']: r for r in csv.DictReader(open('out/B007_el_vadlott_ugy.csv', encoding='utf-8-sig'))}
# házak 1919–20: vádlottszám és tulajdonostípus
H = collections.defaultdict(lambda: {'n': 0, 't': '', 'pts': []})
for e in E:
    if e['ev'] not in ('1919', '1920'): continue
    h = H[e['haz_id']]; h['n'] += 1; h['t'] = e['tulajdonos_tipus']
    g = G.get(e['szemely_id'])
    if g and g['lat']: h['pts'].append((float(g['lon']), float(g['lat'])))
stat = {}
for lo, hi, lab in ((1, 1, '1'), (2, 4, '2–4'), (5, 999, '5+')):
    c = collections.Counter(h['t'] for h in H.values() if lo <= h['n'] <= hi); n = sum(c.values())
    stat[lab] = {k: round(100 * v / n, 1) for k, v in c.items()} | {'haz': n}
R['haz_tipus_vadlottszam_szerint_1919_1920'] = stat
json.dump(R, open('out/B007_eredmenyek.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(stat)
fig, ax = plt.subplots(1, 3, figsize=(16, 5.6), gridspec_kw={'width_ratios': [1, 1, 1.25]})
# A: azonos ház a közös perekben
K = ['1919–1920', '1921–1944', '1945–1949']; C = R['kozos_perek_osszetartas']
x = range(3)
ax[0].bar([i - .2 for i in x], [100 * C[k]['azonos_haz_arany'] for k in K], .4, color='#b2182b', label='közös perben álló vádlottpárok')
ax[0].bar([i + .2 for i in x], [100 * C[k]['azonos_haz_veletlen'] for k in K], .4, color='#bbbbbb', label='véletlen párosítás (azonos év)')
ax[0].set_xticks(list(x)); ax[0].set_xticklabels(K); ax[0].set_ylabel('%'); ax[0].set_title('Ugyanabban a házban laktak', fontsize=11); ax[0].legend(fontsize=8, frameon=False)
for i, k in enumerate(K): ax[0].text(i - .2, 100 * C[k]['azonos_haz_arany'] + 1, f"{100*C[k]['azonos_haz_arany']:.0f}%", ha='center', fontsize=9)
# B: azonos foglalkozási csoport
ax[1].bar([i - .2 for i in x], [100 * C[k]['azonos_foglcsop_arany'] for k in K], .4, color='#2166ac', label='közös perben álló vádlottpárok')
ax[1].bar([i + .2 for i in x], [100 * C[k]['azonos_foglcsop_veletlen'] for k in K], .4, color='#bbbbbb', label='véletlen párosítás (azonos év)')
ax[1].set_xticks(list(x)); ax[1].set_xticklabels(K); ax[1].set_title('Azonos foglalkozási csoportba tartoztak', fontsize=11); ax[1].legend(fontsize=8, frameon=False)
for i, k in enumerate(K): ax[1].text(i - .2, 100 * C[k]['azonos_foglcsop_arany'] + 1, f"{100*C[k]['azonos_foglcsop_arany']:.0f}%", ha='center', fontsize=9)
# C: házak 5+ vádlottal, tulajdonostípus
col = {'magan': '#4d4d4d', 'ceg': '#e66101', 'kozt': '#1b9e77'}; nev = {'magan': 'magánszemély', 'ceg': 'cég (rt., bérházépítő, gyár)', 'kozt': 'főváros, állam, egyház, egyesület'}
for t in ('magan', 'kozt', 'ceg'):
    pts = [(sum(p[0] for p in h['pts']) / len(h['pts']), sum(p[1] for p in h['pts']) / len(h['pts']), h['n']) for h in H.values() if h['t'] == t and h['n'] >= 5 and h['pts']]
    ax[2].scatter([p[0] for p in pts], [p[1] for p in pts], s=[p[2] * 6 for p in pts], c=col[t], alpha=.7, lw=0, label=f"{nev[t]} ({len(pts)})")
ax[2].set_aspect(1 / 0.675); ax[2].set_xlim(18.98, 19.17); ax[2].set_ylim(47.44, 47.57); ax[2].set_xticks([]); ax[2].set_yticks([])
ax[2].set_title('Házak legalább 5 vádlottal, 1919–1920\n(körméret: vádlottak száma; szín: a ház tulajdonosa 1926/1931/1933)', fontsize=10)
ax[2].legend(fontsize=8, frameon=False, loc='lower left')
fig.suptitle('Kik álltak együtt bíróság elé, és hol laktak? (BFL Büntetőügyek)', fontsize=13)
fig.text(.5, .01, 'A 2–9 fős közös perek alapján; véletlen modell: azonos évi vádlottak 50-szeres keverése. Forrás: BFL Büntetőügyek (Hungaricana); háztulajdonos-jegyzékek 1926, 1931, 1933.', ha='center', fontsize=8)
plt.tight_layout(rect=[0, .04, 1, .95]); plt.savefig('out/B007_abra1_vadlotttarsak_hazak.png', dpi=130)
