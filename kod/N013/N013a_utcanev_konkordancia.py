# N013a – utcanév-konkordancia: minden rekord utcanevét a honlapi telefonkönyv-táblák stabil utca_id-jére (mai utca) képezi le,
# majd a házkapcsolást (1933-as házjegyzék) is ezen a kulcson újraépíti
import json, re, sys, collections
import pandas as pd, numpy as np
sys.path.insert(0, '/home/claude/N010'); from n010_common import EVEK, nstreet
F = '/mnt/user-data/uploads/AI_BP_TELEFON/'; OUT = '/home/claude/N013/out/'
D = pd.read_pickle('/home/claude/N012/out/N012_rekordok.pkl')
# 1) telefonkönyvi utca_id + házszámpontosság
uid, hp = {}, {}
for y in EVEK:
    S = json.load(open(F + f'08_honlap/hallo-budapest/data/elofizetok_{y}.json')); M = S['mezok']
    i, u, h = M.index('id'), M.index('utca_id'), M.index('hazszampontos')
    for r in S['tetelek']: uid[f'T{y}:{r[i]}'] = r[u]; hp[f'T{y}:{r[i]}'] = r[h]
D['utca_id'] = D.rec_id.map(uid); D['hazszampontos'] = D.rec_id.map(hp)
# 2) névkonkordancia: történeti (normalizált) utcanév → utca_id, a telefonkönyvekből tanulva; csak egyértelmű (≥80%, n≥3) megfeleltetés
T = D[(D.forras == 'telefonkonyv') & (D.utca_id >= 0) & D.utca.notna()]
cnt = T.groupby(['utca', 'utca_id']).size().reset_index(name='n')
tot = cnt.groupby('utca').n.transform('sum'); cnt['sh'] = cnt.n / tot
K = cnt[(cnt.sh >= .8) & (tot >= 3)].set_index('utca').utca_id.to_dict()
# kerülettel pontosított változat a többértelmű nevekre (pl. Fő utca): (ker, név) → utca_id
cnt2 = T.groupby(['ker', 'utca', 'utca_id']).size().reset_index(name='n')
tot2 = cnt2.groupby(['ker', 'utca']).n.transform('sum'); cnt2['sh'] = cnt2.n / tot2
K2 = {(r.ker, r.utca): r.utca_id for r in cnt2[(cnt2.sh >= .8) & (tot2 >= 3)].itertuples()}
def canon(r):
    if r.forras == 'telefonkonyv' and r.utca_id is not None and r.utca_id == r.utca_id and r.utca_id >= 0: return 'U%d' % r.utca_id, 'utca_id'
    if not isinstance(r.utca, str): return None, None
    if r.utca in K: return 'U%d' % K[r.utca], 'nev'
    if (r.ker, r.utca) in K2: return 'U%d' % K2[(r.ker, r.utca)], 'ker+nev'
    return 'N' + r.utca, 'nincs'
cc = [canon(r) for r in D.itertuples()]
D['utca_hist'] = D.utca; D['utca'] = [c[0] for c in cc]; D['utca_mod'] = [c[1] for c in cc]
ST = dict(konkordancia_nevek=len(K), konkordancia_ker_nev=len(K2),
          lefedettseg={f: D[D.forras == f].utca_mod.value_counts(normalize=True).round(3).to_dict() for f in ['telefonkonyv', 'haztulajdon', 'kozjegyzoi']})
# átnevezések, amelyeket a konkordancia összeköt (példák a statisztikához): utca_id-nként hány különböző történeti név
ren = T.groupby('utca_id').utca.nunique(); ST['utca_id_tobb_nevvel'] = int((ren > 1).sum()); ST['utca_id_osszes'] = int(len(ren))
# 3) házkapcsolás a kanonikus kulcson: 1933-as házak (utca_id, házszám) → haz_id
H = pd.read_csv(F + '12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', sep=';', dtype=str)
H = H[H.tetel_tipus != 'hivatkozas'].drop_duplicates('haz_id').copy()
H['uk'] = H.utca.map(nstreet); H['hsz'] = pd.to_numeric(H.hazszam.str.extract(r'(\d+)')[0], errors='coerce')
H['cu'] = [('U%d' % K2[(k, u)]) if (k, u) in K2 else (('U%d' % K[u]) if u in K else None) for k, u in zip(H.kerulet, H.uk)]
c = collections.Counter(zip(H.cu, H.hsz))
HK = {(a, b): h for a, b, h in zip(H.cu, H.hsz, H.haz_id) if a and b == b and c[(a, b)] == 1}
ST['haz_1933_kanonikus_kulccsal'] = round(len(HK) / len(H), 3)
old = D.kapcsolt_haz.copy()
m = (D.forras == 'telefonkonyv') & D.utca.str.startswith('U', na=False) & D.hsz.notna()
new = pd.Series([HK.get((u, float(h))) for u, h in zip(D.loc[m, 'utca'], D.loc[m, 'hsz'])], index=D.index[m])
# régi (N012) kapcsolás a 1930 utáni kerületi kulccsal
sys.path.insert(0, '/home/claude/N012')
oldN = pd.read_pickle('/home/claude/N012/out/N012_rekordok_entitassal.pkl').haz_id
# térbeli tartalék: házszámpontos telefoncím ≤ 30 m-en belüli, azonos házszámú 1933-as ház
from scipy.spatial import cKDTree
Hg = H[H.lat.notna() & H.hsz.notna()].copy(); Hg['x'] = Hg.lon.astype(float) * 75300; Hg['y'] = Hg.lat.astype(float) * 111200
tree = cKDTree(Hg[['x', 'y']].values)
tm = (D.forras == 'telefonkonyv') & (D.hazszampontos == 1) & D.lat.notna() & D.hsz.notna()
q = tree.query_ball_point(np.c_[D.loc[tm, 'lon'].astype(float) * 75300, D.loc[tm, 'lat'].astype(float) * 111200], r=30)
hs_, hid = Hg.hsz.values, Hg.haz_id.values
sp = {}
for ix, cand, h in zip(D.index[tm], q, D.loc[tm, 'hsz'].values):
    c2 = [hid[j] for j in cand if hs_[j] == h]
    if len(set(c2)) == 1: sp[ix] = c2[0]
D['haz_mod'] = None
tel = D.forras == 'telefonkonyv'
D.loc[tel, 'kapcsolt_haz'] = None
for src, ser in [('ter', pd.Series(sp)), ('regi', oldN[tel & oldN.notna()]), ('kanonikus', new.dropna())]:   # a később írt felülírja: kanonikus > régi > térbeli
    D.loc[ser.index, 'kapcsolt_haz'] = ser.values; D.loc[ser.index, 'haz_mod'] = src
ST['telefon_haz_modszer'] = D[tel].haz_mod.value_counts().to_dict()
ST['telefon_haz_kapcsolas_evenkent'] = {int(y): round(float(g.kapcsolt_haz.notna().mean()), 3) for y, g in D[D.forras == 'telefonkonyv'].groupby('ev')}
D.to_pickle(OUT + 'N013_rekordok.pkl')
H[['haz_id', 'cu', 'hsz', 'lat', 'lon']].to_pickle(OUT + 'N013_hazak.pkl')
json.dump(ST, open(OUT + 'N013_stat_konkordancia.json', 'w'), ensure_ascii=False, indent=1, default=int)
print(json.dumps(ST, ensure_ascii=False, indent=1, default=int))
