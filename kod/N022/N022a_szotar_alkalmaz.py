# N022a – az utcanév-átnézés (N020, 417 csoport) és az N019 automatikus döntései (2743 csoport) beépítése:
# minden érintett címrekord kap egy javított, egységes utcanevet (N021), és a telefonkönyvi tételeket újra helymeghatározzuk
# a javított utca már feloldott (mai névvel bíró) testvértételei alapján. Új tábla készül; az eredetiek érintetlenek.
import pandas as pd, numpy as np, json, sys, collections
sys.path.insert(0, '/home/claude/N017'); sys.path.insert(0, '/home/claude/N021')
from kulcs import kulcs as K17
from N021_egysegesit import bont, egysegesit
L = pd.read_pickle('/home/claude/N017/leltar.pkl')
A = pd.read_pickle('/home/claude/N016/out_a.pkl')
C = pd.read_pickle('/home/claude/N021/N021_csoport_dontes.pkl')
S = pd.DataFrame(json.load(open('/home/claude/N020/app/sorok.json')))
D = pd.read_csv('dontesek.tsv', sep='\t', dtype=str).fillna('')
X = S[['id', 'k', 'kor', 'a']].merge(D, on='id')
# csoport → (egységes cél alak, cél kulcs, forrás)
cel = {}
for r in C[C.dontes == 'automatikus'].itertuples():
    cel[(r.ker, r.kor, r.alak)] = dict(alak=None, kt=r.cel, mod='N019_auto')
for r in X.itertuples():
    if r.dontes in ('NEMUTCA', 'OLV', '?'): cel[(r.k, r.kor, r.a)] = dict(alak=None, kt=None, mod='N020_' + r.dontes); continue
    cel[(r.k, r.kor, r.a)] = dict(alak=egysegesit(r.alak), kt=K17(r.alak), mod='N020_' + r.dontes)
# a cél kulcs egységes megjelenítési alakja: a törzs leggyakoribb alakja (N019), kézi döntésnél a beírt alak
T = pd.read_pickle('/home/claude/N021/N021_torzs.pkl')
T = T[T.alak_jelleg.fillna('') != '']   # megjelenítési alaknak csak felismert jellegű (ép) alakot választunk
torzs_alak = T.sort_values('tetel', ascending=False).drop_duplicates(['ker', 'kor', 'kt']).set_index(['ker', 'kor', 'kt']).alak_egyseges.to_dict()
torzs_alak_kor = T.sort_values('tetel', ascending=False).drop_duplicates(['kor', 'kt']).set_index(['kor', 'kt']).alak_egyseges.to_dict()
L['gkulcs'] = list(zip(L.ker, L.kor, L.alak))
m = L.gkulcs.map(lambda g: g in cel)
J = L[m].copy()
J['mod'] = J.gkulcs.map(lambda g: cel[g]['mod']); J['cel_kt'] = J.gkulcs.map(lambda g: cel[g]['kt'])
J['cel_alak'] = [cel[g]['alak'] or (torzs_alak.get((g[0], g[1], kt)) or torzs_alak_kor.get((g[1], kt)) if kt else None) for g, kt in zip(J.gkulcs, J.cel_kt)]
J['cel_alak'] = J.cel_alak.where(J.cel_alak.notna() | J.cel_kt.isna(), J.alak.map(egysegesit))   # ép megjelenítési alak híján a nyers alak egységesítve
b = J.cel_alak.map(lambda s: bont(s) if isinstance(s, str) else (None, None, None))
J['utca_egyseges'] = b.map(lambda t: t[0]); J['utca_nev'] = b.map(lambda t: t[1]); J['utca_jelleg'] = b.map(lambda t: t[2])
print(J.groupby(['forras', J['mod'].str[:4]]).size())
J.drop(columns=['gkulcs']).to_pickle('J_javitott_rekordok.pkl')
