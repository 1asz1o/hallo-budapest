# N010a – közös hívószámú csoportok minden kötetben; kötetek között: azonos cím + azonos szám, más név
#  A) köteten belül: azonos szám és azonos hely (kerület + utca + házszám) -> csoport; típus: több előfizető / ismétlés
#  B) kötetpárok között (ahol a számozás folytonos, lásd n010_common.SUFFIX): azonos hely + azonos szám (OCR-tűrés), más névkulcs
#     -> özvegyi utódlás, vezetéknév-változás (azonos utónév), cégesítés / cégből magánszemély, cégnév-változás, államosítás (1947–1950), vonalátvétel
import sys, json, re, collections, random
from rapidfuzz import fuzz
sys.path.insert(0, '/home/claude/N010'); from n010_common import *
OUT = '/home/claude/N010/out/'
DATA = {y: load(y) for y in EVEK}
ST = {'A': {}, 'B': {}}
EDGES = []
for y in EVEK:
    G = collections.defaultdict(list)
    for r in DATA[y]:
        h = hely(r['cim']); d = digits(r['tel'])
        if h and len(d) >= 4: G[(d, h)].append(r)
    s = collections.Counter(); mix = 0
    for (d, h), rs in G.items():
        if len(rs) < 2: continue
        ks = {nkey(r['nev']) for r in rs if nkey(r['nev'])}
        if len(ks) >= 2:
            s['tobb_elofizeto'] += 1; s['tobb_elofizeto_tetel'] += len(rs)
            org = [bool(ORG.search(r['nev'] or '')) for r in rs]
            if any(org) and not all(org): mix += 1
            for a, b in [(rs[i], rs[j]) for i in range(len(rs)) for j in range(i + 1, len(rs))]:
                if nkey(a['nev']) != nkey(b['nev']): EDGES.append((y, a['id'], b['id'], 'kozos_vonal'))
        else: s['ismetles'] += 1
    s['ceg_es_szemely_egy_vonalon'] = mix; s['tetel'] = len(DATA[y]); s['arany_tobb_elofizeto_tetel'] = round(s['tobb_elofizeto_tetel'] / len(DATA[y]), 3)
    ST['A'][y] = dict(s); print(y, dict(s))

GIV = collections.Counter()
for y in EVEK:
    for r in DATA[y]:
        k = nkey(r['nev']).split()
        if len(k) == 2 and not ORG.search(r['nev'] or ''): GIV[k[1]] += 1
tot_g = sum(GIV.values())
SUR = collections.Counter()
for y in EVEK:
    for r in DATA[y]:
        k = nkey(r['nev']).split()
        if len(k) == 2 and not ORG.search(r['nev'] or ''): SUR[k[0]] += 1
NV = re.compile(r'\bn\.\s?v\.|nemzeti vállalat|\bn\.v\b|állami|\bnv\b|vállalat\b.*\bn\.?\s?v', re.I)
SUCC = []
for (a, b), k in SUFFIX.items():
    idx = collections.defaultdict(list)
    for r in DATA[a]:
        h = hely(r['cim'])
        if h: idx[h].append(r)
    c = collections.Counter(); same_given_rand = []
    for r in DATA[b]:
        h = hely(r['cim'])
        if not h or h not in idx: continue
        cand = [x for x in idx[h] if num_eq(x['tel'], r['tel'], k)]
        if not cand: continue
        kb = nkey(r['nev'])
        x0 = cand[0]; w0a, w0b = nkey(x0['nev']).split(), kb.split()
        if len(w0a) == 2 and len(w0b) == 2 and w0a[0] == w0b[0] and w0b[1].endswith('ne') and not w0a[1].endswith('ne') and re.search(r'né\b', r['nev'] or '') and not re.search(r'né\b', x0['nev'] or '') and fuzz.ratio(w0b[1][:-2], w0a[1]) >= 75 and not ORG.search(r['nev'] or ''):
            c['ozvegyi'] += 1; SUCC.append(dict(par=f'{a}-{b}', tipus='ozvegyi', id_a=x0['id'], id_b=r['id'], nev_a=x0['nev'], nev_b=r['nev'], cim=r['cim'], tel=r['tel'])); continue
        # azonos vagy OCR-ben eltérő név (névkulcs-hasonlóság ≥ 80, vagy a teljes név token-halmaz-hasonlósága ≥ 85) = folytonos
        if any(nkey(x['nev']) == kb or fuzz.ratio(nkey(x['nev']), kb) >= 80 or fuzz.token_set_ratio(fold(x['nev']), fold(r['nev'])) >= 85 for x in cand): c['folytonos'] += 1; continue
        x = cand[0]; ka = nkey(x['nev']); oa, ob = bool(ORG.search(x['nev'] or '')), bool(ORG.search(r['nev'] or ''))
        wa, wb = ka.split(), kb.split()
        if not wa or not wb: continue
        if ob and NV.search(r['nev'] or '') and b >= 1948: t = 'allamositas'
        elif not oa and not ob and len(wa) == 2 and len(wb) == 2 and wb[0] == wa[0] and wb[1] in (wa[1] + 'ne', wa[1] + 'nee'): t = 'ozvegyi'
        elif not oa and ob and wa[0] in fold(r['nev']): t = 'cegesites'
        elif oa and not ob and wb[0] in fold(x['nev']): t = 'cegbol_maganszemely'
        elif oa and ob: t = 'cegnev_valtozas' if fuzz.token_set_ratio(fold(x['nev']), fold(r['nev'])) < 60 else 'folytonos_ocr'
        elif not oa and not ob and len(wa) == 2 and len(wb) == 2 and wa[1] == wb[1] and fuzz.ratio(wa[0], wb[0]) < 70 and GIV[wa[1]] >= 20 and SUR[wa[0]] >= 3 and SUR[wb[0]] >= 3: t = 'vezeteknev_valtozas'
        elif not oa and not ob and len(wa) == 2 and len(wb) == 2 and wa[1] == wb[1] and fuzz.ratio(wa[0], wb[0]) < 70: t = 'bizonytalan_ocr'
        elif not oa and not ob and len(wa) == 2 and len(wb) == 2 and wa[1] == wb[1]: t = 'folytonos_ocr'
        elif not oa and not ob: t = 'vonalatvetel_szemely'; same_given_rand.append((wa[1] if len(wa) == 2 else '', wb[1] if len(wb) == 2 else ''))
        else: t = 'egyeb'
        c[t] += 1
        if t == 'folytonos_ocr': c['folytonos'] += 1; c.pop('folytonos_ocr', None); continue
        SUCC.append(dict(par=f'{a}-{b}', tipus=t, id_a=x['id'], id_b=r['id'], nev_a=x['nev'], nev_b=r['nev'], cim=r['cim'], tel=r['tel']))
    # a vezetéknév-változás valószínű hamis aránya: azonos utónév véletlenül (a személyes vonalátvételek utónév-eloszlása alapján)
    pers = c['vezeteknev_valtozas'] + c['vonalatvetel_szemely']
    exp_same = sum((GIV[g] / tot_g) for g, _ in same_given_rand) / max(len(same_given_rand), 1)
    d = dict(c); d['szemely_valtas_osszes'] = pers
    d['vezeteknev_valtozas_arany'] = round(c['vezeteknev_valtozas'] / max(pers, 1), 3)
    d['azonos_utonev_varhato_veletlenul'] = round(exp_same, 3)
    d['vezeteknev_valtozas_tobblet_becsles'] = max(0, round(c['vezeteknev_valtozas'] - exp_same * pers))
    ST['B'][f'{a}→{b}'] = d; print(a, b, d)
json.dump(ST, open(OUT + 'N010_stat.json', 'w'), ensure_ascii=False, indent=1)
import csv
with open(OUT + 'N010_utodlasok_BELSO.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(SUCC[0]), delimiter=';'); w.writeheader(); w.writerows(SUCC)
with open(OUT + 'N010_kozos_vonal_elek.csv', 'w', encoding='utf-8') as f:
    f.write('ev;id_a;id_b;tipus\n')
    for e in EDGES: f.write(';'.join(map(str, e)) + '\n')
# minta-ellenőrzéshez
random.seed(3)
for t in ['vezeteknev_valtozas', 'ozvegyi', 'cegesites', 'allamositas', 'cegnev_valtozas']:
    xs = [s for s in SUCC if s['tipus'] == t]; print('==', t, len(xs))
    for s in random.sample(xs, min(6, len(xs))): print('   ', s['par'], '|', s['nev_a'], '→', s['nev_b'], '|', s['cim'])
