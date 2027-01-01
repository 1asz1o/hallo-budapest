import csv, re, collections, json, pickle, numpy as np
import networkx as nx
exec(open('200h_panel.py').read().split("V = {1926")[0])
B = pickle.load(open('200h_panel.pkl', 'rb')); V = B['V']
M = {r['ceg_kulcs']: r['egyseges_id'] for r in csv.DictReader(open(I + '10_halozat/179_kj_cegnev_megfeleltetes.csv'))}
def eid(n):
    k = ceg_kulcs(n)
    if k in M: return M[k]
    k2 = re.sub(r'\s+(rt|kft|bt)$', '', k)
    for s in ('', ' rt', ' kft'):
        if k2 + s in M: return M[k2 + s]
KJ = list(csv.DictReader(open(I + '10_halozat/164_kj_kapcsolatok.csv')))
# 1938-as tulajdonosi névsor (cég- és személytulajdonosok, lakcímmel)
O38 = [r for r in csv.DictReader(open(I + '12_ingatlan_cimtar/173_haztulajdonosok_1938.csv', encoding='utf-8-sig'), delimiter=';')]
VOL = {1926: [dict(nev=x['nev'], tip=x['tip'], lak=x['lak']) for x in V[1926].values()],
       1933: [dict(nev=x['nev'], tip=x['tip'], lak=x['lak']) for x in V[1933].values()],
       1938: [dict(nev=r['tulajdonos_nev'], tip={'magan': 'magan', 'ceg': 'ceg', 'kozt': 'kozuleti'}.get(r['tulajdonos_tipus'], 'magan'), lak=r['lakcim']) for r in O38],
       1942: [dict(nev=x['nev'], tip=x['tip'], lak=x['lak']) for x in V[1942].values()]}
ABL = {1926: (1924, 1928), 1933: (1929, 1935), 1938: (1936, 1940), 1942: (1941, 1944)}
UTCA = re.compile(r'([A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű]+)[\s-]*(?:u\.|utca|út|útja|tér|krt|körút|rakpart|sor|fasor)', re.I)
def utcatok(s): return {m.group(1).lower() for m in UTCA.finditer(s or '')}
OUT = {}
for ev, (a, b) in ABL.items():
    vol = VOL[ev]
    firmown = collections.Counter(eid(x['nev']) for x in vol if x['tip'] == 'ceg'); firmown.pop(None, None)
    own_n = sum(1 for x in vol if x['tip'] == 'ceg'); own_firms = len(set(ceg_kulcs(x['nev']) for x in vol if x['tip'] == 'ceg'))
    # magántulajdonosok névkulcsa (ritkaság: a kötetben egyszer szereplő, ≥2 tagú kulcs; „és neje” stb. levágva)
    pk = collections.defaultdict(list)
    for x in vol:
        if x['tip'] != 'magan': continue
        n = re.split(r'\s+(?:és|s)\s+|,', x['nev'])[0]; k = szemely_kulcs(n)
        if len(k.split()) >= 2: pk[k].append(x)
    rows = [r for r in KJ if a <= int(r['ev']) <= b and r['szemely_kulcs']]
    kjfirm = collections.defaultdict(set); perslak = collections.defaultdict(set)
    for r in rows:
        e = M.get(r['ceg_kulcs']) if r['ceg_kulcs'] else None
        if e: kjfirm[e].add(r['szemely_kulcs'])
        perslak[r['szemely_kulcs']].add(r['lakhely'])
    hb = [e for e in firmown if e in kjfirm]                       # házbirtokos cégek a közjegyzői ablakban
    G = nx.Graph()
    for e in hb:
        for p in kjfirm[e]: G.add_edge(('c', e), ('p', p))
    pers = [n for n in G if n[0] == 'p']; inter = [p for p in pers if G.degree(p) >= 2]
    proj = nx.Graph()
    for p in inter:
        fs = [n for n in G[p]]
        for i in range(len(fs)):
            for j in range(i + 1, len(fs)): proj.add_edge(fs[i], fs[j])
    comps = sorted((len(c) for c in nx.connected_components(proj)), reverse=True) if proj.number_of_nodes() else []
    # cégképviselők, akik magánszemélyként háztulajdonosok (minden közjegyzői cég, nem csak házbirtokos)
    reps = {r['szemely_kulcs'] for r in rows if r['ceg_kulcs']}
    m75 = [k for k in reps if k in pk and len(pk[k]) == 1]
    m95 = [k for k in m75 if utcatok(pk[k][0]['lak']) & set().union(*[utcatok(l) for l in perslak[k]])]
    OUT[ev] = dict(ablak=f'{a}–{b}', kj_resztvevo=len(rows), kj_ceg=len(kjfirm), cegtulajdonu_haz=own_n, haztulajdonos_ceg=own_firms,
                   cegsorhoz_kotott_haztulajdonos_ceg=len(firmown), ebbol_kj_ablakban=len(hb), kepviselo=len(pers), tobb_hazbirtokos_cegnel=len(inter),
                   osszefonodas_el=proj.number_of_edges(), osszefonodo_ceg=proj.number_of_nodes(), legnagyobb_komponens=comps[0] if comps else 0,
                   kepviselo_es_haztulajdonos_075=len(m75), kepviselo_es_haztulajdonos_095=len(m95), kepviselo_ossz=len(reps),
                   arany_kepviselo_haztulajdonos=round(len(m75) / max(1, len(reps)), 3), m95=sorted(m95), m75=sorted(m75))
    print(ev, {k: v for k, v in OUT[ev].items() if k not in ('m95', 'm75')})
# tartósság: ugyanazon személyek (0,75) több ablakban
E = sorted(OUT)
for i in range(len(E) - 1):
    A, Bx = set(OUT[E[i]]['m75']), set(OUT[E[i + 1]]['m75']); print(E[i], '→', E[i + 1], 'közös képviselő-háztulajdonos:', len(A & Bx), 'of', len(A))
pickle.dump(OUT, open('200j_belso.pkl', 'wb'))   # BELSŐ: névkulcsokat tartalmaz
json.dump({k: {kk: vv for kk, vv in v.items() if kk not in ('m95', 'm75')} for k, v in OUT.items()}, open('200j_halo_ablakok.json', 'w'), ensure_ascii=False, indent=1)
