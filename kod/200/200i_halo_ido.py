import csv, re, collections, json, pickle, numpy as np
exec(open('200h_panel.py').read().split("V = {1926")[0])
B = pickle.load(open('200h_panel.pkl', 'rb')); V, P, P3 = B['V'], B['P'], B['P3']
M = {r['ceg_kulcs']: r['egyseges_id'] for r in csv.DictReader(open(I + '10_halozat/179_kj_cegnev_megfeleltetes.csv'))}
def eid(n):
    k = ceg_kulcs(n)
    if k in M: return M[k]
    k2 = re.sub(r'\s+(rt|kft|bt)$', '', k)
    for s in ('', ' rt', ' kft'):
        if k2 + s in M: return M[k2 + s]
OUT = {}
# M1 – cégtulajdon aránya és koncentrációja a panelen
for nev, PP, evek in [('panel4', P, [1926, 1931, 1933, 1942]), ('panel3', P3, [1931, 1933, 1942])]:
    OUT[nev] = {'hazak': len(PP)}
    for ev in evek:
        d = {k: V[ev][k] for k in PP}; t = collections.Counter(x['tip'] for x in d.values())
        cg = collections.Counter(ceg_kulcs(x['nev']) for x in d.values() if x['tip'] == 'ceg')
        top10 = sum(c for _, c in cg.most_common(10)) / max(1, sum(cg.values()))
        OUT[nev][ev] = dict(ceg_arany=round(t['ceg'] / len(d), 4), kozuleti_arany=round(t['kozuleti'] / len(d), 4), magan_arany=round(t['magan'] / len(d), 4),
                            ceg_db=len(cg), ceg_haz=sum(cg.values()), top10_arany=round(top10, 3), tobbhazas_ceg=sum(1 for c in cg.values() if c >= 2))
        print(nev, ev, OUT[nev][ev])
# M2 – átmenetek a panelen (tulajdonostípus és azonos tulajdonos)
def same_owner(a, b):
    if a['tip'] == 'ceg' and b['tip'] == 'ceg': return ceg_kulcs(a['nev']) == ceg_kulcs(b['nev'])
    ka, kb = szemely_kulcs(a['nev']).split(), szemely_kulcs(b['nev']).split()
    return len(ka) >= 2 and ka[:2] == kb[:2]
OUT['atmenet'] = {}
for a, b, PP in [(1926, 1931, P), (1931, 1933, P3), (1933, 1942, P3), (1926, 1942, P)]:
    m = collections.Counter((V[a][k]['tip'], V[b][k]['tip']) for k in PP)
    so = collections.Counter(V[a][k]['tip'] for k in PP if same_owner(V[a][k], V[b][k])); base = collections.Counter(V[a][k]['tip'] for k in PP)
    OUT['atmenet'][f'{a}-{b}'] = dict(matrix={f'{x}>{y}': c for (x, y), c in m.items()}, azonos_tulajdonos={t: round(so[t] / base[t], 3) for t in base})
    print(a, b, 'azonos tulajdonos aránya típusonként:', OUT['atmenet'][f'{a}-{b}']['azonos_tulajdonos'], ' cég→magán', m[('ceg', 'magan')], 'magán→cég', m[('magan', 'ceg')])
pickle.dump(OUT, open('200i_m12.pkl', 'wb'))
json.dump(OUT, open('200i_m12.json', 'w'), indent=1, default=str)
