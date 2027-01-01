# N030a – az N029 után feloldatlanul maradt 50 kártya egyenkénti feloldása, valamint a közben feltárt,
# az egész telefonkönyvet érintő rendszerszintű utcanév-hibák javítása.
# Bizonyítékok: (1) a kártya oldalképe (a valódi bejegyzés a telefonszám alapján megkeresve),
# (2) Budapest Időgép (Hungaricana): a korabeli (1908/1916/1937) és az 1950-es utcanév-felirat ugyanazon a ponton,
# (3) ugyanaz az előfizető (azonos telefonszám, azonos házszám) egy későbbi telefonkönyvben az új utcanévvel,
# (4) Budapest teljes utcanév-lexikona (Mészáros Gy. 1998, MEK 02219) – Fényes Elek utca, Horváth Mihály tér.
import pandas as pd, numpy as np, json, re, os
exec(open('/home/claude/N030/N030_setup.py').read())
os.chdir('/home/claude/N030')
A = pd.read_pickle('/home/claude/N016/out_a.pkl')
V = pd.read_pickle('/home/claude/N029/V_telefonkonyv_vegleges_hely.pkl')
T = pd.read_pickle('/home/claude/N029/T_kartyak.pkl')
F = pd.read_csv('/home/claude/N029/N029_feloldando_utcak.csv', dtype=str)
assert (A.id.astype(str).values == V.id.values).all()
# N029-hiba javítása: az N029c a változatlan (N016-forrású) tételeknél csak az A.lat_uj-t vette át, amely csak a módosított
# tételeknél van kitöltve → ~168 ezer tételnél hiányzott a koordináta. Helyesen: lat_uj, ha van, különben az eredeti lat.
for c in ['lat', 'lon']:
    alap = pd.to_numeric(A[c + '_uj'], errors='coerce').fillna(pd.to_numeric(A[c], errors='coerce'))
    V[c] = pd.to_numeric(V[c], errors='coerce')
    hiany = V.forras.eq('N016') & V[c].isna() & ~V.pontossag.isin(['nincs', 'nincs_osm'])
    print('N029 koordinátahiány pótolva', c, int(hiany.sum()))
    V.loc[hiany, c] = alap[hiany]
V29_HIBAS = pd.read_pickle('/home/claude/N029/V_telefonkonyv_vegleges_hely.pkl')

# Időgép-pontok (lon, lat), 2026-12-08 lekérdezve
IG = {
    'Máglya utca': (19.07671, 47.54472, '1937 és 1950: Máglya utca (a mai Fiastyúk utca mellett, 0 m)'),
    'Kaszás utca': (19.04307, 47.55709, '1908/1916/1937/1950: Kaszás utca ugyanott (ma Szérűskert u. 13 m, Kaszásdűlő u. 26 m)'),
    'Szentlélek utca': (19.04548, 47.53964, '1916 és 1950: Szentlélek utca (ma az Árpád híd hídfője / Szentlélek tér)'),
    'Örmény utca': (19.13601, 47.473538, '1937: Örmény utca; a mai Örmény utca 2 m'),
    'Csalma utca': (19.05460, 47.57710, '1937: Csalma utca; a mai Csalma utca 0 m'),
}

# ---------- 1. rendszerszintű szabályok: (kulcsminta, kerület-feltétel, mai utca, bizonyíték)
SZ = [
    (r'^laudon#U$', None, 'Káldy Gyula utca', 'Időgép: 1937 Laudon utca = 1950 Káldy Gyula utca, ugyanazon a ponton (19.05724, 47.50019); korábban tévesen Paulay Ede utca'),
    (r'^kazar#U$', None, 'Székely Mihály utca', 'Időgép: 1937 Kazár utca = 1950 Székely Mihály utca, ugyanazon a ponton (19.05858, 47.50110); korábban tévesen Lázár utca'),
    (r'^hegedussandor', None, 'Szófia utca', 'Időgép: 1937 Hegedűs Sándor utca = 1950 Szófia utca, ugyanazon a ponton (19.06711, 47.50529); korábban helytelen vagy hiányzó'),
    (r'^l[ae]gr.{0,3}d.{0,4}karol', None, 'Balzac utca', 'Fortepan-képleírás (Balzac utca = egykori Légrády Károly utca); a 43-as és magasabb házszámok a Károlyi utcában nem léteznek; korábban tévesen Károlyi utca'),
    (r'^csendor#U$', {'XII'}, 'Derkovits utca', 'azonos előfizető (160-334): 1947 Csendőr u. 9 → 1948 és 1950 Derkovits u. 9'),
    (r'^zsitva.{0,3}leo#U$', None, 'Bihari János utca', 'Időgép: 1937 Zsitvay Leó utca = 1950 Bihari János utca (19.05365, 47.50893); azonos előfizető 110-338: 1949 Zsitvay Leó u. 20 → 1950 „Leó u.” 20'),
    (r'^katalin#U$', {'II', None}, 'Nagyajtai utca', 'Időgép: 1937 Katalin utca = 1950 Nagyajtai utca (19.00533, 47.51539)'),
    (r'^ecseri#U$', {'IX', 'X', None}, 'Ecseri út', 'Időgép: 1916 Ecseri utca a mai Ecseri út vonalán (0 m); korábban tévesen Cserei utca'),
    (r'^spahi#U$', None, 'Szpáhi utca', 'Időgép: 1937 Szpáhi / 1950 Spáhi utca; a mai Szpáhi utca 1–2 m'),
    (r'^szalonka#U$', {'II'}, 'Szalonka út', 'Szalonka út (II.) – 1933-as háztulajdonos-jegyzék és Lakcímjegyzék'),
    (r'^tukor#U$', {'IV'}, 'Tüköry utca', 'Időgép: 1908/1937 Tükör utca = 1950 Tüköry utca ugyanott'),
    (r'^ormeny#U$', {'X'}, 'Örmény utca', 'Időgép: 1937 Örmény utca; a mai Örmény utca 2 m; korábban tévesen Ürmény utca'),
    (r'^csalma#U$', {'III', None}, 'Csalma utca', 'Időgép: 1937 Csalma utca; a mai Csalma utca 0 m; korábban tévesen Alma / Bácsalmás utca'),
    (r'^maglya#U$', None, '(megszűnt) Máglya utca', 'Időgép: 1908–1950 Máglya utca (Angyalföld); mai megfelelője nincs, a hely az 1937/1950-es felirat pontja; korábban tévesen Mályva / Magyar utca'),
    (r'^kaszas#U$', {'III', 'II'}, '(megszűnt) Kaszás utca', 'Időgép: 1908–1950 Kaszás utca ugyanazon a ponton (Óbuda, Kaszásdűlő); mai megfelelője nincs; korábban tévesen Kasza utca'),
    (r'^szentlelek#U$', {'III'}, '(megszűnt) Szentlélek utca', 'Időgép: 1916 és 1950 Szentlélek utca; a helyén ma az Árpád híd budai hídfője van'),
]
IGNEV = {'(megszűnt) Máglya utca': 'Máglya utca', '(megszűnt) Kaszás utca': 'Kaszás utca', '(megszűnt) Szentlélek utca': 'Szentlélek utca',
         'Örmény utca': 'Örmény utca', 'Csalma utca': 'Csalma utca'}

# kerülethelyes geokódolás: az azonos nevű, más kerületbeli utcák (pl. Szófia utca VI./XIII., Nádor utca) kizárására
# csak a korabeli Időgép-pont (vagy ismert hely) 1,5 km-es körzetébe eső OSM-házszámpontok jönnek szóba.
O = pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv', sep='\t', dtype=str,
                usecols=['@lat', '@lon', 'addr:street', 'addr:housenumber'])
O['hn'] = pd.to_numeric(O['addr:housenumber'].str.extract(r'^(\d+)')[0], errors='coerce'); O['lat'] = O['@lat'].astype(float); O['lon'] = O['@lon'].astype(float)
O['tiszta'] = O['addr:housenumber'].str.fullmatch(r'\d+').fillna(False)
REF = {'Káldy Gyula utca': (19.05724, 47.50019), 'Székely Mihály utca': (19.05858, 47.50110), 'Szófia utca': (19.06711, 47.50529),
       'Balzac utca': (19.05494, 47.51580), 'Bihari János utca': (19.05365, 47.50893), 'Nagyajtai utca': (19.00533, 47.51539),
       'Ecseri út': (19.10700, 47.46820), 'Derkovits utca': (19.02264, 47.49207), 'Szpáhi utca': (19.01888, 47.52090),
       'Tüköry utca': (19.04768, 47.50280), 'Szalonka út': (18.9900, 47.5360), 'Teréz körút': (19.0603, 47.5068),
       'Erzsébet körút': (19.0705, 47.4995), 'Nádor utca': (19.0500, 47.5030), 'Kálmán Imre utca': (19.05206, 47.50682),
       'Fényes Elek utca': (19.02986, 47.51117), 'Szabó Ilonka utca': (19.03439, 47.50524), 'Hegedűs Gyula utca': (19.0567, 47.5185),
       'Horváth Mihály tér': (19.0752, 47.4892), 'Szemere utca': (19.0512, 47.5090), 'Kecskeméti utca': (19.0600, 47.4905),
       'Székely Bertalan utca': (19.0685, 47.5125), 'Alkotás utca': (19.0235, 47.4956), 'Battai lépcső': (18.9868, 47.5285),
       'Szirtes út': (19.0390, 47.4875), 'Kresz Géza utca': (19.0573, 47.5151), 'Ménesi út': (19.0420, 47.4815),
       'Bajcsy-Zsilinszky út': (19.0550, 47.5010)}
def hely_ref(mai, h, ref, R=1500):
    x, y = ref; p = O[O['addr:street'] == mai]
    p = p[np.hypot((p.lat - y) * 111000, (p.lon - x) * 75000) < R]
    if len(p) == 0 or h != h: return y, x, 'utca_idogep'
    h = int(h); e = p[p.hn == h].sort_values('tiszta', ascending=False)
    if len(e): return e.lat.iloc[0], e.lon.iloc[0], 'hazszam'
    q = p[(p.hn % 2) == (h % 2)]; q = q if len(q) else p
    j = (q.hn - h).abs().idxmin(); return q.at[j, 'lat'], q.at[j, 'lon'], 'hazszam_kozeli'
def hely(mai, h):
    """mai utca + házszám → (lat, lon, pontosság). Időgép-pont, ha az OSM-ben nincs házszám/utcaközép."""
    if mai in IGNEV and (mai.startswith('(megszűnt)') or mai not in CEN.index):
        lon, lat, _ = IG[IGNEV[mai]]; return lat, lon, 'utca_idogep'
    if mai in REF: return hely_ref(mai, h, REF[mai])
    return pont(mai, h)

kt = A.kt.astype(str); ker = A.ker.where(A.ker.notna(), None)
napl = []
uj = V.copy(); uj['bizonyitek'] = ''
for minta, kf, mai, biz in SZ:
    m = kt.str.contains(minta, regex=True)
    if kf is not None: m &= ker.isin([k for k in kf if k]) | (ker.isna() if None in kf else False)
    ix = A.index[m]
    for i in ix:
        lat, lon, p = hely(mai, A.at[i, 'h'])
        napl.append(dict(szabaly=mai, ix=i, id=A.at[i, 'id'], ev=A.at[i, 'ev'], ker=A.at[i, 'ker'], utca_nyers=A.at[i, 'utca_nyers'], h=A.at[i, 'h'],
                         mai_elotte=V.at[i, 'mai_utca'], pont_elotte=V.at[i, 'pontossag'], mai_utana=mai, pont_utana=p))
        uj.loc[i, ['mai_utca', 'lat', 'lon', 'pontossag', 'forras', 'bizonyitek']] = [mai, lat, lon, p, 'N030 (szabály)', biz]

# ---------- 2. Lenin körút (1950): egységes számozás → Erzsébet körút (1–58) és Teréz körút (59– , eltolással)
# eltolás az azonos telefonszámú 1949-es (Teréz/Erzsébet körút) és 1950-es (Lenin körút) bejegyzésekből: páratlan −58 (107-től −62),
# páros 60–82: −58, 84-től −60; 55 és 57 (VI.) → Teréz körút 1. A VI. kerületi, 59 alatti számok régi számozásúnak tekintve maradnak.
def lenin(h, k):
    if h != h: return None
    h = int(h)
    if h <= 58:
        if k == 'VI': return ('Teréz körút', 1) if h in (55, 57) else ('Teréz körút', h)
        return ('Erzsébet körút', h)
    if h % 2: return ('Teréz körút', h - (62 if h >= 107 else 58))
    return ('Teréz körút', h - (58 if h <= 82 else 60))
m = kt.str.match(r'^lenin[a-z]{0,2}#K$') & (A.ev == 1950)
for i in A.index[m]:
    r = lenin(A.at[i, 'h'], A.at[i, 'ker'])
    if not r: continue
    mai, h2 = r; lat, lon, p = hely(mai, h2)
    napl.append(dict(szabaly='Lenin körút → ' + mai, ix=i, id=A.at[i, 'id'], ev=1950, ker=A.at[i, 'ker'], utca_nyers=A.at[i, 'utca_nyers'], h=A.at[i, 'h'],
                     mai_elotte=V.at[i, 'mai_utca'], pont_elotte=V.at[i, 'pontossag'], mai_utana=f'{mai} {h2}', pont_utana=p))
    uj.loc[i, ['mai_utca', 'lat', 'lon', 'pontossag', 'forras', 'bizonyitek']] = [mai, lat, lon, p, 'N030 (szabály)',
        f'Lenin körút {int(A.at[i, "h"])} = {mai} {h2} (az 1949→1950 azonos telefonszámú bejegyzések számeltolása)']
N = pd.DataFrame(napl)

# ---------- 3. az 50 kártya egyenként (a 2. oszlop a kártyán valóban szereplő korabeli cím)
K = {
 'e0007': ('I. Gellérthegy, Ménesi út 45', 'Ménesi út', 45, 'oldalkép: M. kir. kertészeti tanintézet, I. Gellérthegy, Ménesi út 45 (42-27)'),
 'e0017': ('V. Kálmán utca 22', 'Kálmán Imre utca', 22, 'oldalkép (az oldal alja): Hertz Lajos dr. ügyvéd, V. Kálmán-utcza 22, tel. 123-03 (nem 123-13); Időgép: Kálmán utca 1908–1950 ugyanott, ma Kálmán Imre utca 0 m'),
 'e0019': ('I. Gellérthegy, Ménesi út 45', 'Ménesi út', 45, 'rossz keret (az „István út” döntés más sorra vonatkozott); a bejegyzés: Kertészeti tanintézet, Gellérthegy, Ménesi út 45 (42-27)'),
 'e0022': ('V. Nádor utca 6', 'Nádor utca', 6, 'oldalkép: Magyar érték- és iparbank r.-t., V. Nádor-utcza 6 (72-72) – az OCR „Kádor”-t olvasott'),
 'e0023': ('VI. Máglya utca 4', '(megszűnt) Máglya utca', 4, 'Időgép: 1908–1950 Máglya utca; ma nincs megfelelője'),
 'e0025': ('II. Tégla utca 9', 'Fényes Elek utca', 9, 'oldalkép: Reicher István, II. Tégla-u. 9; lexikon: Fényes Elek utca (1957), előzőleg Tégla utca; Időgép 1950 „Tégla/Fényes Elek utca”'),
 'e0027': ('V. Váci körút 16', 'Bajcsy-Zsilinszky út', 16, 'Váci körút = Vilmos császár út = Bajcsy-Zsilinszky út'),
 'e0039': ('II. Ilona utca 14', 'Szabó Ilonka utca', 14, 'Időgép: 1908/1916 Ilona utca; a mai Szabó Ilonka utca 2 m'),
 'e0043': ('II. Katalin utca 2', 'Nagyajtai utca', 2, 'oldalkép: Bittera Gyula dr., II. Katalin-u. 2 (1-509-34); Időgép 1937 Katalin utca = 1950 Nagyajtai utca'),
 'e0044': ('I. Alkotás utca 7/b', 'Alkotás utca', 7, 'oldalkép: …otás-utca 7/b = Alkotás utca; Időgép 1937 Alkotás utca 2 m'),
 'e0045': ('III. Szentlélek utca 3', '(megszűnt) Szentlélek utca', 3, 'Időgép: 1916 és 1950 Szentlélek utca; ma az Árpád híd hídfője'),
 'e0048': ('II. Ilona utca 8', 'Szabó Ilonka utca', 8, 'mint e0039'),
 'e0058': ('II. Ilona utca 4', 'Szabó Ilonka utca', 4, 'mint e0039'),
 'e0062': ('VI. Székely Bertalan utca 22', 'Székely Bertalan utca', 22, 'rossz keret; a kártya telefonszáma (1-241-38) az oldalon: Hajossy Béla, VI. Székely Bertalan-u. 22 – a „Jan-utca” OCR-hiba'),
 'e0071': ('V. Tükör utca 2', 'Tüköry utca', 2, 'Időgép: 1908/1937 Tükör utca = 1950 Tüköry utca ugyanott'),
 'e0072': ('III. Taranya utca 1', None, 1, 'oldalkép: Kemény Melinda bárónő, III. Taranya-u. 1 (1-628-54); a név csak ebben az egy kötetben fordul elő (Hungaricana könyvtár, Időgép, 1933-as jegyzék: nincs találat) – az utca nem azonosítható'),
 'e0077': ('II. Ilona utca 14', 'Szabó Ilonka utca', 14, 'mint e0039'),
 'e0081': ('II. Ilona utca 34', 'Szabó Ilonka utca', 34, 'mint e0039'),
 'e0088': ('IV. Kecskeméti utca 6', 'Kecskeméti utca', 6, 'rossz keret; a kártya telefonszáma (1-846-52): Obornyák Lászlóné szül. Jankovich Margit, IV. Kecskeméti-u. 6 – a „Jan-utca” a „Jankovich” csonkja'),
 'e0095': ('IX. Ecseri utca 8', 'Ecseri út', 8, 'Időgép: 1916 Ecseri utca a mai Ecseri út vonalán'),
 'e0103': ('II. Ilona utca 45', 'Szabó Ilonka utca', 45, 'mint e0039'),
 'e0104': ('II. Ilona utca 47', 'Szabó Ilonka utca', 47, 'mint e0039'),
 'e0113': ('IV. Tükör utca 5', 'Tüköry utca', 5, 'oldalkép: Mira gyógy- és keserűvízforrás r.-t., IV. Tükör-u. 5 (123-184)'),
 'e0130': ('IV. Tükör utca 5', 'Tüköry utca', 5, 'mint e0113'),
 'e0144': ('II. Szalonka utca 6', 'Szalonka út', 6, 'Szalonka út (II.) – 1933-as jegyzék, Lakcímjegyzék'),
 'e0147': ('X. Örmény utca 8', 'Örmény utca', 8, 'Időgép 1937 Örmény utca; ma Örmény utca 2 m'),
 'e0149': ('VI. Hegedűs Sándor utca 19', 'Szófia utca', 19, 'rossz keret; a kártya telefonszáma (421-117): Gyógyszerész Egyesület, VI. Hegedüs Sándor-u. 19; Időgép 1937 Hegedűs Sándor utca = 1950 Szófia utca'),
 'e0154': ('XII. Csendőr utca 9', 'Derkovits utca', 9, 'oldalkép: Bálint Sándor építészmérnök, XII. Csendőr-u. 9 (160-334); ugyanő 1948-ban és 1950-ben Derkovits u. 9'),
 'e0171': ('IV. Tükör utca 5', 'Tüköry utca', 5, 'mint e0113'),
 'e0200': ('X. Örmény utca 8', 'Örmény utca', 8, 'mint e0147'),
 'e0206': ('V. Légrády Károly utca 43', 'Balzac utca', 43, 'oldalkép: Frank Jenő dr., V. Légrády Károly-u. 43 (201-349)'),
 'e0221': ('III. Csalma utca 1', 'Csalma utca', 1, 'Időgép 1937 Csalma utca; ma Csalma utca 0 m'),
 'e0222': ('VI. Laudon utca 12', 'Káldy Gyula utca', 12, 'oldalkép: Kemény József szövetnagykeresk., VI. Laudon-u. 12 (226-683); Időgép 1937 Laudon = 1950 Káldy Gyula utca'),
 'e0225': ('V. Kresz Géza utca 14', 'Kresz Géza utca', 14, 'Időgép 1937 Kresz Géza utca 0 m'),
 'e0230': ('VI. Kazár utca 3', 'Székely Mihály utca', 3, 'Időgép 1937 Kazár utca = 1950 Székely Mihály utca'),
 'e0232': ('VI. Kazár utca 2', 'Székely Mihály utca', 2, 'mint e0230'),
 'e0237': ('VI. Kazár utca 3', 'Székely Mihály utca', 3, 'mint e0230'),
 'e0260': ('XIII. Csáky utca 24', 'Hegedűs Gyula utca', 24, 'Időgép 1937 Csáky utca – a mai Hegedűs Gyula utca 0 m'),
 'e0261': ('VIII. Mária Terézia tér 2', 'Horváth Mihály tér', 2, 'lexikon: Horváth Mihály tér (1951), előzőleg Mária Terézia tér; Időgép 4 m'),
 'e0279': ('X. Örmény utca 8', 'Örmény utca', 8, 'mint e0147'),
 'e0292': ('VIII. Mária Terézia tér 16', 'Horváth Mihály tér', 16, 'mint e0261'),
 'e0305': ('VI. Kazár utca 11', 'Székely Mihály utca', 11, 'mint e0230'),
 'e0325': ('VIII. Mária Terézia tér 7', 'Horváth Mihály tér', 7, 'mint e0261'),
 'e0331': ('III. Kaszás utca 19/a', '(megszűnt) Kaszás utca', 19, 'oldalkép: Scheer Lajos celluloidüzeme, III. Kaszás-u. 19/a (162-257); Időgép 1908–1950 Kaszás utca'),
 'e0335': ('V. Szepes utca 19', 'Szemere utca', 19, 'oldalkép: Szepes Jenő, V. Szepes-u. 19 (110-116) – a „Szepes” az előfizető nevéből került a címbe; ugyanő 1950-ben V. Szemere u. 19'),
 'e0340': ('II. Battai lépcső 14', 'Battai lépcső', 14, 'azonos előfizető (164-006) 1950-ben II. Battai-lépcső 14'),
 'e0346': ('V. Zsitvay Leó utca 20', 'Bihari János utca', 20, 'azonos előfizető (110-338): 1949 V. Zsitvay Leó u. 20; Időgép 1937 Zsitvay Leó = 1950 Bihari János utca'),
 'e0348': ('II. Spáhi utca 15', 'Szpáhi utca', 15, 'Időgép: Szpáhi/Spáhi utca = mai Szpáhi utca'),
 'e0349': ('XI. Szirtes utca 5/b', 'Szirtes út', 5, 'Szirtes út (XI.)'),
 'e0373': ('VI. Lenin körút 73', 'Teréz körút', 15, 'azonos előfizető (120-154, Sarlós György): 1949 Teréz körút 15 → 1950 Lenin körút 73'),
}
assert set(K) == set(F.kartya), set(F.kartya) ^ set(K)
TK = T.set_index('kartya')
rows = []
for k, (korabeli, mai, h, biz) in K.items():
    i = int(TK.at[k, 'aix'])
    if mai: lat, lon, p = hely(mai, h)
    else: lat, lon, p = None, None, 'nincs'
    rows.append(dict(kartya=k, id=TK.at[k, 'id'], ev=TK.at[k, 'ev'], utca_nyers=TK.at[k, 'utca_nyers'], dontes_N029=TK.at[k, 'dontes'],
                     korabeli_cim=korabeli, mai_utca=mai or '', hazszam=h, lat=lat, lon=lon, pontossag=p, bizonyitek=biz,
                     mai_utca_N016=TK.at[k, 'mai_utca_N016'], mai_utca_N022=TK.at[k, 'mai_utca_N022']))
    uj.loc[i, ['mai_utca', 'lat', 'lon', 'pontossag', 'forras', 'bizonyitek']] = [mai, lat, lon, p, 'N030 (kártya ' + k + ')', biz]
KT = pd.DataFrame(rows)
# ellenőrzés: a kártyák pontja és az Időgép-pont / várt hely távolsága
KT.to_csv('N030_50_kartya_feloldasa.csv', index=False, encoding='utf-8-sig')
N.to_csv('N030_rendszerszintu_javitasok_tetelenkent_BELSO.csv', index=False, encoding='utf-8-sig')
S = N.assign(valtozott=(N.mai_elotte.fillna('') != N.mai_utana.str.replace(r' \d+$', '', regex=True))).groupby('szabaly').agg(
    tetel=('ix', 'size'), mai_valtozott=('valtozott', 'sum'),
    korabban=('mai_elotte', lambda s: '; '.join(f'{a} ({b})' for a, b in s.fillna('—').value_counts().head(4).items())),
    pont_utana=('pont_utana', lambda s: '; '.join(f'{a} {b}' for a, b in s.value_counts().items()))).reset_index()
bz = {m: b for _, _, m, b in SZ}; S['bizonyitek'] = S.szabaly.map(lambda s: bz.get(s, 'azonos telefonszámú 1949→1950 bejegyzések számeltolása'))
S.to_csv('N030_rendszerszintu_javitasok.csv', index=False, encoding='utf-8-sig')
uj.to_pickle('V_telefonkonyv_vegleges_hely.pkl')
uj.drop(columns=['bizonyitek']).assign(bizonyitek=uj.bizonyitek).to_csv('N030_telefonkonyv_vegleges_hely.csv.gz', index=False, compression='gzip')
uj['lat'] = pd.to_numeric(uj.lat, errors='coerce'); uj['lon'] = pd.to_numeric(uj.lon, errors='coerce')
koord = lambda D: D.lat.notna() & D.lon.notna()
ok29 = koord(V); ok30 = koord(uj); ok29h = koord(V29_HIBAS.assign(lat=pd.to_numeric(V29_HIBAS.lat, errors='coerce'), lon=pd.to_numeric(V29_HIBAS.lon, errors='coerce')))
d = np.hypot((uj.lat - V.lat) * 111000, (uj.lon - V.lon) * 75000)
valt = (d > 20) | (ok29 != ok30)
st = dict(kartya=len(KT), kartya_lokalizalt=int((KT.pontossag != 'nincs').sum()), kartya_pontossag=KT.pontossag.value_counts().to_dict(),
          szabaly_tetel=int(N.ix.nunique()), szabaly_mai_valtozott=int(S.mai_valtozott.sum()),
          telefonkonyv_tetel=len(uj), koordinatas_N029_hibas_tabla=int(ok29h.sum()), koordinatas_N029_javitva=int(ok29.sum()),
          koordinatas_N030=int(ok30.sum()), arany_N030=round(ok30.mean(), 4),
          uj_lokalizacio_N030=int((~ok29 & ok30).sum()), hely_valtozott_20m_felett=int(((d > 20) & ok29 & ok30).sum()),
          pontossag_N030=uj.pontossag[ok30].value_counts().to_dict())
S['hely_valtozott_20m'] = S.szabaly.map(lambda s: int(valt[N.ix[N.szabaly == s]].sum()))
S.to_csv('N030_rendszerszintu_javitasok.csv', index=False, encoding='utf-8-sig')
json.dump(st, open('N030_stat.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(st, ensure_ascii=False, indent=1))
print(S[['szabaly', 'tetel', 'mai_valtozott', 'korabban', 'pont_utana']].to_string())
print(KT[['kartya', 'korabeli_cim', 'mai_utca', 'hazszam', 'pontossag']].to_string())
