# 200h – tulajdon–személy–cég háló időben: háztábla (panel) 1926–1931–1933–1942, cégtulajdonosok a közjegyzői cégsorhoz kötve
import csv, re, collections, json, pickle
I = 'I/'
def ceg_kulcs(c):
    c = c.lower().replace('„', '').replace('”', '').replace('"', '')
    c = re.sub(r'részvénytársaság|r\.?\s*-?\s*t\.?(?=\W|$)', ' rt ', c)
    c = re.sub(r'korlátolt felelősségű társaság|k\.?\s*f\.?\s*t\.?(?=\W|$)', ' kft ', c)
    c = re.sub(r'\bcég\b|\bcégnél\b', ' ', c); c = re.sub(r'[^\wáéíóöőúüű]+', ' ', c)
    return re.sub(r'\s+', ' ', c).strip()
def szemely_kulcs(n):
    n = re.sub(r'\b(dr|ifj|id|özv|vitéz|néhai)\b\.?', ' ', n, flags=re.I); n = re.sub(r'[^\wáéíóöőúüű\- ]+', ' ', n.lower())
    return re.sub(r'\s+', ' ', n).strip()
TIP = {'magan': 'magan', 'maganszemely': 'magan', 'hazaspar': 'magan', 'tulajdonostarsak': 'magan', 'hagyatek': 'magan',
       'ceg': 'ceg', 'kozt': 'kozuleti', 'fovaros': 'kozuleti', 'allam': 'kozuleti', 'egyhazi': 'kozuleti', 'egyesulet': 'kozuleti'}
def load(f, sep, ev, key):
    out = {}
    rows = list(csv.DictReader(open(I + f, encoding='utf-8-sig'), delimiter=sep))
    if ev in (1931, 1942): rows.sort(key=lambda r: r.get('kapcs_biztos') != 'True')   # H006/H007: egy 1933-as házhoz a biztos (1:1) kapcsolat az elsődleges
    if ev == 1926: rows.sort(key=lambda r: r.get('biztos33') != 'True')   # H008: 1926-ban is a biztos (1:1) kapcsolat az elsődleges
    for r in rows:
        if r.get('tetel_tipus') not in ('ingatlan',) or not r.get('tulajdonos_nev'): continue
        k = r['haz_id'] if ev == 1933 else r.get(key)
        if not k: continue
        out.setdefault(k, dict(nev=r['tulajdonos_nev'], tip=TIP.get(r.get('tulajdonos_tipus', ''), 'magan'), lak=r.get('tulajdonos_lakcim', ''), ker=r.get('kerulet')))
    return out
V = {1926: load('12_ingatlan_cimtar/177_haztulajdonosok_1926.csv', ';', 1926, 'haz1933'),
     1931: load('12_ingatlan_cimtar/174_hazjegyzek_1931.csv', ';', 1931, 'haz1933'),
     1933: load('12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', ';', 1933, None),
     1942: load('12_ingatlan_cimtar/172_ingatlanok_1942.csv', ',', 1942, 'haz1933')}
for ev, d in V.items(): print(ev, 'házak (1933-as kulccsal):', len(d), collections.Counter(x['tip'] for x in d.values()))
P = set(V[1926]) & set(V[1931]) & set(V[1933]) & set(V[1942]); print('panel (mind a négy kötetben):', len(P))
P3 = set(V[1931]) & set(V[1933]) & set(V[1942]); print('panel 1931–1933–1942:', len(P3))
# cégkulcs → egységes cég (179)
M = {r['ceg_kulcs']: r['egyseges_id'] for r in csv.DictReader(open(I + '10_halozat/H001_kj_cegnev_megfeleltetes.csv'))}
def eid(n):
    k = ceg_kulcs(n)
    if k in M: return M[k]
    k2 = re.sub(r'\s+(rt|kft|bt)$', '', k)
    for s in ('', ' rt', ' kft'):
        if k2 + s in M: return M[k2 + s]
    return None
for ev, d in V.items():
    cg = [x for x in d.values() if x['tip'] == 'ceg']; ok = [x for x in cg if eid(x['nev'])]
    print(ev, 'cégtulajdonú ház', len(cg), 'ebből a cégsorhoz köthető', len(ok), f'{len(ok)/max(1,len(cg)):.0%}', 'egyedi cég', len(set(ceg_kulcs(x["nev"]) for x in cg)))
pickle.dump(dict(V=V, P=P, P3=P3), open('200h_panel.pkl', 'wb'))
