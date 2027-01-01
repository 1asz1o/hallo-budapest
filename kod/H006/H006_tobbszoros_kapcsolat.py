# H006 – az 1931→1933-as házkapcsolás többszörös céljainak szűrése. Ha egy 1933-as házra több „biztos” 1931-es tétel mutat
# (cím szerinti kapcsolás azonos házszámmal, pl. 88 telek a „Bécsi út 267”-re), a pár csak akkor marad biztos, ha
#  (a) az 1931-es helyrajzi szám egyezik az 1933-as ház helyrajzi számával – ebből egy; vagy
#  (b) a csoport minden tétele ugyanazt (vagy semmilyen) helyrajzi számot hordoz (kettős közlés) – ebből egy.
# Különben a csoport minden párja „bizonytalan” lesz (a kapcsolat megmarad, a biztos jelölés nem).
import csv, re, collections, json, sys
I = sys.argv[1]   # bemeneti mappa: 174_hazjegyzek_1931.csv, 174c_palya_1931_1942.csv (H004-es állapot), 048_haztulajdonosok_1933.csv
nh = lambda s: re.sub(r'[^0-9/]', '', s or '')
h31 = list(csv.DictReader(open(I + '174_hazjegyzek_1931.csv', encoding='utf-8'), delimiter=';')); c31 = list(h31[0].keys())
pal = list(csv.DictReader(open(I + '174c_palya_1931_1942.csv', encoding='utf-8'), delimiter=';')); cp = list(pal[0].keys())
h33 = {r['haz_id']: r for r in csv.DictReader(open(I + '048_haztulajdonosok_1933.csv', encoding='utf-8-sig'), delimiter=';')}
H31 = {r['haz_id']: r for r in h31}
g = collections.defaultdict(list)
for r in h31:
    if r['kapcs_biztos'] == 'True' and r['haz1933']: g[r['haz1933']].append(r)
lefok = set(); st = collections.Counter(); minta = []
for h, L in g.items():
    if len(L) == 1: continue
    st['csoport'] += 1; st['tetel'] += len(L)
    hz = nh(h33[h]['helyrajzi_szam'])
    m = [r for r in L if hz and nh(r['helyrajzi_szam']) == hz]
    if m: keep = m[0]; st['a_hrsz_egyezik'] += 1
    elif len({nh(r['helyrajzi_szam']) for r in L}) == 1: keep = L[0]; st['b_kettos_kozles'] += 1
    else: keep = None; st['c_ketes'] += 1
    for r in L:
        if r is not keep: lefok.add(r['haz_id'])
    if len(L) >= 10: minta.append((h33[h]['utca'], h33[h]['hazszam'], len(L), 'megtartva' if keep else 'mind bizonytalan'))
for r in h31:
    if r['haz_id'] in lefok: r['kapcs_biztos'] = 'False'
n = 0
for p in pal:
    if p['haz1931'] in lefok and p['biztos'] == 'True': p['biztos'] = 'False'; n += 1
with open('174_hazjegyzek_1931.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, c31, delimiter=';'); w.writeheader(); w.writerows(h31)
with open('174c_palya_1931_1942.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cp, delimiter=';'); w.writeheader(); w.writerows(pal)
S = dict(st, leminositett_1931=len(lefok), leminositett_palya=n, legnagyobb_csoportok=sorted(minta, key=lambda z: -z[2])[:15])
json.dump(S, open('H006_stat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(S, ensure_ascii=False))
