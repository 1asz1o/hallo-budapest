# G007 – V. kerületi (1929) magánszemély-előfizetők követése a telefonkönyv-kötetekben (1906–1950)
# Cél: jelöltlista a játék próbaprofiljaihoz (G004). Névkulcs a V001 eljárásával (kulcs()), csak városszerte egyedi kulcsok.
# Bemenet: 05_geokodolas/*/…_geokodolt.csv; kimenet: G007_jeloltek_V_BELSO.csv (csak belső használatra), G007_stat.json
import csv, json, re, sys, unicodedata, collections, os
P = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/AI_BP_TELEFON/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/g007/out/'
os.makedirs(OUT, exist_ok=True)
F = {1906: '05_geokodolas/1906/068_BPTEL_1906-11_geokodolt.csv', 1917: '05_geokodolas/1917/075_BPTEL_1917_geokodolt.csv',
     1929: '05_geokodolas/035_BPTEL_1929-05_geokodolt.csv', 1936: '05_geokodolas/1936/077_BPTEL_1936_geokodolt.csv',
     1948: '05_geokodolas/1948/077_BPTEL_1948_geokodolt.csv', 1949: '05_geokodolas/1949/077_BPTEL_1949_geokodolt.csv',
     1950: '05_geokodolas/1950/077_BPTEL_1950_geokodolt.csv'}
STOP = set('dr ifj id ozv az es kir magy rt kft bt tars utoda neje kozp ne'.split())
GEN = set('magiar budapesti budapest orszagos elso magiarorszagi kiralii belvarosi hungaria pesti altalanos telefon uj nemzeti kozponti szekesfovarosi fovarosi'.split())
ORG = re.compile(r'(r\.?-?t\b|rt\.|kft|bank|társ|egyesület|intézet|vállalat|gyár|szövetkezet|iroda|hivatal|kórház|iskola|egylet|biztosító|'
                 r'részvény|testvérek|és fia|& |\bés\b.*\bés\b|kereskedés|üzlet|váll\b|\bco\b)', re.I)
def ascii_(s):
    s = unicodedata.normalize('NFKD', (s or '').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.replace('cz', 'c').replace('ss', 's').replace('y', 'i').replace('w', 'v').replace('th', 't')
def kulcs(nev):
    w = [x for x in re.split(r'[^a-z]+', ascii_((nev or '').split(',')[0])) if len(x) >= 2 and x not in STOP]
    return ' '.join(w[:3] if w and w[0] in GEN else w[:2])
def f(x, *k):
    for kk in k:
        v = x.get(kk)
        if v not in (None, ''): return v
    return ''
def betolt(ev):
    R = []
    with open(P + F[ev], encoding='utf-8-sig') as fh:
        for x in csv.DictReader(fh, delimiter=';'):
            t = x.get('type') or x.get('tipus') or 'fo'
            if t not in ('fo',): continue
            nev = f(x, 'nev', 'teljes_nev')
            if ev in (1906, 1917): nev = re.split(r'\s[–-]\s', nev)[0]
            teljes = f(x, 'teljes_nev', 'raw') or nev
            cim = f(x, 'cim') or (f(x, 'utca') + ' ' + f(x, 'hazszam', 'hsz')).strip()
            R.append(dict(ev=ev, nev=nev, k=kulcs(nev), teljes=teljes, ker=f(x, 'kerulet', 'kerulet_geo'), cim=cim,
                          mai=f(x, 'mai_utca', 'geo_mai_utca'), lat=f(x, 'lat', 'geo_lat'), lon=f(x, 'lon', 'geo_lon'),
                          jelleg=x.get('jelleg', ''), tip=x.get('elofizeto_tipus', ''), lakas=x.get('lakas', ''),
                          dr=x.get('dr', ''), id=f(x, 'id') or f"{ev}-{f(x,'oldal')}-{f(x,'szam')}"))
    return R
D = {ev: betolt(ev) for ev in F}
idx = {ev: collections.defaultdict(list) for ev in F}
for ev, R in D.items():
    for r in R:
        if r['k'] and ' ' in r['k']: idx[ev][r['k']].append(r)
cnt29 = collections.Counter(r['k'] for r in D[1929])
start = [r for r in D[1929] if r['ker'] == 'V' and r['tip'] == 'szemely' and r['k'] and ' ' in r['k'] and cnt29[r['k']] == 1
         and not ORG.search(r['nev'] + ' ' + r['jelleg'])]
EVEK = [1906, 1917, 1936, 1948, 1949, 1950]
sor = []; stat = collections.Counter()
for a in start:
    rec = {1929: a}; amb = []
    for ev in EVEK:
        c = idx[ev].get(a['k'], [])
        if len(c) == 1: rec[ev] = c[0]
        elif len(c) > 1:
            same = [x for x in c if x['mai'] and x['mai'] == a['mai']]
            if len(same) == 1: rec[ev] = same[0]
            else: amb.append(ev)
    evek = sorted(rec); n = len(evek)
    cimek = []
    for ev in evek:
        cm = (rec[ev]['mai'] or rec[ev]['cim']).strip()
        if cm and (not cimek or cimek[-1][1] != cm): cimek.append((ev, cm))
    nn = ascii_(a['nev'])
    sor.append(dict(kulcs=a['k'], nev_1929=a['nev'], foglalkozas_1929=a['jelleg'][:80], dr=a['dr'], lakas_1929=a['lakas'],
                    no=int(bool(re.search(r'n[eé]\b', a['nev'].split(',')[0]))), ozv=int('ozv' in nn),
                    kotetek=n, evek=' '.join(map(str, evek)), bizonytalan_evek=' '.join(map(str, amb)),
                    folytonos_1917_1950=int(all(e in rec for e in (1917, 1929, 1936, 1948))),
                    cimvaltas=len(cimek) - 1, cimutvonal=' → '.join(f'{e}: {c}' for e, c in cimek),
                    **{f'nev_{ev}': rec[ev]['teljes'][:90] if ev in rec else '' for ev in EVEK}))
    stat[n] += 1
sor.sort(key=lambda s: (-s['kotetek'], -s['cimvaltas']))
with open(OUT + 'G007_jeloltek_V_BELSO.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=list(sor[0]), delimiter=';'); w.writeheader(); w.writerows(sor)
S = dict(kotetenkenti_fotetel={ev: len(R) for ev, R in D.items()}, kiindulo_V_szemely_egyedi_kulcs=len(start),
         eloszlas_kotetszam={k: stat[k] for k in sorted(stat)},
         folytonos_1917_1950=sum(s['folytonos_1917_1950'] for s in sor),
         legalabb5_kotet=sum(s['kotetek'] >= 5 for s in sor),
         nok=sum(s['no'] for s in sor), ozvegyek=sum(s['ozv'] for s in sor), dr=sum(s['dr'] == '1' for s in sor),
         ev_szerinti_talalat={ev: sum(str(ev) in s['evek'].split() for s in sor) for ev in EVEK})
json.dump(S, open(OUT + 'G007_stat.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(S, ensure_ascii=False, indent=1))
