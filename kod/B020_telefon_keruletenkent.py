"""B020 – A vádlottak telefon-előfizetői aránya a saját kerületük előfizetői sűrűségéhez mérve (közvetett standardizálás).
Előfizetők: 1936-os és 1948-as telefonkönyv (honlap data/elofizetok_*.json), kerület a címből.
Vádlottak: BFL büntetőügyek, budapesti lakcímű vádlottak, lakcímbeli kerület; találat: a B011 név+cím párosítása (saját előfizetés)."""
import json, re, collections, sys
import pandas as pd
sys.path.insert(0, '/home/claude/b017'); from nsz1930_kerulet import R as R30
D = '/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV']
n = json.load(open('/home/claude/b018/out/B018_nep.json'))
POP = {'1930–1944': {k: (R30[k][0] + n['nep1941'][k]) / 2 for k in ROM}, '1945–1949': {k: n['nep1949'][k] for k in ROM}}
rx = re.compile(r'^\s*(X{0,1}(?:IX|IV|V?I{0,3}|X)|XI{1,3}|XIV)\.\s')
def ker(c):
    m = re.match(r'^\s*([IVX]{1,4})\.', c or ''); return m.group(1) if m and m.group(1) in ROM else None
from shapely.geometry import shape, Point
POLY = [(f['properties']['kerulet'], shape(f['geometry'])) for f in json.load(open(D + 'keruletek_1945.json'))['features']]
sub = {}
for per, y in (('1930–1944', 1936), ('1945–1949', 1948)):
    d = json.load(open(D + f'elofizetok_{y}.json')); f = d['mezok']; ic, ij = f.index('cim'), f.index('jelleg')
    c_all, c_lak = collections.Counter(), collections.Counter(); jel = collections.Counter()
    for t in d['tetelek']:
        jel[t[ij]] += 1
        k = None
        if t[0] and t[1]:
            pt = Point(t[0], t[1]); k = next((q for q, g in POLY if g.contains(pt)), None)
        if k: c_all[k] += 1
    sub[per] = dict(ev=y, osszes=c_all, lakas=c_lak, jelleg=jel.most_common(6), n=len(d['tetelek']))
    print(per, y, 'tétel', len(d['tetelek']), 'kerülettel', sum(c_all.values()), jel.most_common(6))
v = pd.read_csv('/home/claude/bunugy/out/B003_ugy_szemely_geo.csv', usecols=['szerep', 'ev', 'kerulet', 'bp'], low_memory=False)
v = v[v.szerep.str.startswith('vádlott', na=False) & (v.bp == 1) & v.kerulet.notna()]
v['k'] = v.kerulet.astype(int).clip(1, 14).map(lambda i: ROM[i - 1])
m = pd.read_csv('/home/claude/b011/out/B011_parositasok.csv'); m = m[m.telefon_ev.notna()]
m['k'] = m.lakcim.str.extract(r'Budapest\s+([IVX]{1,4})\.', expand=False)
out = {}
for per, a, b in (('1930–1944', 1930, 1944), ('1945–1949', 1945, 1949)):
    nd = v[(v.ev >= a) & (v.ev <= b)].k.value_counts(); ob = m[(m.ev >= a) & (m.ev <= b)].k.value_counts()
    rows = {}
    for k in ROM:
        dens = 1000 * sub[per]['osszes'][k] / POP[per][k]
        rows[k] = dict(vadlott=int(nd.get(k, 0)), talalat=int(ob.get(k, 0)), elofizeto=sub[per]['osszes'][k], nep=round(POP[per][k]),
                       elofizeto_1000=round(dens, 1), vadlott_telefon_pct=round(100 * ob.get(k, 0) / nd.get(k, 1), 2) if nd.get(k, 0) else None,
                       vart=nd.get(k, 0) * dens / 1000)
    df = pd.DataFrame(rows).T
    O, E = df.talalat.sum(), df.vart.sum()
    city = sum(sub[per]['osszes'].values()) / sum(POP[per].values())
    E0 = df.vadlott.sum() * city
    out[per] = dict(kerulet={k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in r.items()} for k, r in rows.items()},
                    vadlott=int(df.vadlott.sum()), megfigyelt=int(O), vart_kerulettel=round(E, 1), vart_varosi_atlaggal=round(E0, 1),
                    arany_kerulettel=round(O / E, 2), arany_varosi=round(O / E0, 2), varosi_suruseg_1000=round(1000 * city, 1))
    print(per, out[per]['vadlott'], 'O', O, 'E(ker)', round(E, 1), 'O/E', round(O / E, 2), '| E(város)', round(E0, 1), round(O / E0, 2))
    print(df[['vadlott', 'talalat', 'vadlott_telefon_pct', 'elofizeto_1000']].to_string())
json.dump(out, open('out/B021_eredmenyek.json', 'w'), ensure_ascii=False, indent=1)
# érzékenység: keresőkre vetítve (1930-as kerületi keresőarány × nevező), és a cégtételek levonásával (1936: ~8%, 1948: 9,4%)
KAR = {k: R30[k][1] / R30[k][0] for k in ROM}
for per, ceg in (('1930–1944', 0.08), ('1945–1949', 0.094)):
    o = out[per]; E1 = sum(r['vadlott'] * r['elofizeto'] / (r['nep'] * KAR[k]) for k, r in o['kerulet'].items())
    o['vart_keresokre'] = round(E1, 1); o['arany_keresokre'] = round(o['megfigyelt'] / E1, 2)
    o['arany_keresokre_ceg_nelkul'] = round(o['megfigyelt'] / (E1 * (1 - ceg)), 2)
    o['arany_lakosra_ceg_nelkul'] = round(o['megfigyelt'] / (o['vart_kerulettel'] * (1 - ceg)), 2)
    print(per, 'O', o['megfigyelt'], 'E lakos', o['vart_kerulettel'], o['arany_kerulettel'], '| E kereső', o['vart_keresokre'], o['arany_keresokre'], '| cég nélkül', o['arany_lakosra_ceg_nelkul'], o['arany_keresokre_ceg_nelkul'])
json.dump(out, open('out/B021_eredmenyek.json', 'w'), ensure_ascii=False, indent=1)
