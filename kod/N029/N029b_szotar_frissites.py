# N029b (az N025a alapján) – az Eltérés-átnézés döntéseivel frissített nyilvános utcanév-szótár és konkordancia a honlapra: minden forrásbeli utcanév-alak (kerület, korszak) →
# egységes korabeli név (név + jelleg) → mai utca, a döntés forrásával és állapotával. Személynevet nem tartalmaz.
import pandas as pd, json, sys, collections
sys.path.insert(0, '/home/claude/N021'); from N021_egysegesit import bont, egysegesit
L = pd.read_pickle('/home/claude/N017/leltar.pkl')
T = pd.read_pickle('/home/claude/N021/N021_torzs.pkl'); V = pd.read_pickle('/home/claude/N021/N021_valtozatok.pkl')
C = pd.read_pickle('/home/claude/N021/N021_csoport_dontes.pkl'); J = pd.read_pickle('/home/claude/N022/J_javitott_rekordok.pkl')
A = pd.read_pickle('/home/claude/N016/out_a.pkl'); P = pd.read_pickle('/home/claude/N022/P_telefonkonyv_N022.pkl')
H = pd.read_pickle('/home/claude/N019/alap.pkl')['H']
h33 = pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', sep=';', dtype=str).drop_duplicates('haz_id').set_index('haz_id')
# mai utca rekordonként (telefonkönyv: N022 utáni állapot)
mai = A.mai.copy(); lett = P.pont_N022.isin(['hazszam', 'hazszam_kozeli', 'utca_kozep']); mai.loc[P.index[lett]] = P.mai_uj[lett]
TK = pd.read_pickle('/home/claude/N029/T_kartyak.pkl')
mai.loc[TK.aix.values] = TK.mai_utca_N029.values          # az átnézés szerinti végső mai utca (feloldatlannál üres)
REV = {}
for (k, ko, a), g in TK[TK.dontes.isin(['OK', 'ALT', 'MAS'])].groupby(['kerulet', 'korszak', 'utca_nyers']):
    u = g.utca_egyseges.dropna().unique()
    if len(u) == 1:
        mm = g.mai_utca_N029.fillna('').value_counts()
        REV[(k, ko, a)] = (u[0], mm.index[0] if mm.iloc[0] / len(g) > 0.5 else '')
# kézi/kapcsolási döntések kulcscsoportonként
jd = J.drop_duplicates(['ker', 'kor', 'kt']).set_index(['ker', 'kor', 'kt'])
Vi = V.set_index(['ker', 'kor', 'kt']); Ci = C.set_index(['ker', 'kor', 'kt'])
Ti = T.sort_values('tetel', ascending=False).drop_duplicates(['ker', 'kor', 'kt']).set_index(['ker', 'kor', 'kt'])
L['tk'] = (L.forras == 'telefonkonyv').astype(int)
sys.path.insert(0, '/home/claude/N017'); from kulcs import kulcs as K17
AA = A.assign(mai2=mai)[mai.notna()]
GM = AA.groupby(['ker', 'kor', 'kt']).mai2.agg(lambda s: collections.Counter(s).most_common(1)[0][0]).to_dict()
GM2 = AA.groupby(['kor', 'kt']).mai2.agg(lambda s: (lambda c: c[0][0] if c[0][1] / sum(x for _, x in c) >= 0.9 else None)(collections.Counter(s).most_common())).to_dict()
rows = []
G = L.groupby(['ker', 'kor', 'alak', 'kt'])
for (ker, kor, alak, kt), g in G:
    key = (ker, kor, kt); jav = ''
    if key in jd.index:
        r = jd.loc[key]; cel = r.utca_egyseges; mod = r['mod']
        allapot = {'N019_auto': 'kapcsolással javítva', 'N020_NEMUTCA': 'nem utca'}.get(mod, 'kézzel ellenőrizve')
    elif key in Vi.index:
        v = Vi.loc[key]; o = v.osztaly
        if o in ('ocr_biztos', 'helyesirasi_valtozat'): cel, allapot = v.torzsnev_egyseges, 'gépi OCR-javítás'
        elif o == 'ervenyes_ritka_nev': cel, allapot = egysegesit(alak), 'ritka, de érvényes név'
        elif o == 'helynev_nem_utca': cel, allapot = egysegesit(alak), 'helynév, nem utca'
        else:
            cel, allapot = egysegesit(alak), 'ellenőrizetlen'
            if key in Ci.index:
                c = Ci.loc[key]; jav = c.cel_egyseges if isinstance(c.cel_egyseges, str) else (c.torzsnev if isinstance(c.torzsnev, str) else '')
                jav = egysegesit(jav) if jav and '#' not in jav else ''
    else:
        cel = Ti.loc[key].alak_egyseges if key in Ti.index else egysegesit(alak); allapot = 'hiteles alak'
    cel = cel if isinstance(cel, str) else egysegesit(alak)
    if (ker, kor, alak) in REV: cel, allapot, jav = REV[(ker, kor, alak)][0], 'kézzel ellenőrizve', ''
    nev, jel = bont(cel)[1:]
    tkx = g.index[g.forras == 'telefonkonyv']
    m = collections.Counter(mai.reindex(tkx).dropna())
    if not m:
        hh = H[(H.ker == ker) & (H.kor == kor) & (H.alak == alak) & (H.ev == 1933)].haz_id
        m = collections.Counter(h33.reindex(hh).mai_utca.dropna())
    if not m:
        ck = K17(cel); x = GM.get((ker, kor, ck)) or GM2.get((kor, ck))
        if x: m = collections.Counter([x])
    mai_u = m.most_common(1)[0][0] if m else ''
    if (ker, kor, alak) in REV: mai_u = REV[(ker, kor, alak)][1]
    rows.append([ker, kor, alak, int(len(g)), int(g.tk.sum()), cel, nev or '', jel or '', mai_u, allapot, jav])
S = pd.DataFrame(rows, columns=['ker', 'kor', 'forrasbeli_alak', 'tetel', 'telefonkonyv', 'egyseges_alak', 'nev', 'jelleg', 'mai_utca', 'allapot', 'gepi_javaslat'])
S = S.fillna(''); S = S.sort_values(['nev', 'ker', 'kor', 'tetel'], ascending=[True, True, True, False])
print(len(S)); print(S.allapot.value_counts().to_dict()); print(S.groupby('allapot').tetel.sum().to_dict())
print('mai utca ismert:', round((S.mai_utca != '').mean(), 3), 'tételre súlyozva', round(S[S.mai_utca != ''].tetel.sum() / S.tetel.sum(), 3))
S.to_csv('N029_utcanev_szotar_konkordancia.csv', index=False, encoding='utf-8-sig')
# honlap: szótárkódolt tömbök
dic = {c: sorted(S[c].unique()) for c in ['ker', 'kor', 'egyseges_alak', 'jelleg', 'mai_utca', 'allapot']}
ix = {c: {v: i for i, v in enumerate(dic[c])} for c in dic}
rec = [[ix['ker'][r.ker], ix['kor'][r.kor], r.forrasbeli_alak, r.tetel, r.telefonkonyv, ix['egyseges_alak'][r.egyseges_alak], ix['jelleg'][r.jelleg], ix['mai_utca'][r.mai_utca], ix['allapot'][r.allapot], r.gepi_javaslat] for r in S.itertuples()]
json.dump({'d': dic, 'r': rec, 'v': '2026-12-08'}, open('utcanev_szotar.json', 'w'), ensure_ascii=False, separators=(',', ':'))
import os; print('json', os.path.getsize('utcanev_szotar.json'))
