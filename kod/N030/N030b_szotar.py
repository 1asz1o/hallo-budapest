# N030b – a nyilvános utcanév-szótár és konkordancia frissítése az N030 feloldásaival:
# (1) a rendszerszintű szabályok (Laudon → Káldy Gyula, Kazár → Székely Mihály, Hegedűs Sándor → Szófia, Légrády Károly → Balzac,
#     Csendőr → Derkovits, Zsitvay Leó → Bihari János, Katalin → Nagyajtai, Ecseri → Ecseri út, Örmény, Csalma, Máglya, Kaszás, Szentlélek …)
#     az egységes korabeli név kulcsán, kerületfeltétellel; (2) az 50 kártya forrásbeli alakjai egyenként.
import pandas as pd, json, re, sys, os
sys.path.insert(0, '/home/claude/N017'); from kulcs import kulcs as K17
sys.path.insert(0, '/home/claude/N021'); from N021_egysegesit import bont
os.chdir('/home/claude/N030')
S = pd.read_csv('/home/claude/N029/N029_utcanev_szotar_konkordancia.csv', dtype=str, keep_default_na=False)
src = open('N030a_feloldas.py').read()
SZ = eval(src[src.index('SZ = [') + 5: src.index(']\nIGNEV')] + ']')
KT = pd.read_csv('N030_50_kartya_feloldasa.csv', dtype=str, keep_default_na=False)
T = pd.read_pickle('/home/claude/N029/T_kartyak.pkl').set_index('kartya')
ALL = 'forrással igazolva'
elotte = S.copy()
kt = S.egyseges_alak.map(K17)
for minta, kf, mai, biz in SZ:
    m = kt.str.contains(minta, regex=True)
    if kf is not None: m &= S.ker.isin([k for k in kf if k] + ([''] if None in kf else []))
    S.loc[m, 'mai_utca'] = mai; S.loc[m, 'allapot'] = ALL; S.loc[m, 'gepi_javaslat'] = ''
# Lenin körút (1950): egységes számozás – VI. → Teréz körút, VII. → Erzsébet körút, kerület nélkül: házszámtól függ
m = kt.str.match(r'^lenin[a-z]{0,2}#K$') & S.kor.eq('1950')
S.loc[m & S.ker.eq('VI'), 'mai_utca'] = 'Teréz körút'; S.loc[m & S.ker.eq('VII'), 'mai_utca'] = 'Erzsébet körút'
S.loc[m & ~S.ker.isin(['VI', 'VII']), 'mai_utca'] = 'Erzsébet körút (1–58) / Teréz körút (59– , −58/−60)'
S.loc[m, 'allapot'] = ALL
# a kártyák forrásbeli alakjai
TOR = {'Jan-utca'}            # két különböző utcára mutató OCR-töredék
for r in KT.itertuples():
    t = T.loc[r.kartya]; ker = t.kerulet if isinstance(t.kerulet, str) else ''
    m = S.ker.eq(ker) & S.kor.eq(t.korszak) & S.forrasbeli_alak.eq(t.utca_nyers)
    if t.utca_nyers in TOR:
        S.loc[m, ['egyseges_alak', 'mai_utca', 'allapot']] = ['Jan utca (OCR-töredék)', '', 'nem utca']; continue
    korabeli = re.sub(r'^[IVX]+\.\s*', '', r.korabeli_cim); korabeli = re.sub(r'\s+\d+(/\w+)?$', '', korabeli).replace('Gellérthegy, ', '')
    S.loc[m, ['egyseges_alak', 'mai_utca', 'allapot', 'gepi_javaslat']] = [korabeli, r.mai_utca, ALL, '']
S['nev'] = [bont(a)[1] or n for a, n in zip(S.egyseges_alak, S.nev)]; S['jelleg'] = [bont(a)[2] or j for a, j in zip(S.egyseges_alak, S.jelleg)]
S = S.fillna('')
valt = (S.mai_utca != elotte.mai_utca) | (S.egyseges_alak != elotte.egyseges_alak)
print('változott sor', int(valt.sum()), 'tétel', int(S.tetel[valt].astype(int).sum()))
print(S[valt].groupby('mai_utca').tetel.apply(lambda s: s.astype(int).sum()).sort_values(ascending=False).head(25).to_string())
S.to_csv('N030_utcanev_szotar_konkordancia.csv', index=False, encoding='utf-8-sig')
S[valt].assign(mai_utca_N029=elotte.mai_utca[valt], egyseges_N029=elotte.egyseges_alak[valt]).to_csv('N030_szotar_valtozasok.csv', index=False, encoding='utf-8-sig')
S['tetel'] = S.tetel.astype(int); S['telefonkonyv'] = S.telefonkonyv.astype(int)
dic = {c: sorted(S[c].unique()) for c in ['ker', 'kor', 'egyseges_alak', 'jelleg', 'mai_utca', 'allapot']}
ix = {c: {v: i for i, v in enumerate(dic[c])} for c in dic}
rec = [[ix['ker'][r.ker], ix['kor'][r.kor], r.forrasbeli_alak, r.tetel, r.telefonkonyv, ix['egyseges_alak'][r.egyseges_alak], ix['jelleg'][r.jelleg],
        ix['mai_utca'][r.mai_utca], ix['allapot'][r.allapot], r.gepi_javaslat] for r in S.itertuples()]
json.dump({'d': dic, 'r': rec, 'v': '2026-12-08 (N030)'}, open('utcanev_szotar.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('json', os.path.getsize('utcanev_szotar.json'), S.allapot.value_counts().to_dict())
