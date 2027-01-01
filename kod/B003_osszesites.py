"""B003 – összesítések: kerületi megoszlás, idősor, névkapcsolás az 1917-es és 1929-es telefonkönyvhöz."""
import csv, json, re, sys, collections, unicodedata
sys.path.insert(0, '.')
from B003_geokod import nkey, hnum, deacc
OUT = 'out'; G = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas'
S = [r for r in csv.DictReader(open(f'{OUT}/B003_ugy_szemely_geo.csv', encoding='utf-8-sig'))]
for r in S:
    r['e'] = int(r['ev']) if r['ev'].isdigit() else 0
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV']
res = {}
# 1) idősor kategóriánként 1915–1949
ts = collections.defaultdict(collections.Counter)
for r in S:
    if 1915 <= r['e'] <= 1949: ts[r['e']][r['kategoria']] += 1
res['idosor_szemely'] = {y: dict(ts[y]) for y in sorted(ts)}
# 2) kerületi megoszlás (geokódolt, 1945 előtt) kategóriánként
pre = [r for r in S if 1890 <= r['e'] < 1945 and r['lat']]
kc = collections.defaultdict(collections.Counter)
for r in pre: kc[r['kategoria']][r['kerulet_geo']] += 1
tot = collections.Counter(r['kerulet_geo'] for r in pre)
res['kerulet_1945_elott_osszes'] = {k: tot[k] for k in ROM if tot[k]}
res['kerulet_1945_elott_kategoria'] = {c: {k: v[k] for k in ROM if v[k]} for c, v in kc.items()}
p45 = [r for r in S if 1945 <= r['e'] < 1950 and r['lat']]
res['kerulet_1945_49'] = dict(collections.Counter(r['kerulet_geo'] for r in p45))
# 3) foglalkozás a politikai_1919 vádlottaknál (top 30)
res['foglalkozas_politikai_1919'] = collections.Counter(r['foglalkozas'].lower() for r in S if r['kategoria'] == 'politikai_1919' and r['foglalkozas']).most_common(30)
res['vallas_politikai_1919'] = collections.Counter(r['vallas'].lower() for r in S if r['kategoria'] == 'politikai_1919' and r['vallas']).most_common(8)
res['vallas_1945_elott_osszes'] = collections.Counter(r['vallas'].lower() for r in S if 1890 <= r['e'] < 1945 and r['vallas']).most_common(8)
# 4) névkapcsolás: vezetéknév + első keresztnév + utca + házszám
def nk(nev):
    n = deacc(re.sub(r'\(.*?\)|dr\.?|ifj\.?|id\.?|özv\.?', ' ', nev.lower()))
    t = re.findall(r'[a-z]+', n)
    return ' '.join(t[:2]) if len(t) >= 2 else ''
def phone(f, namec, utcac, hszc, ev):
    D = collections.defaultdict(list)
    for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';'):
        k = nk(r.get(namec, '')); u = nkey(r.get(utcac, '')); h = hnum(r.get(hszc, ''))
        if k and u and h is not None: D[(k, u, h)].append(r.get(namec, '')[:60])
    return D
P17 = phone(f'{G}/1917/075_BPTEL_1917_geokodolt.csv', 'teljes_nev', 'utca', 'hsz', 1917)
P29 = phone(f'{G}/035_BPTEL_1929-05_geokodolt.csv', 'nev', 'utca', 'hazszam', 1929)
link = collections.Counter(); ex = []
for r in S:
    if not (1915 <= r['e'] < 1945) or r['cim_szint'] != 'hazszam': continue
    k = (nk(r['nev']), nkey(r['utca']), hnum(r['hazszam']))
    if not k[0]: continue
    P = P17 if r['e'] <= 1923 else P29
    link[(r['kategoria'], 'ossz')] += 1
    if k in P:
        link[(r['kategoria'], 'talalat')] += 1
        if len(ex) < 25: ex.append([r['e'], r['kategoria'], r['nev'], r['foglalkozas'], r['lakcim_nyers'], P[k][0]])
res['nevkapcsolas'] = {f'{a}|{b}': v for (a, b), v in sorted(link.items())}
res['nevkapcsolas_peldak'] = ex
json.dump(res, open(f'{OUT}/B003_osszesites.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: res[k] for k in ['kerulet_1945_elott_osszes','kerulet_1945_49','nevkapcsolas','vallas_politikai_1919','vallas_1945_elott_osszes']}, ensure_ascii=False))
print(res['kerulet_1945_elott_kategoria'])
print(res['foglalkozas_politikai_1919'][:20])
for e in ex[:15]: print(e)
