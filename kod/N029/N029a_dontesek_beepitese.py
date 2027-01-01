# N029a – az Eltérés-átnézés (386 kártya, 385 döntés) beépítése a telefonkönyvi tételek helyébe.
# OK = az N022 szerinti új hely marad; ALT = a korábbi (N016) hely; MAS = a beírt korabeli alakból újra helymeghatározás
# (ugyanaz az eljárás, mint N022b: a feloldott testvértételek ≥90%-os többségi mai neve, majd pont()); OLV / ? / döntés nélkül = a korábbi hely, jelölve.
import pandas as pd, numpy as np, json, collections, os, re, sys, unicodedata
os.chdir('/home/claude/N016')
src = open('/home/claude/N015/N015b_ocr_es_kerulet.py').read().split('# ---------- visszatartásos próba')[0]
exec(src.replace("A = pd.read_pickle('/home/claude/N014/out_feloldott.pkl')", "A = pd.read_pickle('/home/claude/N015/out_d.pkl')"))
b22 = open('/home/claude/N022/N022b_ujralokalizalas.py').read()
exec(b22[b22.index('def pont(mai, h):'):b22.index("os.chdir('/home/claude/N022')")])
os.chdir('/home/claude/N029')
sys.path.insert(0, '/home/claude/N017'); from kulcs import kulcs as K17
sys.path.insert(0, '/home/claude/N021'); from N021_egysegesit import bont, egysegesit
from dontesek_db import D, MEGJ, TEL_JAV
A = pd.read_pickle('/home/claude/N016/out_a.pkl')
P = pd.read_pickle('/home/claude/N022/P_telefonkonyv_N022.pkl')
R = pd.DataFrame(json.load(open('/home/claude/N023/elteres_sorok_BELSO.json')))
ok = A.mai.notna() & ~A.pont_vegso.isin(['nincs', 'nincs_osm'])
G = A[ok].groupby(['ker', 'kor', 'kt']).mai.agg(lambda s: collections.Counter(s).most_common(2))
G2 = A[ok].groupby(['kor', 'kt']).mai.agg(lambda s: collections.Counter(s).most_common(2))
G3 = A[ok].groupby(['kt']).mai.agg(lambda s: collections.Counter(s).most_common(2))
def tobb(mc): tot = mc[0][1] + (mc[1][1] if len(mc) > 1 else 0); return mc[0][0] if mc[0][1] / tot >= 0.9 else None
def fold(s): return unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode().replace(' ', '').replace('-', '')
MAI = sorted(set(A.mai.dropna()) | set(CEN.index)); MAIF = {}
for m in MAI: MAIF.setdefault(fold(m), m)
import difflib
def nf(s):
    s = fold(bont(s)[1] or s).replace('cz', 'c').replace('y', 'i').replace('ss', 's').replace('th', 't').replace('w', 'v')
    return s
def nfw(s): return [fold(w).replace('cz', 'c').replace('y', 'i') for w in (bont(s)[1] or s).split()]
def hasonlo(a, b): return difflib.SequenceMatcher(None, nf(a), nf(b)).ratio()
def tamogatas(key, srcg):
    mc = srcg[key]; return mc[0][0], mc[0][1], (mc[0][1] / (mc[0][1] + (mc[1][1] if len(mc) > 1 else 0)))
JEL_ROKON = {frozenset(['utca', 'út'])}
def azonos(m, alak):
    if nf(m) != nf(alak): return False
    j1, j2 = bont(m)[2], bont(alak)[2]
    return j1 == j2 or frozenset([j1, j2]) in JEL_ROKON
AOK = A[ok]
KTMAI = AOK.groupby(['kor', 'kt']).apply(lambda g: set(zip(g.ker, g.mai))).to_dict()
def mai_nev(ker, kor, kt, alak):
    # 1) a feloldott testvértételek többségi mai neve (mint N022b), de csak megbízható esetben:
    #    a) azonos név (csak írásmód, ill. utca/út tér el), vagy b) valódi átnevezés (a név más, ≥3 támogató tétel, ≥90% többség).
    #    A hasonló, de nem azonos név (pl. Tükör→Tüköry, Örmény→Ürmény) OCR-szerű összevonás: nem fogadjuk el.
    for key, srcg, szint in (((ker, kor, kt), G, 'kerulet_korszak'), ((kor, kt), G2, 'korszak'), (kt, G3, 'barmely_korszak')):
        if key in srcg.index:
            m, n, ar = tamogatas(key, srcg)
            if ar < 0.9: continue
            if azonos(m, alak): return m, szint + ' · azonos név'
            if hasonlo(m, alak) < 0.6 and n >= 3 and not set(nfw(m)) < set(nfw(alak)): return m, szint + ' · átnevezés (' + str(n) + ' tétel)'
            if n >= 3 and set(nfw(alak)) < set(nfw(m)): return m, szint + ' · átnevezés, bővült név (' + str(n) + ' tétel)'
            break
    # 2) azonos nevű mai utca, de csak ha ugyanabból a korabeli alakból (korszak, kulcs) már van rá feloldott tétel ugyanabban a kerületben
    for k2, m in KTMAI.get((kor, kt), set()):
        if azonos(m, alak) and (k2 == ker or ker == ''): return m, 'azonos nevű mai utca, testvértétel alapján'
    return None, None
# egységes írás: a beírt alak kis-nagybetűje, rövidítések
JAV = {'veres Pálné': 'Veres Pálné utca', 'Mária terézia tér': 'Mária Terézia tér', 'Lenin krt': 'Lenin körút', 'Alkotás ut': 'Alkotás út'}
rows = []
for r in R.itertuples():
    d, alak = D.get(r.id, ('NINCS', None))
    p = P.loc[r.aix]; h = r.h; megj = MEGJ.get(r.id[1:], '')
    regi = (p.mai_regi if isinstance(p.mai_regi, str) else None, p.lat_regi, p.lon_regi, p.pont_regi)
    uj = (p.mai_uj, p.lat_N022, p.lon_N022, p.pont_N022)
    if d == 'OK':
        hely, forras, utca = uj, 'N022 (új) – megerősítve', p.utca_egyseges
    elif d == 'ALT':
        hely, forras = regi, 'N016 (régi) – megerősítve'
        utca = egysegesit(alak) if alak else egysegesit(r.a)
    elif d == 'MAS':
        a = JAV.get(alak, alak); m = re.match(r'^(.*?)\s+(\d+)$', a)
        if m: a, h = m.group(1), int(m.group(2))
        utca = egysegesit(a); kt = K17(utca)
        mai, szint = mai_nev(r.k, r.kor, kt, utca)
        if mai:
            pt = pont(mai, h); hely, forras = (mai, pt[0], pt[1], pt[2]), 'kézi alak → ' + szint
        else:
            hely, forras = (None, None, None, 'nincs'), 'kézi alak – mai utca nem azonosítható'
    else:
        hely, forras, utca = regi, {'OLV': 'olvashatatlan – régi hely', '?': 'bizonytalan – régi hely', 'NINCS': 'döntés nélkül – régi hely'}[d], p.utca_egyseges
    a2, n2, j2 = bont(utca) if isinstance(utca, str) else (None, None, None)
    rows.append(dict(kartya=r.id, aix=r.aix, id=str(A.at[r.aix, 'id']), ev=r.ev, kerulet=r.k, korszak=r.kor, utca_nyers=r.a, hazszam=h,
                     dontes=d, beirt_alak=alak, utca_egyseges=a2, utca_nev=n2, utca_jelleg=j2,
                     mai_utca_N016=regi[0], mai_utca_N022=uj[0], mai_utca_N029=hely[0], lat_N029=hely[1], lon_N029=hely[2], pontossag_N029=hely[3],
                     hely_forrasa=forras, tel_javitott=TEL_JAV.get(r.id[1:], ''), megjegyzes=megj))
T = pd.DataFrame(rows)
lok = ~T.pontossag_N029.isin(['nincs', 'nincs_osm']) & T.pontossag_N029.notna()
print(T.dontes.value_counts().to_dict()); print(T.hely_forrasa.value_counts().to_dict())
print('lokalizált a 386-ból:', int(lok.sum()))
print(T[T.dontes == 'MAS'][['kartya', 'kerulet', 'korszak', 'beirt_alak', 'utca_egyseges', 'mai_utca_N022', 'mai_utca_N029', 'pontossag_N029', 'hely_forrasa']].to_string())
T.to_pickle('T_kartyak.pkl')
# ---- ellenőrző lista: a feloldatlan kézi alakok és a testvértételek többségi neve
U = T[(T.dontes == 'MAS') & T.mai_utca_N029.isna()].copy()
def tam(r):
    kt = K17(r.utca_egyseges)
    for key, srcg in (((r.kerulet, r.korszak, kt), G), ((r.korszak, kt), G2)):
        if key in srcg.index: m, n, ar = tamogatas(key, srcg); return f'{m} ({n}, {ar:.2f})'
    return ''
U['testver'] = U.apply(tam, axis=1)
print(U[['kartya', 'kerulet', 'korszak', 'utca_egyseges', 'mai_utca_N016', 'mai_utca_N022', 'testver']].to_string())
