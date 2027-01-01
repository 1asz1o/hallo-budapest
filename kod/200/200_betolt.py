# 200 – közös betöltő: tíz idősík tételei mai utcanévvel, kerülettel, finom (21-es) ágazattal
import json, re, collections, pickle
from pyproj import Transformer
D = '/home/claude/work/site/data/'
K = {}; exec(open('/home/claude/w06/069_agazat_1906.py').read().split("T = json.load")[0], K); besorol = K['besorol']
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
GEO = {ev: f'/home/claude/w{str(ev)[2:]}/tetelek_{ev}_geo.json' for ev in [1906,1917,1936,1945,1946,1947,1948,1949,1950]}
EVEK = [1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950]
RK = re.compile(r'^\s*([IVX]+)\s*\.')
out = {}
for ev in EVEK:
    L = []
    if ev == 1929:
        E = json.load(open(D + 'elofizetok_1929.json'))
        U = {f['properties']['id']: f['properties'].get('mai') for f in json.load(open(D + 'utcak_1929.json'))['features']}
        for t in E['tetelek']:
            if t[10] is None or t[10] < 0 or not U.get(t[10]) or not t[8]: continue
            m = RK.match(t[4] or ''); x, y = F(t[0], t[1])
            L.append(dict(u=U[t[10]], x=x, y=y, lon=t[0], lat=t[1], k=m.group(1) if m else None, a=besorol(t[3] or t[2] or '')[0], nev=t[2], id=t[9]))
    else:
        for t in json.load(open(GEO[ev])):
            if t.get('szakasz', 'budapest') != 'budapest' or not t.get('lat') or not t.get('mai_utca') or t.get('geo_pontossag') != 'hazszam': continue
            x, y = F(t['lon'], t['lat'])
            L.append(dict(u=t['mai_utca'], x=x, y=y, lon=t['lon'], lat=t['lat'], k=t.get('kerulet_geo') or t.get('kerulet'), a=besorol(t['teljes_nev'])[0], nev=t.get('nev'), id=t.get('id')))
    out[ev] = L
    c = collections.Counter(d['a'] for d in L); kk = collections.Counter(d['k'] for d in L)
    print(ev, len(L), 'üzleti(0-18):', sum(v for a, v in c.items() if 0 <= a <= 18), 'ker:', dict(sorted(kk.items(), key=lambda z: -z[1])[:16]))
pickle.dump(out, open('/home/claude/work/an200/tetelek.pkl', 'wb'))
