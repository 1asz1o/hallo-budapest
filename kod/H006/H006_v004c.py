# H006 – a V004 C) szakaszának (500 m-es cellák: telefon-megmaradás 1929→36 vs. tulajdonosváltás 1931→33) újraszámítása
# a telefonkötetek nélkül: a telefonoldali cellaszámokat a V001_cellak_500m.json adja (ugyanaz a számlálás, n ≥ 20 cellák;
# a cella-azonosító a súlypontból visszaszámolható, mert a súlypont a cellán belül van). A tulajdonosi oldal a 174c pályából.
import sys, json, math, csv, collections
import pandas as pd
from scipy.stats import spearmanr
V001, PAL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
cella = lambda lon, lat, m=500: (math.floor(lon * 111320 * math.cos(math.radians(47.5)) / m), math.floor(lat * 110574 / m))
TC = {cella(c['lon'], c['lat']): (c['n'], c['megmaradt']) for c in json.load(open(V001))}
pal = pd.read_csv(PAL, dtype=str, sep=None, engine='python'); pal = pal[(pal.biztos == 'True') & pal.lat.notna()]
HC = collections.defaultdict(lambda: [0, 0])
for lo, la, v in zip(pal.lon.astype(float), pal.lat.astype(float), pal.valt_31_33 == 'True'):
    c = HC[cella(lo, la)]; c[0] += 1; c[1] += v
C = [(TC[c][1] / TC[c][0], HC[c][1] / HC[c][0], TC[c][0], HC[c][0]) for c in TC if TC[c][0] >= 20 and HC.get(c, [0])[0] >= 15]
r, p = spearmanr([x[0] for x in C], [x[1] for x in C])
S = dict(n=len(C), rho_telefon_megmaradas_vs_tulajdonosvaltas_31_33=round(r, 2), p=round(p, 4)); print(S)
with open(OUT + 'V004_cellak_500m.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['tel_megmaradas_29_36', 'tul_valtas_31_33', 'tel_n', 'haz_n'])
    w.writerows([[round(a, 3), round(b, 3), n, m] for a, b, n, m in C])
json.dump(S, open(OUT + 'V004c_stat.json', 'w'), ensure_ascii=False, indent=1)
