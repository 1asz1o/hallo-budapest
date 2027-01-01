# H008 – a 173b időzítés pótlása a H007-ben újrakapcsolt 1942↔1933 párokra. A keresés a 173b_tulajdonosvaltas_idozites.py
# szó szerinti átvétele (torzs, utca, keres, tulajdonos_valt), az 1938-as kötet a 173-as CSV-ből.
# Ellenőrzés: a meglévő párok időzítését is újraszámolja, és összeveti a 173b_idozites.csv-vel.
import csv, sys, re, json, collections, unicodedata
from rapidfuzz import process, fuzz
C38, C33, C42, CID, OUT = sys.argv[1:6]
src = open('/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/173b_tulajdonosvaltas_idozites.py', encoding='utf-8').read()
g = {}
exec(src.split("T38 = json.load")[0], g)
T38 = [dict(r) for r in csv.DictReader(open(C38, encoding='utf-8-sig'), delimiter=';' if ';' in open(C38, encoding='utf-8-sig').readline() else ',')]
g['T38'] = T38
body = src.split("T38 = json.load(open('/home/claude/work/ing38/ing1938.json'))\n")[1].split("A = {r['haz_id']")[0]
exec(body, g)
keres, tulajdonos_valt, fold, TIP = g['keres'], g['tulajdonos_valt'], g['fold'], g['TIP']
A = {r['haz_id']: r for r in csv.DictReader(open(C33, encoding='utf-8-sig'), delimiter=';')}
B = [r for r in csv.DictReader(open(C42, encoding='utf-8-sig')) if r['tetel_tipus'] == 'ingatlan' and r['haz1933'] and r.get('kapcs_biztos') == 'True']
REGI = {(o['haz1942'], o['haz1933']): o for o in csv.DictReader(open(CID, encoding='utf-8-sig'), delimiter=';')}
cols = list(next(iter(REGI.values())).keys())
s = lambda v: '' if v is None else str(v)
ok = bad = 0; uj = []
for r in B:
    a = A.get(r['haz1933'])
    ker = r['kerulet']; hu = re.sub(r'[^a-z]', '', fold(re.sub(r'-?(utca|út|tér|körút|köz|fasor|sor|rakpart).*$', '', r['utca'])))[:7]
    valt = tulajdonos_valt(a, r)
    fa = keres(a.get('tulajdonos_nev'), ker, hu, r['hazszam'])
    fb = keres(r['tulajdonos_nev'], ker, hu, r['hazszam']) if valt else fa
    if fa is None or fb is None: idoz = 'nincs_nev'
    elif not valt: idoz = 'nincs_valtas'
    elif fa and not fb: idoz = '1938_utan'
    elif fb and not fa: idoz = '1938_elott'
    elif fa and fb: idoz = '1938_utan' if fa == 'cim' and fb == 'nev' else '1938_elott' if fb == 'cim' and fa == 'nev' else 'mindketto'
    else: idoz = 'egyik_sem'
    o = dict(haz1942=r['haz_id'], haz1933=a['haz_id'], kerulet=ker, lat=r.get('lat'), lon=r.get('lon'), valt=valt, talalt_a=fa, talalt_b=fb, idozites=idoz,
             tip33=TIP.get(a.get('tulajdonos_tipus'), 'magan'), tip42=TIP.get(r['tulajdonos_tipus'], 'magan'))
    k = (r['haz_id'], r['haz1933'])
    if k in REGI:
        q = REGI[k]
        if all(s(o[c]) == q[c] for c in ('valt', 'talalt_a', 'talalt_b', 'idozites')): ok += 1
        else: bad += 1
    else: uj.append(o)
print('ellenőrzés: egyezik', ok, 'eltér', bad, 'új pár', len(uj))
rows = list(REGI.values()) + [{c: s(o[c]) for c in cols} for o in uj]
with open(OUT + '173b_idozites.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols, delimiter=';'); w.writeheader(); w.writerows(rows)
json.dump(dict(egyezik=ok, elter=bad, uj=len(uj), uj_idozites=dict(collections.Counter(o['idozites'] for o in uj))), open(OUT + 'H008_173b_stat.json', 'w'), ensure_ascii=False, indent=1)
