import pickle, numpy as np, collections, json
B = pickle.load(open('200c_pca.pkl', 'rb')); rows = B['rows']
by = collections.defaultdict(dict)
for r in rows: by[r['u']][r['ev']] = r
EV = sorted(set(r['ev'] for r in rows)); out = {}
H = lambda a, b: 1 - np.sqrt(0.5 * ((np.sqrt(np.array(a) / sum(a)) - np.sqrt(np.array(b) / sum(b))) ** 2).sum())
rng = np.random.default_rng(2)
for a, b in [(1906, 1917), (1917, 1929), (1929, 1936), (1936, 1945), (1936, 1947), (1945, 1946), (1946, 1947), (1947, 1948), (1948, 1949), (1949, 1950), (1929, 1950)]:
    S = [u for u in by if a in by[u] and b in by[u]]
    if len(S) < 10: continue
    rr = [round(float(np.corrcoef([by[u][a]['pc'][i] for u in S], [by[u][b]['pc'][i] for u in S])[0, 1]), 2) for i in range(3)]
    same = np.mean([H(by[u][a]['cnt'], by[u][b]['cnt']) for u in S])
    perm = np.mean([np.mean([H(by[u][a]['cnt'], by[v][b]['cnt']) for u, v in zip(S, rng.permutation(S))]) for _ in range(30)])
    out[f'{a}-{b}'] = dict(utca=len(S), r_pc=rr, hasonlosag=round(float(same), 3), veletlen=round(float(perm), 3))
    print(a, b, out[f'{a}-{b}'])
# legnagyobb változás 1929→1950 és 1936→1949
for a, b in [(1929, 1950), (1936, 1949)]:
    S = [u for u in by if a in by[u] and b in by[u]]
    ch = sorted(((H(by[u][a]['cnt'], by[u][b]['cnt']), u, [round(by[u][b]['pc'][i] - by[u][a]['pc'][i], 2) for i in range(2)]) for u in S))
    print(a, b, 'legstabilabb:', [(u, round(s, 2)) for s, u, _ in ch[-6:]]); print('   legtöbbet változott:', [(u, round(s, 2), d) for s, u, d in ch[:8]])
json.dump(out, open('200e_tartossag.json', 'w'), indent=1)
