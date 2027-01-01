# 203 – DBSCAN-réteg a honlapra: tételenként csoport + besorolás négy sugárral (0 zaj, 1 további folt, 2 legnagyobb folt)
import json, numpy as np, collections, warnings
warnings.filterwarnings('ignore')
from sklearn.cluster import DBSCAN
exec(open('202e_dbscan.py').read().split("OUT = {'csoportok'")[0]); MS = 10
GR = list(CS.keys()); EPS = [100, 150, 200, 300]
pts, stat = [], {}
for gi, g in enumerate(GR):
    L = P[g]; X = np.array([(a, b) for a, b, _, _ in L]); cls = []
    stat[gi] = {}
    for e in EPS:
        lab = DBSCAN(eps=e, min_samples=MS).fit_predict(X); c = collections.Counter(lab[lab >= 0]); big = c.most_common(1)[0][0] if c else None
        cls.append(np.where(lab < 0, 0, np.where(lab == big, 2, 1)))
        stat[gi][e] = dict(k=len(c), zaj=round(float((lab < 0).mean()), 3), nagy=round(c[big] / len(lab), 3) if c else 0)
    for i, (_, _, lo, la) in enumerate(L): pts.append([round(lo, 5), round(la, 5), gi] + [int(cls[j][i]) for j in range(len(EPS))])
json.dump(dict(csoportok=GR, eps=EPS, stat=stat, p=pts), open('/home/claude/work/site/data/dbscan_1929.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(pts), 'pont'); print(json.dumps(stat, ensure_ascii=False)[:400])
