# N015c – Budapest Időgép-találatok a maradék utcanevekre: a korabeli névhez tartozó pont(ok) a tétel korabeli kerületében →
# a pont körüli mai OSM-címpontok közül az az utca, amelyen a csoport házszámai megvannak (mai utca + házszámpont); ha ez nem dönthető el, utcaszintű Időgép-pont.
import pandas as pd, numpy as np, re, json, collections, unicodedata, sys
from rapidfuzz import fuzz
from shapely.geometry import shape, Point
from scipy.spatial import cKDTree
sys.path.insert(0, '/home/claude/N015')
A = pd.read_pickle('out_b.pkl')
RES = json.load(open('idogep_valaszok.json'))
QS = json.load(open('idogep_kerdesek.json'))
G = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'
def fold(s): return unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode()
def nk(s): return re.sub(r'[^a-z]', '', fold(s).replace('cz', 'c').replace('utcza', 'utca'))
POLY = {}
for y in [1906, 1917, 1929, 1936, 1948, 1949, 1950]:
    for f in json.load(open(G + f'kerulethatarok/keruletek_{y}.json'))['features']:
        POLY[(y, f['properties']['kerulet'])] = shape(f['geometry']).buffer(0.003)       # ~250 m tűrés a határon
def py(ev): return {1945: 1936, 1946: 1936, 1947: 1936}.get(ev, ev if ev in (1906, 1917, 1929, 1936, 1948, 1949, 1950) else 1936)
P = pd.read_csv(G + 'osm/budapest_cimpontok.tsv', sep='\t', dtype=str, usecols=['@lat', '@lon', 'addr:street', 'addr:housenumber'])
P['hn'] = pd.to_numeric(P['addr:housenumber'].str.extract(r'^(\d+)')[0], errors='coerce'); P = P.dropna(subset=['addr:street', 'hn'])
P['lat'] = P['@lat'].astype(float); P['lon'] = P['@lon'].astype(float); P['hn'] = P.hn.astype(int)
XY = np.c_[P.lon.values * 75300, P.lat.values * 111200]; TR = cKDTree(XY)
HN = P.groupby('addr:street').hn.apply(set); PT = {(u, h): (la, lo) for u, h, la, lo in zip(P['addr:street'], P.hn, P.lat, P.lon)}
# a lekérdezés → csoport megfeleltetés (ugyanaz a normalizálás, mint a kérdéslista készítésekor)
R = pd.read_csv('N015_maradek_utcak_b.csv', sep=';'); R = R[~R.g2.str.contains(r'\|nan#')]
def q(a):
    a = str(a).strip(' .,'); a = re.sub(r'^[A-ZÍ]{1,4}[\.\s]+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', a)
    for p, s in [(r'-?\s*utcz?a$', ' utca'), (r'-u$', ' utca'), (r'-út$', ' út'), (r'-útja$', ' útja'), (r'-tér$', ' tér'), (r'-tere$', ' tere'), (r'-körút$', ' körút'), (r'-krt$', ' körút'),
                 (r'-fasor$', ' fasor'), (r'-sor$', ' sor'), (r'-rkp$', ' rakpart'), (r'-rakpart$', ' rakpart'), (r'-köz$', ' köz')]: a = re.sub(p, s, a)
    return a.replace('-', ' ').strip()
R['q'] = R.alak.map(q)
GQ = dict(zip(R.g2, R.q))
out = {}; stat = collections.Counter(); LOG = []
un = A[A.mai.isna() & A.g2.isin(GQ)]
for g, s in un.groupby('g2'):
    qq = GQ[g]; hits = RES.get(qq)
    if not hits:                                                     # OCR-változat: a legközelebbi lekérdezett névhez
        from rapidfuzz import process as _p
        b = _p.extractOne(nk(qq), {k: nk(k) for k in RES}, scorer=fuzz.ratio)
        if b and b[1] >= 88: qq = b[2]; hits = RES[qq]
    if not hits or hits == 'ERR': stat['nincs_talalat'] += 1; continue
    hits = [h for h in hits if fuzz.ratio(nk(h[1]), nk(qq)) >= 85]
    if not hits: stat['nincs_nevegyezes'] += 1; continue
    ker = g.split('|')[0]; ev = int(s.ev.mode().iloc[0])
    if ker:
        pol = POLY.get((py(ev), ker)) or POLY.get((1950, ker))
        hits = [h for h in hits if pol is None or pol.contains(Point(h[2], h[3]))]
    if not hits: stat['kerulet_kivul'] += 1; continue
    pts = np.array([[h[2], h[3]] for h in hits])
    if len(pts) > 1 and (np.ptp(pts[:, 0]) * 75300 > 2500 or np.ptp(pts[:, 1]) * 111200 > 2500):
        stat['tobb_azonos_nevu_hely'] += 1; continue                       # kerület nélkül több, egymástól távoli azonos nevű utca
    hs = set(s.h.dropna().astype(int))
    # mai utca: az Időgép-pontok 200 m-es körzetében lévő OSM-címpontok utcái, a csoport házszámainak lefedése szerint
    near = set()
    for x, y in pts: near |= set(TR.query_ball_point([x * 75300, y * 111200], r=200))
    cand = collections.Counter(P['addr:street'].values[list(near)]) if near else collections.Counter()
    best = None
    if hs:
        def dmin(u):            # az Időgép-pont távolsága a jelölt utca legközelebbi mai címpontjától (m)
            q_ = P[P['addr:street'] == u]; xy = np.c_[q_.lon.values * 75300, q_.lat.values * 111200]
            return min(np.hypot(xy[:, 0] - x * 75300, xy[:, 1] - y * 111200).min() for x, y in pts)
        sc = sorted(((len(hs & HN[u]) / len(hs), n, u) for u, n in cand.items()), reverse=True)
        if sc and sc[0][0] >= .8 and len(hs) >= 3 and (len(sc) == 1 or sc[1][0] < sc[0][0] - .3) and ker and dmin(sc[0][2]) <= 60: best = sc[0][2]
    if best:
        out[g] = ('mai', best); stat['mai_utca'] += 1
    else:
        out[g] = ('pont', float(pts[:, 1].mean()), float(pts[:, 0].mean())); stat['csak_utcapont'] += 1
    LOG.append(dict(csoport=g, kerdes=qq, idogep_evek=','.join(sorted({str(h[0]) for h in hits})), talalat=len(hits), mai_utca=best or '', tetel=len(s)))
print(dict(stat))
for g, v in out.items():
    m = A.mai.isna() & (A.g2 == g)
    if v[0] == 'mai':
        A.loc[m, 'mai'] = v[1]; A.loc[m, 'mod'] = 'n015_idogep_mai'
        for i in A.index[m]:
            h = A.at[i, 'h']; mai = v[1]
            if h == h and (mai, int(h)) in PT: la, lo = PT[(mai, int(h))]; p = 'hazszam'
            else:
                c = [x for x in HN[mai] if h == h and x % 2 == int(h) % 2] or list(HN[mai]); b = min(c, key=lambda x: abs(x - (int(h) if h == h else 0)))
                la, lo = PT[(mai, b)]; p = 'hazszam_kozeli'
            A.at[i, 'lat_uj'], A.at[i, 'lon_uj'], A.at[i, 'pont_uj'], A.at[i, 'pont_vegso'] = la, lo, p, p
    else:
        A.loc[m, 'mod'] = 'n015_idogep_pont'; A.loc[m, 'lat_uj'] = v[1]; A.loc[m, 'lon_uj'] = v[2]; A.loc[m, 'pont_uj'] = 'utca_idogep'; A.loc[m, 'pont_vegso'] = 'utca_idogep'
pd.DataFrame(LOG).sort_values('tetel', ascending=False).to_csv('N015_idogep_feloldasok.csv', sep=';', index=False)
A.to_pickle('out_c.pkl')
r = A.groupby('ev').apply(lambda g: pd.Series(dict(budapest=len(g), lok=round(100 * (~g.pont_vegso.isin(['nincs', 'nincs_osm'])).mean(), 1), hazszam=round(100 * (g.pont_vegso == 'hazszam').mean(), 1))))
print(r.to_string()); print('maradék', int(A.pont_vegso.isin(['nincs', 'nincs_osm']).sum()))
