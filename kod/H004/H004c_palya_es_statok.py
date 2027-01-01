# H004c – a 174c pálya-tábla tip31 oszlopa a javított 1931-es típusból; a 174c/174d összesítők újraszámolása
import csv, json, collections, re, sys
h31 = {r['haz_id']: r for r in csv.DictReader(open('174_hazjegyzek_1931.csv', encoding='utf-8-sig'), delimiter=';')}
rows = list(csv.DictReader(open('174c_palya_1931_1942_eredeti.csv', encoding='utf-8-sig'), delimiter=';')); cols = list(rows[0].keys())
ch = 0
for r in rows:
    t = h31[r['haz1931']]['tulajdonos_tipus'] or r['tip31']
    if t != r['tip31']: ch += 1; r['tip31'] = t
with open('174c_palya_1931_1942.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols, delimiter=';'); w.writeheader(); w.writerows(rows)
B = [r for r in rows if r['biztos'] == 'True']
tv = collections.Counter(f"{r['tip31']}→{r['tip33']}" for r in B if r['tip31'] != r['tip33'])
# 174d összesítők (térképezett, nem gyanús, névvel)
T = [r for r in h31.values() if r['tetel_tipus'] == 'ingatlan' and r['lat'] and r['nev_gyanus'] != 'True' and r['tulajdonos_nev']]
S = dict(palya_tip31_valtozott=ch, tipusvaltas_31_33=dict(tv), terkepezett=len(T),
         ceg_pct=round(100 * sum(r['tulajdonos_tipus'] == 'ceg' for r in T) / len(T), 1), kozt_pct=round(100 * sum(r['tulajdonos_tipus'] == 'kozt' for r in T) / len(T), 1))
json.dump(S, open('H004c_stat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(S)
