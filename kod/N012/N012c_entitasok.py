# N012c – ellenőrzés, cég- és ház-entitások, egységes élhalmaz
import re, json, sys, collections, unicodedata
import numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/N010'); from n010_common import num_eq, SUFFIX, fold, nstreet
from rapidfuzz import fuzz
OUT = '/home/claude/N012/out/'; F = '/mnt/user-data/uploads/AI_BP_TELEFON/'
D = pd.read_pickle(OUT + 'N012_rekordok.pkl')
P = pd.read_pickle(OUT + 'N012_szemely_rekordok.pkl')
C = pd.read_pickle(OUT + 'N012_parok.pkl')
ST = json.load(open(OUT + 'N012_stat_kapcsolas.json'))
sid = P.szemely_id.to_dict()
# ---------- 1. ellenőrzés: telefonszám-folytonosság mint független arany-sztenderd ----------
T = P[(P.forras == 'telefonkonyv') & P.tel.notna()]
V = {}
pos = same = 0; pos_moved = same_moved = 0
for (y1, y2), k in SUFFIX.items():
    a = T[T.ev == y1]; b = T[T.ev == y2]
    bb = b.groupby('nkey')
    for i, r in a.iterrows():
        if r.nkey not in bb.groups: continue
        for j in bb.groups[r.nkey]:
            if num_eq(r.tel, T.at[j, 'tel'], k):
                moved = not (r.utca == T.at[j, 'utca'] and r.hsz == T.at[j, 'hsz'])
                ok = sid[i] == sid[j]
                pos += 1; same += ok
                if moved: pos_moved += 1; same_moved += ok
V['arany_parok'] = pos; V['visszahivas'] = round(same / pos, 4)
V['arany_parok_koltozott'] = pos_moved; V['visszahivas_koltozott'] = round(same_moved / max(pos_moved, 1), 4)
# negatív próba: N010 vonalátvétel (más személy vette át ugyanazt a vonalat) → nem lehet egy entitás
U = pd.read_csv('/home/claude/N010/out/N010_utodlasok_BELSO.csv', sep=';', dtype=str)
rid = dict(zip(D.rec_id, D.index))
def tidx(x):
    return rid.get('T' + x[:4] + ':' + x)
neg = negbad = 0
for r in U[U.tipus.isin(['vonalatvetel_szemely', 'ozvegyi'])].itertuples():
    ia, ib = tidx(r.id_a), tidx(r.id_b)
    if ia in sid and ib in sid:
        neg += 1; negbad += sid[ia] == sid[ib]
V['negativ_parok'] = neg; V['hamis_egyesites_negativon'] = negbad
# EM-sávok közti mintavétel kézi ellenőrzéshez (0,50–0,75)
mid = C[(C.p >= .5) & (C.p < .75)].sample(300, random_state=12)
mid = mid.assign(nev_a=D.loc[mid.a, 'nev'].values, nev_b=D.loc[mid.b, 'nev'].values,
                 forras_a=D.loc[mid.a, 'forras'].values + ' ' + D.loc[mid.a, 'ev'].astype(str).values,
                 forras_b=D.loc[mid.b, 'forras'].values + ' ' + D.loc[mid.b, 'ev'].astype(str).values,
                 cim_a=(D.loc[mid.a, 'ker'].astype(str) + ' ' + D.loc[mid.a, 'utca'].astype(str) + ' ' + D.loc[mid.a, 'hsz'].astype(str)).values,
                 cim_b=(D.loc[mid.b, 'ker'].astype(str) + ' ' + D.loc[mid.b, 'utca'].astype(str) + ' ' + D.loc[mid.b, 'hsz'].astype(str)).values,
                 dontes='')
mid[['p', 'nev_a', 'forras_a', 'cim_a', 'nev_b', 'forras_b', 'cim_b', 'dontes']].to_csv(OUT + 'N012_kezi_ellenorzes_minta_BELSO.csv', sep=';', index=False)
ST['ellenorzes'] = V; print(V)
# ---------- 2. házak (1933-as házjegyzék a gerinc) ----------
H = pd.read_csv(F + '12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', sep=';', dtype=str)
H = H[H.tetel_tipus != 'hivatkozas'].drop_duplicates('haz_id')
H['hsz_n'] = pd.to_numeric(H.hazszam.str.extract(r'(\d+)')[0], errors='coerce')
H['uk'] = H.utca.map(nstreet)
hk = {(r.kerulet, r.uk, r.hsz_n): r.haz_id for r in H.itertuples() if pd.notna(r.hsz_n)}
cnt = collections.Counter((r.uk, r.hsz_n) for r in H.itertuples() if pd.notna(r.hsz_n))
hk2 = {(r.uk, r.hsz_n): r.haz_id for r in H.itertuples() if pd.notna(r.hsz_n) and cnt[(r.uk, r.hsz_n)] == 1}
def haz(r):
    if isinstance(r.kapcsolt_haz, str) and r.kapcsolt_haz.startswith('H1933'): return r.kapcsolt_haz
    if r.forras != 'telefonkonyv' or not isinstance(r.utca, str) or pd.isna(r.hsz): return None
    k = (r.ker, r.utca, float(r.hsz))
    if r.ev >= 1930 and k in hk: return hk[k]
    return hk2.get((r.utca, float(r.hsz)))          # 1930 előtt (régi kerületbeosztás) csak a városszinten egyértelmű utca+házszám
D['haz_id'] = [haz(r) for r in D.itertuples()]
ST['haz'] = dict(haz_1933=int(len(H)), **{f'kapcsolt_{f}': round(float(D[D.forras == f].haz_id.notna().mean()), 3) for f in ['telefonkonyv', 'haztulajdon']},
                 telefonkonyv_evenkent={int(y): round(float(g.haz_id.notna().mean()), 3) for y, g in D[D.forras == 'telefonkonyv'].groupby('ev')})
# ---------- 3. cégek (H001 egységes cégazonosító a gerinc) ----------
M = pd.read_csv('/home/claude/N006/in/H001_kj_cegnev_megfeleltetes.csv', dtype=str)
ck = dict(zip(M.ceg_kulcs, M.egyseges_id))
E1 = pd.read_csv('/home/claude/N006/in/H001_kj_cegek_egyseges.csv', dtype=str)
def cnorm(s):
    s = fold(re.sub(r'\(.*?\)', ' ', str(s or '')))
    s = re.sub(r'\b(r\s*-?\s*t|rt|reszvenytarsasag|kft|korlatolt felelossegu tarsasag|bt|es tsa|es tarsa|tarsa|cegtul.*)$', ' ', s)
    return re.sub(r'[^a-z0-9]', '', s)
nm = collections.defaultdict(set)
for r in E1.itertuples():
    for v in [r.egyseges_nev] + [x.split(' (')[0] for x in str(r.nevalakok).split(' | ')]:
        k = cnorm(v)
        if len(k) >= 8: nm[k].add(r.egyseges_id)
nm = {k: next(iter(v)) for k, v in nm.items() if len(v) == 1}
def ceg(r):
    if r.forras == 'kozjegyzoi': return ck.get(r.ceg_kulcs)
    if not r.szervezet: return None
    n = re.split(r'[,;]', str(r.nev))[0]
    return nm.get(cnorm(n))
D['ceg_id'] = [ceg(r) for r in D.itertuples()]
org = D[D.szervezet & D.forras.ne('kozjegyzoi')]
ST['ceg'] = dict(h001_cegek=int(len(E1)), kozjegyzoi_rekord_cegkapcsolat=round(float(D[D.forras == 'kozjegyzoi'].ceg_id.notna().mean()), 3),
                 szervezeti_rekord_telefonkonyv=int((org.forras == 'telefonkonyv').sum()), azonositott_telefonkonyv=int(org[org.forras == 'telefonkonyv'].ceg_id.notna().sum()),
                 szervezeti_rekord_haztulajdon=int((org.forras == 'haztulajdon').sum()), azonositott_haztulajdon=int(org[org.forras == 'haztulajdon'].ceg_id.notna().sum()),
                 kulonbozo_ceg_telefonkonyvben=int(org[org.forras == 'telefonkonyv'].ceg_id.nunique()))
# szervezeti entitás: H001-cég, különben normalizált névkulcs (O-)
D['entitas'] = D.index.map(sid)
o = D.szervezet & D.entitas.isna()
D.loc[o, 'entitas'] = [('C' + c) if isinstance(c, str) else ('O:' + cnorm(re.split(r'[,;]', str(n))[0])[:40]) for c, n in zip(D.loc[o, 'ceg_id'], D.loc[o, 'nev'])]
D.loc[D.entitas.isna(), 'entitas'] = 'R:' + D.loc[D.entitas.isna(), 'rec_id']    # egy-szavas / értelmezhetetlen nevek: önálló rekord-entitás
# ---------- 4. élek ----------
EL = []
for r in D.itertuples():
    if isinstance(r.haz_id, str):
        rel = 'telefon_cim' if r.forras == 'telefonkonyv' else ('birtokol' if r.forras == 'haztulajdon' else None)
        if rel: EL.append((r.entitas, r.haz_id, rel, r.ev, r.forras))
    if r.forras == 'kozjegyzoi' and isinstance(r.ceg_id, str) and not r.szervezet:
        EL.append((r.entitas, 'C' + r.ceg_id, r.szerep if isinstance(r.szerep, str) else 'jegyez', r.ev, r.forras))
for f, rel in [('/home/claude/N010/out/N010_kozos_vonal_elek.csv', None), ('/home/claude/N010/out/N010_utodlasok_BELSO.csv', None)]:
    X = pd.read_csv(f, sep=None, engine='python', dtype=str)
    for r in X.itertuples():
        ia, ib = tidx(r.id_a), tidx(r.id_b)
        if ia is None or ib is None: continue
        ea, eb = D.at[ia, 'entitas'], D.at[ib, 'entitas']
        if ea != eb: EL.append((ea, eb, 'kozos_vonal' if r.tipus == 'kozos_vonal' else 'utodlas:' + r.tipus, int(D.at[ia, 'ev']), 'telefonkonyv'))
EL = pd.DataFrame(EL, columns=['forras_entitas', 'cel_entitas', 'kapcsolat', 'ev', 'adatforras'])
EL.to_csv(OUT + 'N012_elek_BELSO.csv', sep=';', index=False)
# csomópontok
def tip(e): return 'haz' if e.startswith('H1933') else ('ceg' if e.startswith('CKJC') else ('szervezet' if e.startswith('O:') else ('szemely' if e.startswith('S') else 'egyeb')))
g = D.groupby('entitas')
N = pd.DataFrame({'rekordok': g.size(), 'forrasok': g.forras.apply(lambda s: '+'.join(sorted(set(s)))), 'elso_ev': g.ev.min(), 'utolso_ev': g.ev.max(),
                  'nev': g.nev.agg(lambda s: s.value_counts().index[0])})
N['tipus'] = [tip(e) for e in N.index]
HN = H.set_index('haz_id')[['kerulet', 'utca', 'hazszam', 'lat', 'lon']]
N = pd.concat([N, pd.DataFrame({'tipus': 'haz', 'nev': HN.kerulet + ' ' + HN.utca + ' ' + HN.hazszam.fillna(''), 'lat': HN.lat, 'lon': HN.lon})])
N.index.name = 'entitas'; N.to_csv(OUT + 'N012_csomopontok_BELSO.csv', sep=';')
D[['rec_id', 'forras', 'ev', 'entitas', 'haz_id', 'ceg_id']].to_csv(OUT + 'N012_rekord_entitas_BELSO.csv', sep=';', index=False)
ST['csomopontok'] = N.tipus.value_counts().to_dict()
ST['elek'] = EL.kapcsolat.str.split(':').str[0].value_counts().to_dict()
ST['elek_reszletes'] = EL.kapcsolat.value_counts().to_dict()
# összefüggőség
import igraph as ig
Gg = ig.Graph.TupleList(EL[['forras_entitas', 'cel_entitas']].itertuples(index=False), directed=False)
cc = Gg.connected_components(); sz = sorted(cc.sizes(), reverse=True)
ST['graf'] = dict(csucs=Gg.vcount(), el=Gg.ecount(), komponens=len(sz), legnagyobb=sz[0], legnagyobb_arany=round(sz[0] / Gg.vcount(), 3), masodik=sz[1])
# több forrásban is megjelenő személyek: mit ad hozzá az összekapcsolás
S = N[N.tipus == 'szemely']
ST['szemely_tobbforrasu'] = int(S.forrasok.str.contains(r'\+').sum())
ST['szemely_tel_es_haztulaj'] = int(S.forrasok.str.contains('haztulajdon').__and__(S.forrasok.str.contains('telefonkonyv')).sum())
ST['szemely_tel_es_kozjegyzo'] = int(S.forrasok.str.contains('kozjegyzoi').__and__(S.forrasok.str.contains('telefonkonyv')).sum())
D.to_pickle(OUT + 'N012_rekordok_entitassal.pkl')
json.dump(ST, open(OUT + 'N012_stat.json', 'w'), ensure_ascii=False, indent=1, default=int)
print(json.dumps({k: v for k, v in ST.items() if k not in ('em',)}, ensure_ascii=False, indent=1, default=int))
