# H010 – az újrabontás átvezetése: geokódolt táblák (név, típus) és a honlap előfizetői rétegei (név)
# A koordináták és a címek nem változnak: az altételeket a 075 már a saját címükön geokódolta,
# csak a nevük volt „szülő – szövegtöredék” alakú.
import csv, json, sys, collections
U = sys.argv[1]; O = sys.argv[2]
stat = {}
for ev in (1948, 1949, 1950):
    N = {r['id']: r for r in csv.DictReader(open(O + f'077_tetelek_{ev}.csv', encoding='utf-8-sig'), delimiter=';') if r['H010']}
    gp = U + f'05_geokodolas/{ev}/077_BPTEL_{ev}_geokodolt.csv'
    with open(gp, encoding='utf-8-sig') as f:
        rd = csv.DictReader(f, delimiter=';'); cols = rd.fieldnames; G = list(rd)
    regi = {}; c = collections.Counter()
    for g in G:
        g['H010'] = ''
        r = N.get(g['id'])
        if not r: continue
        uj = r['nev'] + (', ' + r['jelleg'] if r['jelleg'] else '')
        regi[(g['szam'], g['nev'])] = uj
        g.update(tipus='fo', nev=r['nev'], teljes_nev=uj, H010='ujrabontott'); c['geokodolt'] += 1
    with open(O + f'077_BPTEL_{ev}_geokodolt.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, cols + ['H010'], delimiter=';'); w.writeheader(); w.writerows(G)
    sp = U + f'08_honlap/hallo-budapest/data/elofizetok_{ev}.json'
    E = json.load(open(sp, encoding='utf-8'))
    for t in E['tetelek']:
        uj = regi.get((t[5], t[2]))
        if uj: t[2] = uj; c['honlap'] += 1
    json.dump(E, open(O + f'elofizetok_{ev}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    stat[ev] = dict(c, ujrabontott=len(N)); print(ev, stat[ev])
json.dump(stat, open(O + 'H010_kaszkad_stat.json', 'w'), indent=1)
