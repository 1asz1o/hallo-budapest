# N004b2 – a bérötöd-lejtő stabilitása kötetpárok között (ágazatonkénti log(LQ5/LQ1)), feltételes helyben maradás
import json, re, unicodedata
import pandas as pd, numpy as np
from scipy.stats import spearmanr
OUT = '/home/claude/N004/'
S = json.load(open(OUT + 'N004b_stat.json'))
PARS = ['1929x1933', '1936x1933', '1936x1942']
R = {}
for lab in ['szemelyes', 'szervezeti']:
    G = {}
    for p in PARS:
        r = S[p]['teljes'][f'berotod_{lab}']
        L = pd.DataFrame(r['lift']); O = pd.DataFrame(r['obs'])
        keep = O.sum(axis=1) >= 60
        G[p] = np.log(L[keep]['Q5'] / L[keep]['Q1'])
    D = pd.DataFrame(G).dropna()
    R[lab] = dict(lejto=D.round(2).to_dict('index'),
                  rho_1929_1936=round(float(spearmanr(D['1929x1933'], D['1936x1933'])[0]), 2),
                  rho_1929_1936_42=round(float(spearmanr(D['1929x1933'], D['1936x1942'])[0]), 2),
                  rho_1936_33_42=round(float(spearmanr(D['1936x1933'], D['1936x1942'])[0]), 2), n_agazat=len(D))
    print(lab, {k: v for k, v in R[lab].items() if k != 'lejto'})
    print(D.round(2).sort_values('1929x1933').to_string())
# feltételes helyben maradás: a 1936-ban is megtalált 1929-es személyes lakók közül hányan ugyanabban a házban
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
def nkey(n):
    n = re.sub(r'^(?:(?:özv|dr|ifj|id|néhai|vitéz)\.?\s+)+', '', str(n or ''), flags=re.I)
    return ' '.join(re.findall(r"[a-z]{2,}", fold(n))[:2])
a = pd.read_csv(OUT + 'N004a_berlok_1929x1933.csv', sep=';', dtype={'haz_id': str})
c = pd.read_csv(OUT + 'N004a_berlok_1936x1933.csv', sep=';', dtype={'haz_id': str})
for d in (a, c): d['k'] = d.nev.map(nkey); d['agazat_nev'] = d.agazat_nev.fillna('')
a = a[~a.szervezet & (a.k.str.count(' ') == 1)]; c = c[~c.szervezet & (c.k.str.count(' ') == 1)]
# csak városban egyedi névkulcsok mindkét évben (a gyakori nevek hamis egyezése ellen)
ua = a.k.value_counts(); uc = c.k.value_counts()
a = a[a.k.map(ua) == 1]; c = c[c.k.map(uc) == 1]
cm = c.set_index('k')
a = a[a.k.isin(cm.index)].copy()
a['haz36'] = a.k.map(cm.haz_id); a['marad'] = a.haz_id == a.haz36
HAT = S['berotod_hatarok_1933']
a['otod'] = pd.cut(a.ber, [-1] + HAT + [1e12], labels=['Q1', 'Q2', 'Q3', 'Q4', 'Q5']).astype(str)
lat = a.k.map(cm.lat); lon = a.k.map(cm.lon)
m = dict(n_megtalalt=len(a), helyben=round(float(a.marad.mean()), 3),
         otod=a[a.ber > 0].groupby('otod').marad.agg(['mean', 'size']).round(3).to_dict('index'),
         agazat=a[a.agazat_nev != ''].groupby('agazat_nev').marad.agg(['mean', 'size']).query('size>=80').round(3).sort_values('mean').to_dict('index'),
         tipus=a.groupby('tip').marad.agg(['mean', 'size']).query('size>=80').round(3).to_dict('index'))
print(json.dumps(m, ensure_ascii=False, indent=1))
# költözők iránya: régi és új ház bérötöde
mv = a[~a.marad & a.haz36.notna()].copy()
c33 = c.set_index('haz_id').ber.groupby(level=0).first()
mv['ber36'] = mv.haz36.map(c33)
mv = mv[(mv.ber > 0) & (mv.ber36 > 0)]
mv['o36'] = pd.cut(mv.ber36, [-1] + HAT + [1e12], labels=['Q1', 'Q2', 'Q3', 'Q4', 'Q5']).astype(str)
X = pd.crosstab(mv.otod, mv.o36)
m['koltozok_n'] = len(mv); m['koltozok_atmenet'] = X.to_dict('index')
up = (mv.o36 > mv.otod).mean(); dn = (mv.o36 < mv.otod).mean()
m['koltozok_fel_le'] = dict(feljebb=round(float(up), 3), lejjebb=round(float(dn), 3), azonos=round(float(1 - up - dn), 3))
PROF = ['Egészségügy', 'Jog, közigazgatás, hatóság']
for lab, sub in [('szakmai', mv[mv.agazat_nev.isin(PROF)]), ('tobbi', mv[~mv.agazat_nev.isin(PROF)])]:
    m[f'koltozok_fel_le_{lab}'] = dict(n=len(sub), feljebb=round(float((sub.o36 > sub.otod).mean()), 3), lejjebb=round(float((sub.o36 < sub.otod).mean()), 3))
print({k: v for k, v in m.items() if k.startswith('koltozok_fel') or k == 'koltozok_n'})
json.dump(dict(lejto=R, maradas=m), open(OUT + 'N004b2_stat.json', 'w'), ensure_ascii=False, indent=1)
