# N014a – alapállapot: kötetenként a lokalizált és a házszámszintű tételek aránya, és a lokalizálatlan címek utcanevei
import pandas as pd, json, re, collections, sys
sys.path.insert(0, '/home/claude/N010'); from n010_common import fold
G = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'
FN = {1906: '1906/068_BPTEL_1906-11_geokodolt.csv', 1917: '1917/075_BPTEL_1917_geokodolt.csv', 1929: '035_BPTEL_1929-05_geokodolt.csv', 1936: '1936/077_BPTEL_1936_geokodolt.csv',
      1945: '1945/196_BPTEL_1945_geokodolt.csv', 1946: '1946/196_BPTEL_1946_geokodolt.csv', 1947: '1947/196_BPTEL_1947_geokodolt.csv', 1948: '1948/077_BPTEL_1948_geokodolt.csv',
      1949: '1949/077_BPTEL_1949_geokodolt.csv', 1950: '1950/077_BPTEL_1950_geokodolt.csv'}
S = '/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/elofizetok_{}.json'
def ucim(c):
    c = str(c or '')
    c = re.sub(r'^\s*[IVXLÍ1l]{1,5}[\.,]\s*', '', c)
    m = re.match(r'^(.*?)(?:\s+|-)?(\d+)', c)
    return (m.group(1).strip(' ,.-'), int(m.group(2))) if m else (c.strip(' ,.-'), None)
def ukey(s):
    s = fold(s).replace('cz', 'c'); s = re.sub(r'[^a-z ]', ' ', s)
    s = re.sub(r'\b(utca|utcza|uteza|u|ut|ucca|korut|krt|ter|tere|rakpart|rkp|sor|koz|fasor|lejto|setany|dulo|lepcso|part|ntca|ulca)\b', ' ', s)
    return re.sub(r'\s+', '', s)
rows = []; ALL = []
for y, f in FN.items():
    d = pd.read_csv(G + f, sep=';', dtype=str, low_memory=False)
    if y == 1929:
        d = d.rename(columns={'geo_lat': 'lat', 'geo_lon': 'lon', 'geo_mai_utca': 'mai_utca'}); d['szakasz'] = d.telepules.eq('Budapest').map({True: 'budapest', False: 'kornyek'})
        d['cim'] = d.utca.fillna('') + ' ' + d.hazszam.fillna(''); d['teljes_nev'] = d.nev
    if 'szakasz' not in d: d['szakasz'] = 'budapest'
    d['pont'] = d.geo_pontossag.str.replace(r'\s*\(\d+\)', '', regex=True).fillna('nincs')
    b = d[d.szakasz == 'budapest']
    site = len(json.load(open(S.format(y)))['tetelek'])
    rows.append(dict(ev=y, tetel=len(d), budapest=len(b), kornyek=len(d) - len(b), lokalizalt=int((b.pont != 'nincs').sum()), hazszam=int((b.pont == 'hazszam').sum()),
                     hazszam_kozeli=int((b.pont == 'hazszam_kozeli').sum()), utcaszint=int(b.pont.isin(['utca_idogep', 'utca', 'utca_kozep']).sum()),
                     hely=int((b.pont == 'hely_kozelito').sum()), nincs=int((b.pont == 'nincs').sum()), honlapon=site,
                     kornyek_lokalizalt=int((d[d.szakasz != 'budapest'].pont != 'nincs').sum())))
    uc = [ucim(c) for c in d.cim]
    ALL.append(pd.DataFrame(dict(ev=y, id=d.get('id', pd.Series(range(len(d)))).values, szakasz=d.szakasz.values, ker=d.kerulet.values, cim=d.cim.values,
                                 utca_nyers=[u for u, _ in uc], hsz=[h for _, h in uc], uk=[ukey(u) for u, _ in uc], tel=d.szam.values,
                                 nev=d.teljes_nev.values, pont=d.pont.values, mai_utca=d.mai_utca.values, lat=d.lat.values, lon=d.lon.values)))
R = pd.DataFrame(rows)
for c in ['lokalizalt', 'hazszam', 'nincs']: R[c + '_%'] = (100 * R[c] / R.budapest).round(1)
print(R.to_string(index=False))
A = pd.concat(ALL, ignore_index=True)
A.to_pickle('/home/claude/N014/out_alap.pkl')
R.to_csv('/home/claude/N014/N014_alapallapot.csv', sep=';', index=False)
nb = A[(A.szakasz == 'budapest') & (A.pont == 'nincs')]
print('lokalizálatlan budapesti tétel', len(nb), '· ebből utcanév nélkül', int((nb.uk.str.len() < 3).sum()))
top = nb[nb.uk.str.len() >= 3].groupby(['uk']).agg(n=('ev', 'size'), evek=('ev', lambda s: ','.join(str(x) for x in sorted(set(s)))), pelda=('utca_nyers', lambda s: s.value_counts().index[0])).sort_values('n', ascending=False)
print('különböző utcakulcs', len(top)); print('top 100 lefedi', top.n.head(100).sum(), '· top 300', top.n.head(300).sum())
print(top.head(60).to_string())
