# N007a – a teljes 1920–1944-es közjegyzői cégjegyzési háló: öt időablak, statisztikai gerinc (hipergeometrikus szűrő),
#          Leiden-közösségek, centralitás, időbeli tartósság, cégutódlás-jelek 1936–1944
# Személyazonosság: a H003 szabálya (név + lakcím-aláírás; azonos név több címmel = több személy) a teljes időszakra.
# Cég: a H001 egységes azonosítója.
import sys, json, re, collections, itertools, math
import numpy as np, igraph as ig, leidenalg as la
from scipy.stats import hypergeom
IN, OUT = '/home/claude/N006/in/', '/home/claude/N007/out/'
import os; os.makedirs(OUT, exist_ok=True)
src = open('/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/H003/H003_halozat_ujraepites.py', encoding='utf-8').read()
src = src.split('# ---------- 1) közjegyzői résztvevők')[0]
sys.argv = ['H003', IN, OUT]; G = {}; exec(src, G)
MAP, CEG, cim_al = G['MAP'], G['CEG'], G['cim_al']
import csv
K = list(csv.DictReader(open(IN + '164_kj_kapcsolatok.csv', encoding='utf-8')))
for r in K: r['_al'] = cim_al(r['lakhely']); r['_sig'] = '|'.join(r['_al'][:2]) if r['_al'][1] else ''; r['ev'] = int(r['ev'])
sigs = collections.defaultdict(set)
for r in K:
    if r['szemely_kulcs'] and r['_sig']: sigs[r['szemely_kulcs']].add(r['_sig'])
def szem_id(r):
    k = r['szemely_kulcs']
    if not k: return None
    S = sigs.get(k, set())
    if len(S) <= 1: return 'P:' + k + ('|' + next(iter(S)) if S else '')
    return 'P:' + k + '|' + r['_sig'] if r['_sig'] else None
REC = []   # (év, személy, cég, okirat)
for r in K:
    p = szem_id(r)
    if p and r['ceg_kulcs'] in MAP: REC.append((r['ev'], p, MAP[r['ceg_kulcs']], r['id']))
ABL = [(1920, 1924), (1925, 1929), (1930, 1934), (1935, 1939), (1940, 1944)]
lab = lambda a: f'{a[0]}–{a[1]}'
TIP = [('pénzügy', r'bank|takarék|hitel|biztosít|pénz'), ('közlekedés', r'vasút|hév|közlekedés|hajóz|autó|gépkocsi|automobil|fuvar'),
       ('szövetkezet', r'szövetkezet'), ('ingatlan', r'ingatlan|bérház|házkezel|telek|parcell'), ('ipar', r'gyár|ipar|malom|művek|üzem|textil|vegyi|fém|gép|tégla|szesz|sör|cukor'),
       ('kereskedelem', r'kereskedel|áruház|export|import|nagykeresked'), ('sajtó', r'lap|nyomda|kiadó|hírlap|újság')]
def tip(e):
    n = CEG[e]['egyseges_nev'].lower()
    for t, rx in TIP:
        if re.search(rx, n): return t
    return 'egyéb'
ST = dict(rekord=len(REC), szemely=len({r[1] for r in REC}), ceg=len({r[2] for r in REC}))
W = {}
for a in ABL:
    R = [r for r in REC if a[0] <= r[0] <= a[1]]
    pf = collections.defaultdict(set); fp = collections.defaultdict(set)
    for _, p, f, _ in R: pf[p].add(f); fp[f].add(p)
    N = len(pf)
    pairs = collections.Counter()
    for p, fs in pf.items():
        if len(fs) >= 2:
            for x, y in itertools.combinations(sorted(fs), 2): pairs[(x, y)] += 1
    # hipergeometrikus szűrő (Tumminello et al. 2011), Bonferroni a vizsgált párokra, alfa = 0,01
    thr = 0.01 / max(len(pairs), 1)
    bb = {(x, y): w for (x, y), w in pairs.items() if hypergeom.sf(w - 1, N, len(fp[x]), len(fp[y])) < thr}
    W[lab(a)] = dict(pf=pf, fp=fp, pairs=pairs, bb=bb)
    nodes = sorted({x for e in bb for x in e}); ix = {n: i for i, n in enumerate(nodes)}
    g = ig.Graph(n=len(nodes), edges=[(ix[x], ix[y]) for x, y in bb], edge_attrs=dict(weight=[bb[e] for e in bb])); g.vs['name'] = nodes
    s = dict(okirat=len({r[3] for r in R}), szemely=N, ceg=len(fp), tobb_cegnel=sum(1 for fs in pf.values() if len(fs) >= 2),
             legalabb3_cegnel=sum(1 for fs in pf.values() if len(fs) >= 3), nyers_el=len(pairs), gerinc_el=len(bb), gerinc_ceg=len(nodes))
    if len(nodes) >= 3:
        comps = g.connected_components(); s['gerinc_komponens'] = len(comps); s['gerinc_legnagyobb'] = max(len(c) for c in comps)
        parts = [la.find_partition(g, la.ModularityVertexPartition, weights='weight', seed=sd) for sd in range(10)]
        best = max(parts, key=lambda p: p.quality())
        from igraph import compare_communities
        s['leiden_modularitas'] = round(best.modularity, 3); s['leiden_kozosseg'] = len(best)
        s['leiden_stabilitas_nmi'] = round(float(np.mean([compare_communities(best.membership, p.membership, method='nmi') for p in parts])), 3)
        comm = []
        for ci, mem in enumerate(sorted(best, key=len, reverse=True)[:12]):
            fs = [nodes[i] for i in mem]; tc = collections.Counter(tip(f) for f in fs)
            top = sorted(fs, key=lambda f: -g.degree(ix[f]))[:5]
            comm.append(dict(meret=len(fs), tipusok=dict(tc.most_common(3)), kozponti_cegek=[CEG[f]['egyseges_nev'] for f in top]))
        s['kozossegek'] = comm
        btw = g.betweenness(weights=None); deg = g.degree()
        order = np.argsort(btw)[::-1][:12]
        s['kozvetitok'] = [dict(ceg=CEG[nodes[i]]['egyseges_nev'], tipus=tip(nodes[i]), betweenness=round(btw[i], 1), fokszam=deg[i]) for i in order if btw[i] > 0]
        s['kcore_max'] = max(g.coreness()) if g.vcount() else 0
        W[lab(a)]['memb'] = {nodes[i]: m for i, m in enumerate(best.membership)}
        # típus-homofília a gerincen
        same = sum(1 for x, y in bb if tip(x) == tip(y) and tip(x) != 'egyéb'); s['gerinc_azonos_tipus_arany'] = round(same / max(len(bb), 1), 3)
    ST[lab(a)] = s
    print(lab(a), {k: v for k, v in s.items() if k not in ('kozossegek', 'kozvetitok')})
# ---------- időbeli tartósság ----------
L = [lab(a) for a in ABL]; T = {}
for x, y in zip(L, L[1:]):
    fx, fy = set(W[x]['fp']), set(W[y]['fp']); px, py = set(W[x]['pf']), set(W[y]['pf'])
    ex, ey = set(W[x]['bb']), set(W[y]['bb'])
    T[f'{x} → {y}'] = dict(ceg_megmarad=round(len(fx & fy) / len(fx), 3), szemely_megmarad=round(len(px & py) / len(px), 3),
                          gerinc_el_megmarad=round(len(ex & ey) / max(len(ex), 1), 3), gerinc_el_jaccard=round(len(ex & ey) / max(len(ex | ey), 1), 3))
    # közösségek folytonossága: a mindkét ablakban gerinc-csomópont cégpárok közül hány marad egy közösségben
    if 'memb' in W[x] and 'memb' in W[y]:
        common = sorted(set(W[x]['memb']) & set(W[y]['memb']))
        if len(common) >= 10:
            from igraph import compare_communities
            T[f'{x} → {y}']['kozos_gerinc_ceg'] = len(common)
            T[f'{x} → {y}']['kozosseg_nmi'] = round(compare_communities([W[x]['memb'][c] for c in common], [W[y]['memb'][c] for c in common], method='nmi'), 3)
ST['tartossag'] = T
print(json.dumps(T, ensure_ascii=False, indent=0))
# ---------- cégutódlás-jelek ----------
first = {}; years_p = collections.defaultdict(set)
for ev, p, f, _ in REC:
    first[p] = min(first.get(p, 9999), ev); years_p[p].add(ev)
# (a) új, több cégnél egyszerre megjelenő jegyzők: belépési évjárat szerint, a belépéstől számított 3 éven belüli cégszám
coh = collections.defaultdict(lambda: [0, 0, 0])
pf_all = collections.defaultdict(lambda: collections.defaultdict(set))
for ev, p, f, _ in REC: pf_all[p][ev].add(f)
for p, y0 in first.items():
    fs = set().union(*[pf_all[p].get(y, set()) for y in range(y0, y0 + 3)])
    coh[y0][0] += 1; coh[y0][1] += len(fs) >= 3; coh[y0][2] += len(fs) >= 5
okir = collections.Counter(ev for ev, *_ in REC)
ST['uj_jegyzok_evjarat'] = {y: dict(uj=c[0], harom_ceg=c[1], ot_ceg=c[2], arany_harom=round(c[1] / c[0], 4), rekord_ev=okir[y]) for y, c in sorted(coh.items())}
# (b) teljes jegyzőcsere: a korábbi időszak minden jegyzője eltűnik a cég mellől, és újak jelennek meg
fpy = collections.defaultdict(lambda: collections.defaultdict(set))
for ev, p, f, _ in REC: fpy[f][ev].add(p)
def csere(e0, e1, k0, k1):
    n = full = 0
    for f, d in fpy.items():
        A = set().union(*[d[y] for y in range(e0, e1 + 1) if y in d]); B = set().union(*[d[y] for y in range(k0, k1 + 1) if y in d])
        if A and B: n += 1; full += not (A & B)
    return dict(ceg=n, teljes_csere=full, arany=round(full / max(n, 1), 3))
ST['jegyzocsere'] = {'1925–1929 → 1932–1936': csere(1925, 1929, 1932, 1936), '1930–1934 → 1937–1941': csere(1930, 1934, 1937, 1941),
                     '1932–1937 → 1939–1944': csere(1932, 1937, 1939, 1944), '1920–1924 → 1927–1931': csere(1920, 1924, 1927, 1931)}
# (c) a gerinc-élek hordozói: új (az ablakban először feltűnő) vagy régi jegyzők
for x in L[2:]:
    a0 = int(x[:4]); R = W[x]
    newp = {p for p in R['pf'] if first[p] >= a0}
    carriers = collections.Counter()
    for (u, v) in R['bb']:
        common = R['fp'][u] & R['fp'][v]
        carriers['uj' if common <= newp else ('regi' if not (common & newp) else 'vegyes')] += 1
    ST[x]['gerinc_el_hordozoja'] = dict(carriers)
print(json.dumps({k: ST[k] for k in ['jegyzocsere']}, ensure_ascii=False))
print({y: v for y, v in ST['uj_jegyzok_evjarat'].items()})
json.dump(ST, open(OUT + 'N007_stat.json', 'w'), ensure_ascii=False, indent=1)
# gerinc-élek exportja (cégazonosítókkal, nevek nélkül a személyekre)
with open(OUT + 'N007_gerinc_elek.csv', 'w', encoding='utf-8') as fo:
    fo.write('ablak;ceg_a;ceg_b;kozos_jegyzo;kozosseg_a;kozosseg_b\n')
    for x in L:
        m = W[x].get('memb', {})
        for (u, v), w in W[x]['bb'].items(): fo.write(f'{x};{u};{v};{w};{m.get(u, "")};{m.get(v, "")}\n')
