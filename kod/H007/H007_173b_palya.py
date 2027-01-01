# H007 – a 173b időzítési tábla szűrése a javított 1942↔1933 kapcsolatokra, és a 174c-s pálya 1933→1942-es szakaszának frissítése.
# A 173b páronként (1942-es tétel – 1933-as ház) számolt; csak a biztos (1:1) párok maradnak. Az újrakapcsolt (H007) párokhoz nincs időzítés.
# A 174c az 1933-as házhoz a 173b utolsó sorát vette (többszörös kapcsolatnál véletlenszerű); most az egyetlen biztos pár adja.
import csv, sys, json, collections
C42, C38, PAL, OUT = sys.argv[1:5]
R = list(csv.DictReader(open(C42, encoding='utf-8-sig')))
OK = {(r['haz_id'], r['haz1933']) for r in R if r.get('kapcs_biztos', 'True') == 'True' and r['haz1933']} if 'kapcs_biztos' in R[0] else None
O = list(csv.DictReader(open(C38, encoding='utf-8-sig'), delimiter=';')); cols = list(O[0].keys())
O2 = [o for o in O if OK is None or (o['haz1942'], o['haz1933']) in OK]
with open(OUT + '173b_idozites.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols, delimiter=';'); w.writeheader(); w.writerows(O2)
I38 = {}
for o in O2: I38[o['haz1933']] = o
P = list(csv.DictReader(open(PAL, encoding='utf-8-sig'), delimiter=';')); pc = list(P[0].keys())
ch = 0
for p in P:
    o = I38.get(p['haz1933']); v, i = (o['valt'], o['idozites']) if o else ('', '')
    if (p['valt_33_42'], p['idozites_38']) != (v, i): ch += 1
    p['valt_33_42'], p['idozites_38'] = v, i
with open(OUT + '174c_palya_1931_1942.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, pc, delimiter=';'); w.writeheader(); w.writerows(P)
uj = sum(1 for r in R if r.get('kapcs_biztos') == 'True' and r['kapcs_modszer'].endswith('_H007'))
S = dict(idozites_sorok_elotte=len(O), idozites_sorok_utana=len(O2), uj_par_idozites_nelkul=uj, palya_sor_valtozott=ch)
print(S); json.dump(S, open(OUT + 'H007_173b_stat.json', 'w'), indent=1)
