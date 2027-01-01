# N004b – tulajdonos–lakó keveredés (049/051 A) három kötetpárra, azonos eljárással; házszintű panel 1929→1936 (1933-as házak)
import json, re, unicodedata
import pandas as pd, numpy as np
OUT = '/home/claude/N004/'
rng = np.random.default_rng(4)
NPERM = 1000
PARS = ['1929x1933', '1936x1933', '1936x1942']
B = {p: pd.read_csv(OUT + f'N004a_berlok_{p}.csv', sep=';', dtype={'haz_id': str}) for p in PARS}
for p in PARS:
    b = B[p]; b['agazat_nev'] = b.agazat_nev.fillna(''); b['ag_szak'] = b.ag_szak.fillna('')

def perm(df, rowcol, colcol='agazat_nev', grp='hker'):
    obs = pd.crosstab(df[rowcol], df[colcol]); sims = []
    groups = [idx for _, idx in df.groupby(grp).groups.items()]
    vals = df[colcol].values
    for _ in range(NPERM):
        sh = vals.copy()
        for idx in groups:
            ii = df.index.get_indexer(idx); sh[ii] = rng.permutation(vals[ii])
        sims.append(pd.crosstab(df[rowcol].values, sh).reindex(index=obs.index, columns=obs.columns).fillna(0).values)
    S = np.array(sims); mu = S.mean(0); sd = S.std(0); sd[sd == 0] = 1
    L = pd.DataFrame(obs.values / np.where(mu == 0, np.nan, mu), index=obs.index, columns=obs.columns)
    Z = pd.DataFrame((obs.values - mu) / sd, index=obs.index, columns=obs.columns)
    return obs, L, Z

def shannon(s):
    p = s.value_counts(normalize=True); return float(-(p * np.log(p)).sum())

ST = {}
# rögzített bérötöd-határok a 1933-as házakra: az 1929-es bérlők szerint (így 1929 és 1936 ugyanazokra a házkategóriákra vonatkozik)
b29 = B['1929x1933']; b29 = b29[(b29.ber > 0) & (b29.agazat_nev != '')]
HAT33 = [float(b29.ber.quantile(q)) for q in (0.2, 0.4, 0.6, 0.8)]
b42 = B['1936x1942']; b42 = b42[(b42.ber > 0) & (b42.agazat_nev != '')]
HAT42 = [float(b42.ber.quantile(q)) for q in (0.2, 0.4, 0.6, 0.8)]
def otod(ber, hat): return pd.cut(ber, [-1] + hat + [1e12], labels=['Q1', 'Q2', 'Q3', 'Q4', 'Q5'])

for p in PARS:
    b = B[p]; r = {}
    for variant, col in [('teljes', 'agazat_nev'), ('csak_szaknevsor', 'ag_szak')]:
        d = b[b[col] != ''].copy(); d['agazat_nev'] = d[col]
        # (a) tulajdonostípus × lakó ágazata
        obs, L, Z = perm(d, 'tip')
        sig = [dict(tulajdonos=t, agazat=a, n=int(obs.loc[t, a]), lift=round(L.loc[t, a], 2), z=round(Z.loc[t, a], 1))
               for t in obs.index for a in obs.columns if abs(Z.loc[t, a]) >= 3 and obs.loc[t, a] >= 10]
        rv = dict(n=len(d), tipus_szignifikans=sorted(sig, key=lambda x: -abs(x['z'])))
        # (b) bérötöd × ágazat, személyes és szervezeti előfizetők külön
        hat = HAT42 if p.endswith('1942') else HAT33
        for lab, sub in [('szemelyes', d[~d.szervezet]), ('szervezeti', d[d.szervezet])]:
            s = sub[sub.ber > 0].copy(); s['otod'] = otod(s.ber, hat).astype(str)
            obs, L, Z = perm(s, 'agazat_nev', colcol='otod')
            rv[f'berotod_{lab}'] = dict(n=len(s), otod_n=s.otod.value_counts().sort_index().to_dict(), lift=L.round(2).to_dict(), z=Z.round(1).to_dict(), obs=obs.to_dict())
        # (c) sokféleség tulajdonostípus szerint
        hd = d.groupby('haz_id').agg(n=('agazat_nev', 'size'), H=('agazat_nev', shannon), tip=('tip', 'first'))
        rv['sokfeleseg_n4'] = hd[hd.n >= 4].groupby('tip').H.mean().round(2).to_dict()
        rv['sokfeleseg_haz_n4'] = hd[hd.n >= 4].groupby('tip').size().to_dict()
        r[variant] = rv
    ST[p] = r
    print(p, r['teljes']['n'], r['teljes']['berotod_szemelyes']['n'])
ST['berotod_hatarok_1933'] = HAT33; ST['berotod_hatarok_1942'] = HAT42

# ---------- házszintű panel 1929 -> 1936 ugyanazokon az 1933-as házakon ----------
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
def nkey(n):
    n = re.sub(r'^(?:(?:özv|dr|ifj|id|néhai|vitéz)\.?\s+)+', '', str(n or ''), flags=re.I)
    w = re.findall(r"[a-z]{2,}", fold(n))
    return ' '.join(w[:2])
a, c = B['1929x1933'].copy(), B['1936x1933'].copy()
a['k'] = a.nev.map(nkey); c['k'] = c.nev.map(nkey)
PROF = ['Egészségügy', 'Jog, közigazgatás, hatóság']
IPAR = ['Gép-, vas- és fémipar', 'Fa- és bútoripar', 'Közlekedés, jármű, szállítás', 'Építőipar, építőanyag']
def hstat(df):
    d = df[~df.szervezet]
    g = d.groupby('haz_id')
    return pd.DataFrame(dict(n=g.size(), prof=g.agazat_nev.apply(lambda s: s.isin(PROF).sum()), ipar=g.agazat_nev.apply(lambda s: s.isin(IPAR).sum()),
                             ag=g.agazat_nev.apply(lambda s: (s != '').sum()), ber=g.ber.first(), tip=g.tip.first(), ker=g.hker.first()))
h29, h36 = hstat(a), hstat(c)
P = h29.join(h36, lsuffix='29', rsuffix='36', how='inner')
P = P[(P.ag29 >= 3) & (P.ag36 >= 3) & (P.ber29 > 0)]
P['otod'] = otod(P.ber29, HAT33).astype(str)
P['prof29'] = P.prof29 / P.ag29; P['prof36'] = P.prof36 / P.ag36
P['ipar29'] = P.ipar29 / P.ag29; P['ipar36'] = P.ipar36 / P.ag36
panel = P.groupby('otod').agg(haz=('n29', 'size'), prof29=('prof29', 'mean'), prof36=('prof36', 'mean'), ipar29=('ipar29', 'mean'), ipar36=('ipar36', 'mean')).round(3)
ST['panel_haz'] = len(P); ST['panel_otod'] = panel.to_dict('index')
# lakók megmaradása ugyanabban a házban (személyes előfizetők, kéttagú névkulcs)
ka = a[~a.szervezet & (a.k.str.count(' ') == 1)]; kc = c[~c.szervezet & (c.k.str.count(' ') == 1)]
sa = set(zip(ka.haz_id, ka.k)); sc = set(zip(kc.haz_id, kc.k))
ka = ka.assign(marad=[(h, k) in sc for h, k in zip(ka.haz_id, ka.k)])
ka['otod'] = otod(ka.ber, HAT33).astype(str)
allk36 = set(kc.k)
ka['varosban'] = ka.k.isin(allk36)
ST['megmaradas_hazban'] = dict(n=len(ka), arany=round(float(ka.marad.mean()), 3),
                               otod=ka[ka.ber > 0].groupby('otod').marad.mean().round(3).to_dict(),
                               agazat=ka[ka.agazat_nev != ''].groupby('agazat_nev').marad.agg(['mean', 'size']).query('size>=150')['mean'].round(3).sort_values().to_dict(),
                               tipus=ka.groupby('tip').marad.agg(['mean', 'size']).query('size>=150')['mean'].round(3).to_dict(),
                               varosban_meg_megvan=round(float(ka.varosban.mean()), 3))
# a házak "lecsúszása": szakmai arány változása vs bérjövedelem-változás 1933→1942 (177b)
BJ = pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/177b_berjovedelem_1917_1933_1942.csv', sep=';', dtype={'haz1933': str})
BJ = BJ.dropna(subset=['haz1933']).set_index('haz1933')
P2 = P.join(BJ[['p1933', 'p1942']], how='inner').dropna(subset=['p1933', 'p1942'])
P2 = P2[(P2.p1933 > 0) & (P2.p1942 > 0)]
P2['dprof'] = P2.prof36 - P2.prof29; P2['dber'] = np.log(P2.p1942 / P2.p1933)
from scipy.stats import spearmanr
rho, pv = spearmanr(P2.dprof, P2.dber)
ST['lecsuszas_kapcsolat'] = dict(n=len(P2), spearman=round(float(rho), 3), p=round(float(pv), 4))
json.dump(ST, open(OUT + 'N004b_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
P.to_csv(OUT + 'N004b_panel_hazak.csv', sep=';')
print(json.dumps({k: ST[k] for k in ['panel_haz', 'panel_otod', 'megmaradas_hazban', 'lecsuszas_kapcsolat', 'berotod_hatarok_1933', 'berotod_hatarok_1942']}, ensure_ascii=False, indent=1))
