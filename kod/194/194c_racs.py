# 194c – cégmutatók rácscellákba (EOV 50/100/200/500 m), évenként és évpáronként; mindkét cégkörre (j = jogi formás, s = szaknévsori)
# Állapot (évenként): n = cégtételek száma; su = cégsűrűség: a cégtételek aránya a cella összes térképezett előfizetőjéből (%; telefonkönyvi években);
#   lq = telephelyi hányados: a cella cégaránya osztva a városi cégaránnyal (1 = városi átlag; ≥ 10 előfizető) – az évek között ezt vetjük össze, mert a
#        városi cégarány a kötetek eltérő névmezői és szaknévsori kapcsolási aránya miatt évenként módszertanilag is ingadozik;
#   rt = részvénytársaság/kft aránya a cégek közt (%); ip = ipari ágazatú cégek aránya az ágazattal besoroltak közt (%). Arány csak ≥ 5 cég (su: ≥ 10 előfizető) esetén.
# Változás (évpáronként): dlq = a telephelyi hányados változása (B − A; mindkét évben ≥ 10 előfizető) – a cégek viszonylagos térbeli átrendeződése;
#   mg = az A-évi cégek közül a B-évi teljes névsorban újra megtalált (%; kísérleti, ≥ 5 cég)
import json, collections
from pyproj import Transformer
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; Bk = Transformer.from_crs(23700, 4326, always_xy=True).transform
R = {int(k): v for k, v in json.load(open('cegek_evenkent.json')).items()}
OSSZ = {int(k): v for k, v in json.load(open('osszes_elofizeto.json')).items()}
V = json.load(open('valtozas.json'))
OUT = '/home/claude/work/site/data/racs/'
EVEK = [1906, 1917, 1921, 1929, 1936, 1941, 1945, 1946, 1947, 1948, 1949, 1950]
PAROK = [(1906, 1917), (1917, 1929), (1929, 1936), (1936, 1945), (1945, 1947), (1947, 1948), (1936, 1948), (1948, 1949), (1949, 1950)]
def cella(lon, lat, m): x, y = F(lon, lat); return (int(x // m), int(y // m))
def geom(k, m):
    x0, y0 = k[0] * m, k[1] * m; cs = [[round(a, 6), round(b, 6)] for a, b in (Bk(x0, y0), Bk(x0 + m, y0), Bk(x0 + m, y0 + m), Bk(x0, y0 + m))]
    return {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}
pct = lambda a, b: round(100 * a / b, 1)
stat = collections.defaultdict(dict)
for m in (50, 100, 200, 500):
    ALL = {ev: collections.Counter(cella(lo, la, m) for lo, la in OSSZ[ev] if lo is not None) for ev in OSSZ}
    ALLAP = {}
    VAROS = {}
    for ev in EVEK:
        tot_all = sum(1 for lo, la in OSSZ.get(ev, []) if lo is not None)
        for kor, fl in (('j', 'jogi'), ('s', 'szak')):
            nf = sum(1 for r in R[ev] if r[fl] and r['lat'] is not None)
            VAROS[(ev, kor)] = nf / tot_all if tot_all and nf else None
        C = collections.defaultdict(lambda: {'j': [], 's': []})
        for r in R[ev]:
            if r['lat'] is None: continue
            k = cella(r['lon'], r['lat'], m)
            if r['jogi']: C[k]['j'].append(r)
            if r['szak']: C[k]['s'].append(r)
        feat = []; ALLAP[ev] = {}
        for k, d in C.items():
            p = {}
            tot = ALL.get(ev, {}).get(k, 0)
            for kor in ('j', 's'):
                L = d[kor]
                if not L: continue
                p[kor + 'n'] = len(L)
                if tot >= 10:
                    p[kor + 'su'] = pct(len(L), tot)
                    if VAROS[(ev, kor)]: p[kor + 'lq'] = round(len(L) / tot / VAROS[(ev, kor)], 2)
                if len(L) >= 5:
                    p[kor + 'rt'] = pct(sum(r['rt'] for r in L), len(L))
                    A = [r for r in L if r['agazat'] and r['agazat'] != 'Besorolatlan']
                    if len(A) >= 5: p[kor + 'ip'] = pct(sum(r['ipar'] for r in A), len(A))
            if not p: continue
            p['ossz'] = tot; ALLAP[ev][k] = (p, d)
            feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat), m=m), 'geometry': geom(k, m)})
        json.dump({'type': 'FeatureCollection', 'meret': m, 'ev': ev, 'features': feat}, open(OUT + f'ceg{ev}_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        stat[ev][m] = len(feat)
    for a, b in PAROK:
        ki = V[f'{a}_{b}']['ki']; feat = []
        for k in set(ALLAP[a]) | set(ALLAP[b]):
            pa, da = ALLAP[a].get(k, ({}, {'j': [], 's': []})); pb, db = ALLAP[b].get(k, ({}, {'j': [], 's': []}))
            p = {}
            for kor in ('j', 's'):
                ta, tb = ALL[a].get(k, 0), ALL[b].get(k, 0)
                if ta >= 10 and tb >= 10 and VAROS[(a, kor)] and VAROS[(b, kor)] and (da[kor] or db[kor]):
                    lqa = len(da[kor]) / ta / VAROS[(a, kor)]; lqb = len(db[kor]) / tb / VAROS[(b, kor)]
                    p[kor + 'dlq'] = round(lqb - lqa, 2)
                L = da[kor]
                if len(L) >= 5:
                    p[kor + 'mg'] = pct(sum(ki[str(r['i'])] != 'eltunt' for r in L), len(L)); p[kor + 'mgn'] = len(L)
                p[kor + 'na'] = len(da[kor]); p[kor + 'nb'] = len(db[kor])
            if not any(x in p for x in ('jdlq', 'sdlq', 'jmg', 'smg')): continue
            feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat), m=m), 'geometry': geom(k, m)})
        json.dump({'type': 'FeatureCollection', 'meret': m, 'par': [a, b], 'features': feat}, open(OUT + f'cegv{a}_{b}_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
stat['varos_cegarany'] = {f'{e}_{k}': round(100 * v, 2) for (e, k), v in VAROS.items() if v}
json.dump(stat, open('194c_stat.json', 'w'), indent=1); print(dict(stat))
