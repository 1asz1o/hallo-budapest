# N015a – a háztulajdonosi jegyzékek mint utcanév-konkordancia
# Az 1933-as házjegyzék minden házához tartozik mai utcanév és koordináta; az 1926-os, 1931-es és 1942-es jegyzék házai az 1933-ashoz vannak kötve.
# Így minden jegyzék minden utcaneve (az adott év alakjában) közvetlenül egy mai utcához és – házszámonként – egy házponthoz köthető.
# Ezt alkalmazzuk az N014 után még lokalizálatlan (vagy csak utcaszintű) telefonkönyvi tételekre.
import pandas as pd, numpy as np, re, collections, json, sys, unicodedata
sys.path.insert(0, '/home/claude/N010'); from n010_common import fold
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
def ukey(s):
    s = fold(str(s)).replace('cz', 'c'); s = re.sub(r'^(szam\s+)+', '', s); s = re.sub(r'[^a-z ]', ' ', s)
    s = re.sub(r'\b(utca|utcza|uteza|u|ut|ucca|korut|krt|ter|tere|rakpart|rkp|sor|koz|fasor|lejto|setany|dulo|lepcso|part|ntca|ulca)\b', ' ', s)
    return re.sub(r'\s+', '', s)
def tipus(s):
    s = unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode()
    for p, t in [(r'\b(ter|tere)\b', 'T'), (r'korut|krt', 'K'), (r'rakpart|rkp', 'R'), (r'(fa)?sor\b', 'S'), (r'\bkoz\b', 'Z'), (r'\b(ut|utja)\b', 'O')]:
        if re.search(p, s): return t
    return 'U'
def hn(x):
    m = re.match(r'\s*(\d+)', str(x or '')); return int(m.group(1)) if m else None
H = pd.read_csv(I + '048_haztulajdonosok_1933.csv', sep=';', dtype=str).drop_duplicates('haz_id')
H = H[H.mai_utca.notna() & H.lat.notna()].copy(); H['lat'] = H.lat.astype(float); H['lon'] = H.lon.astype(float)
H33 = H.set_index('haz_id')[['mai_utca', 'lat', 'lon', 'geo_pontossag']]
REC = []
REC.append(pd.DataFrame(dict(lista=1933, kor='1930_1949', ker=H.kerulet, utca=H.utca, hsz=H.hazszam.map(hn), mai=H.mai_utca, lat=H.lat, lon=H.lon, gp=H.geo_pontossag)))
for ev, f, sep, kor in [(1926, '177_haztulajdonosok_1926.csv', ';', '1930_elott'), (1931, '174_hazjegyzek_1931.csv', ';', '1930_1949'), (1942, '172_ingatlanok_1942.csv', ',', '1930_1949')]:
    d = pd.read_csv(I + f, sep=sep, dtype=str).drop_duplicates('haz_id')
    d = d[d.haz1933.isin(H33.index)]
    j = H33.loc[d.haz1933]
    REC.append(pd.DataFrame(dict(lista=ev, kor=kor, ker=d.kerulet.values, utca=d.utca.values, hsz=d.hazszam.map(hn).values, mai=j.mai_utca.values, lat=j.lat.values, lon=j.lon.values, gp=j.geo_pontossag.values)))
L = pd.concat(REC, ignore_index=True)
L['ker'] = L.ker.fillna('').str.strip().str.upper(); L['uk'] = L.utca.map(ukey) + '#' + L.utca.map(tipus)
L = L[L.gp.isin(['hazszam', 'hazszam_kozeli'])]
L = L[L.uk.str.split('#').str[0].str.len() >= 3]
# utcakulcs → mai utca (≥ 80%, ≥ 3 ház), korszakonként
g = L.groupby(['kor', 'ker', 'uk']).mai.agg(['size', lambda s: s.value_counts().index[0], lambda s: s.value_counts(normalize=True).iloc[0]])
g.columns = ['n', 'mai', 'sh']; KK = g[(g.n >= 3) & (g.sh >= .8)]
KONK = {k: v for k, v in KK.mai.items()}
# házszintű pont: (korszak, kerület, utcakulcs, házszám) → 1933-as ház koordinátája, ha egyértelmű
hz = L.dropna(subset=['hsz']).groupby(['kor', 'ker', 'uk', 'hsz'])[['lat', 'lon', 'mai']].agg(lambda s: s.iloc[0] if s.nunique() == 1 else None).dropna()
HZ = {k: (r.lat, r.lon, r.mai) for k, r in hz.iterrows()}
print('jegyzéktételek', len(L), 'konkordancia-kulcs', len(KONK), 'házkulcs', len(HZ))
# --- alkalmazás a telefonkönyvekre
A = pd.read_pickle('/home/claude/N014/out_feloldott.pkl')
A['uk2'] = A.utca_nyers.map(ukey) + '#' + A.utca_nyers.map(tipus)
def korok(r):   # a telefonkönyv korszaka → mely jegyzékkorszakok kulcsai érvényesek (1950: a belső kerületek számozása 1930–49 szerint)
    return ['1930_elott'] if r < 1930 else ['1930_1949']
# visszatartásos ellenőrzés: már lokalizált, mai utcával bíró telefonkönyvi tételeken mennyire egyezik a jegyzékből adódó mai utca
kn = A[A.mai.notna() & (A.ker != '')]
agree = tot = 0; dis = collections.Counter()
for r in kn.itertuples():
    for k in korok(r.ev):
        m = KONK.get((k, r.ker, r.uk2))
        if m:
            tot += 1; agree += m == r.mai
            if m != r.mai: dis[(r.ker, r.utca_nyers, m, r.mai)] += 1
            break
V = dict(osszevetett=tot, egyezo=agree, egyezes=round(agree / max(1, tot), 4))
print('ELLENŐRZÉS', V); print(dis.most_common(25))
pd.DataFrame([dict(kerulet=k[0], korabeli_alak=k[1], jegyzek_mai=k[2], telefonkonyv_mai=k[3], tetel=n) for k, n in dis.most_common()]).to_csv('N015_utkozesek_jegyzek_telefonkonyv.csv', sep=';', index=False)
# --- lefedettség: a még lokalizálatlan tételek kulcsa előfordul-e valamelyik jegyzékben?
un = A[A.pont_vegso.isin(['nincs', 'nincs_osm'])]
keys = set(zip(L.kor, L.ker, L.uk)); byl = L.groupby(['kor', 'ker', 'uk']).lista.agg(lambda s: tuple(sorted(set(s))))
hit = [(k, r.ker, r.uk2) in keys for r in un.itertuples() for k in korok(r.ev)]
print('lokalizálatlan', len(un), 'kulcsa jegyzékben', sum(hit))
c = collections.Counter(); 
for r in un.itertuples():
    k = (korok(r.ev)[0], r.ker, r.uk2)
    if k in byl.index: c[(byl[k], r.ev)] += 1
print(c.most_common(20))
