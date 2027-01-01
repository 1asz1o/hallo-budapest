import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = json.load(open('out/B008_eredmenyek.json'))
fig, ax = plt.subplots(1, 3, figsize=(17, 6.2), gridspec_kw={'width_ratios': [0.8, 1.3, 1.1]})
K = ['1919–1920', '1921–1944', '1945–1949']
c = [R['csalad_' + k]['azonos_haz_csalad_%'] for k in K]; n = [R['csalad_' + k]['azonos_haz_nem_csalad_%'] for k in K]
x = range(3)
ax[0].bar([i - .2 for i in x], c, .4, color='#7b3294', label='azonos vezetéknév (család)')
ax[0].bar([i + .2 for i in x], n, .4, color='#b2182b', label='eltérő vezetéknév')
for i in x: ax[0].text(i - .2, c[i] + 1, f'{c[i]:.0f}%', ha='center', fontsize=9); ax[0].text(i + .2, n[i] + 1, f'{n[i]:.0f}%', ha='center', fontsize=9)
ax[0].set_xticks(list(x)); ax[0].set_xticklabels(K); ax[0].set_ylim(0, 100); ax[0].legend(fontsize=8, frameon=False, loc='upper center', bbox_to_anchor=(.5, -.08), ncol=1)
ax[0].set_title('Közös perben állók, akik egy házban laktak', fontsize=11)
T = [t for t in R['szerepek_tabla'] if t['szerep'] != 'egyéb 1919-es' and t['vadlott'] >= 200]
for t in T:
    w = t['fogl_%'].get('ipari munkás, segéd', 0)
    ax[1].scatter(t['eletkor_median'], w, s=t['vadlott'] / 4, color='#b2182b', alpha=.55, lw=0)
    lab=t['szerep'].split(' (')[0]; off={'házbizalmi':(-10,10),'munkástanácstag':(-40,12),'forradalmi törvényszék':(-20,-12),'politikai megbízott, nyomozó':(6,-10),'szakszervezeti bizalmi':(6,-8),'üzemi vezető':(6,4)}.get(lab,(5,3))
    ax[1].annotate(lab, (t['eletkor_median'], w), fontsize=8, xytext=off, textcoords='offset points')
ax[1].set_xlabel('a vádlottak életkorának mediánja (év)'); ax[1].set_ylabel('ipari munkás, segéd a megadott foglalkozásúak között (%)')
ax[1].set_title('1919-es szerepek: kor és társadalmi összetétel\n(körméret: vádlottak száma; az ügyleírásból)', fontsize=10)
M = [m for m in R['munkahelyek'] if m['geokodolt'] >= 25 and m['munkahely'] != 'Egyéb gyár, üzem']
M.sort(key=lambda m: m['tav_kozeptol_median_km'])
ax[2].barh([m['munkahely'] for m in M], [m['tav_kozeptol_median_km'] for m in M],
           color=['#e66101' if 'Népbiztos' not in m['munkahely'] and 'Lakás' not in m['munkahely'] else '#2166ac' for m in M])
for i, m in enumerate(M): ax[2].text(m['tav_kozeptol_median_km'] + .03, i, f"{m['geokodolt']} fő", va='center', fontsize=7)
ax[2].invert_yaxis(); ax[2].tick_params(axis='y', labelsize=8)
ax[2].set_xlabel('lakóhelyek mediántávolsága a csoport közepétől (km)')
ax[2].set_title('Munkahelyi csoportok: mennyire laktak együtt?\n(narancs: üzem; kék: 1919-es hivatal)', fontsize=10)
fig.suptitle('Család, szerep, munkahely a büntetőperekben (BFL Büntetőügyek)', fontsize=13)
fig.text(.5, .01, 'Forrás: BFL Büntetőügyek (Hungaricana). A szerep és a munkahely az ügyleírás kulcsszavaiból; csak ahol legalább 25 geokódolt lakóhely van.', ha='center', fontsize=8)
plt.tight_layout(rect=[0, .04, 1, .94]); plt.savefig('out/B008_abra1_csalad_szerep_munkahely.png', dpi=130)
