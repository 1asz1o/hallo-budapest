# N015b – a maradék lokalizálatlan tételek feloldása: (1) pontos névegyezés kis utcáknál, (2) OCR-torzult alakok a már ismert alakokhoz,
# (3) kerületjel nélküli tételek városszintű egyértelmű megfeleltetéssel. Mindhárom lépés visszatartásos próbával mérve.
import pandas as pd, numpy as np, re, collections, json, unicodedata, random
from rapidfuzz import fuzz, process
A = pd.read_pickle('/home/claude/N014/out_feloldott.pkl')
OSM = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv'
def fold(s): return unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode()
TYPEW = r'(utca|utcza|uteza|ucca|ntca|ulca|u|ut|utja|korut|krt|ter|tere|rakpart|rkp|sor|fasor|koz|lejto|setany|dulo|lepcso|part)'
def tipus(s):
    s = fold(s)
    for p, t in [(r'\b(ter|tere)\b', 'T'), (r'korut|\bkrt\b', 'K'), (r'rakpart|\brkp\b', 'R'), (r'(\b|erdo|fa)sor\b', 'S'), (r'\bkoz\b', 'Z'), (r'(\but|utja)\b', 'O')]:
        if re.search(p, s): return t
    return 'U'
def ukey(s):
    s = fold(s).replace('cz', 'c'); s = re.sub(r'[^a-z ]', ' ', s)
    s = re.sub(r'\b' + TYPEW + r'\b', ' ', s); s = re.sub(r'\s+', '', s)
    s = re.sub(r'(?<=[a-z]{4})(utca|utja|korut|fasor|rakpart)$', '', s); s = re.sub(r'erdosor$', 'erdo', s)   # összeírt típusszó (Felsőerdősor); a -ter végződést nem vágjuk (Mester, Eszter)
    return s
A['k'] = A.utca_nyers.map(ukey); A['t'] = A.utca_nyers.map(tipus); A['kt'] = A.k + '#' + A.t
A['g2'] = A.ker + '|' + A.kt
P = pd.read_csv(OSM, sep='\t', dtype=str, usecols=['@lat', '@lon', 'addr:street', 'addr:housenumber', 'addr:postcode'])
P['hn'] = pd.to_numeric(P['addr:housenumber'].str.extract(r'^(\d+)')[0], errors='coerce'); P = P.dropna(subset=['addr:street'])
P['lat'] = P['@lat'].astype(float); P['lon'] = P['@lon'].astype(float); P['mk'] = pd.to_numeric(P['addr:postcode'].str.extract(r'^1(\d\d)\d$')[0], errors='coerce')
HN = P.dropna(subset=['hn']).groupby('addr:street').hn.apply(lambda s: set(s.astype(int)))
PT = {(u, int(h)): (la, lo) for u, h, la, lo in zip(P['addr:street'], P.hn, P.lat, P.lon) if h == h}
PTK = {(u, int(h)): int(k) for u, h, k in zip(P['addr:street'], P.hn, P.mk) if h == h and k == k}
UK = P.dropna(subset=['mk']).groupby('addr:street').mk.apply(lambda s: set(s.astype(int)))
CEN = P.groupby('addr:street')[['lat', 'lon']].mean()
ST = json.load(open('/home/claude/N014/N014_stat.json')); ALLOW = {tuple(k.split('|')): set(v) for k, v in ST['megengedett_kerulet'].items()}
def kerok(kor, k, mai, hs):
    if not k or (kor, k) not in ALLOW: return True
    ks = {PTK[(mai, h)] for h in hs if (mai, h) in PTK} or UK.get(mai, set())
    return bool(ks & ALLOW[(kor, k)]) if ks else True
OK_ = collections.defaultdict(set)
for u in HN.index.union(CEN.index): OK_[ukey(u) + '#' + tipus(u)].add(u)
def unres(D): return D[D.mai.isna() & (D.k.str.len() >= 3)]
# ---------- (1) pontos névegyezés az OSM-mel (azonos kulcs és típus), kevés házszámnál is ----------
def exact(un):
    out = {}
    for g, s in un.groupby('g2'):
        ker, kt = g.split('|', 1)
        c = [m for m in OK_.get(kt, ()) if kerok(s.kor.iloc[0], ker, m, set(s.h.dropna().astype(int)))]
        if len(c) != 1: continue
        m = c[0]; hs = set(s.h.dropna().astype(int))
        if hs and m in HN and (not (hs & HN[m]) or (len(hs) >= 2 and len(hs & HN[m]) / len(hs) < .5)): continue   # a házszámok legalább fele legyen meg a mai utcán
        out[g] = m
    return out
# ---------- (2) OCR-változat: a még ismeretlen alak a már ismert (lokalizált) alakok egyikéhez ----------
def ocr(un, known):
    kk = known[known.k.str.len() >= 3].groupby('g2').agg(mai=('mai', lambda s: s.value_counts().index[0]), sh=('mai', lambda s: s.value_counts(normalize=True).iloc[0]),
                                                          n=('mai', 'size'), hs=('h', lambda s: set(s.dropna().astype(int))))
    kk = kk[(kk.n >= 3) & (kk.sh >= .8)]
    byker = collections.defaultdict(list)
    for g in kk.index: byker[g.split('|')[0]].append(g)
    out = {}
    for g, s in un.groupby('g2'):
        ker, kt = g.split('|', 1); key, tp = kt.split('#')
        if len(key) < 5: continue
        cand = [c for c in byker.get(ker, []) if c.split('#')[1] == tp]
        if not cand: continue
        keys = [c.split('|', 1)[1].split('#')[0] for c in cand]
        best = process.extract(key, keys, scorer=fuzz.ratio, limit=3)
        if not best or best[0][1] < 85: continue
        if len(best) > 1 and best[1][1] >= best[0][1] - 3 and kk.at[cand[best[1][2]], 'mai'] != kk.at[cand[best[0][2]], 'mai']: continue
        c = cand[best[0][2]]; m = kk.at[c, 'mai']; hs = set(s.h.dropna().astype(int))
        ref = kk.at[c, 'hs'] | HN.get(m, set())
        if len(hs) >= 2 and len(hs & ref) / len(hs) < .5: continue
        out[g] = m
    return out
# ---------- (3) kerületjel nélküli: a kulcs városszinten egyetlen mai utcára mutat (ismert tételek alapján), vagy a házszám dönt ----------
def kernelkul(un, known):
    kk = {kt: s.value_counts(normalize=True) for kt, s in known[known.k.str.len() >= 3].groupby('kt').mai}
    out = {}
    for g, s in un[un.ker == ''].groupby('g2'):
        kt = g.split('|', 1)[1]
        if kt not in kk: continue
        d = kk[kt]; d = d[d >= .05]
        if d.iloc[0] >= .95: out[g] = d.index[0]; continue
        hs = set(s.h.dropna().astype(int))                                  # több jelölt: amelyiken a házszámok megvannak (OSM), ha egyértelmű
        ok = [m for m in d.index if hs and len(hs & HN.get(m, set())) / len(hs) >= .8]
        if len(ok) == 1 and len(hs) >= 4 and len(hs & HN.get(ok[0], set())) / len(hs) >= .9: out[g] = ok[0]
    return out
# ---------- visszatartásos próba ----------
known = A[A.mai.notna() & (A.k.str.len() >= 3)]
gs = known.groupby('g2').size()
random.seed(15); hold = set(random.sample([g for g in gs[gs >= 5].index], 800))
truth = known[known.g2.isin(hold)].groupby('g2').mai.agg(lambda s: s.value_counts().index[0])
V = {}
for nm, fn, args in [('pontos_nev', exact, ()), ('ocr_valtozat', ocr, (known[~known.g2.isin(hold)],))]:
    H_ = known[known.g2.isin(hold)].copy()
    if nm == 'ocr_valtozat':        # OCR-próba: a visszatartott kulcsokat torzítjuk (egy betű csere/kiesés), hogy ne önmagukat találják meg
        rnd = random.Random(1)
        def torz(kt):
            k, t = kt.split('#'); i = rnd.randrange(len(k)); k = k[:i] + ('' if rnd.random() < .5 else 'x') + k[i + 1:]; return k + '#' + t
        mp = {g: g.split('|')[0] + '|' + torz(g.split('|', 1)[1]) for g in hold}; H_['g2'] = H_.g2.map(mp); inv = {v: k for k, v in mp.items()}
    pr = fn(H_, *args)
    if nm == 'ocr_valtozat': pr = {inv[g]: m for g, m in pr.items()}
    ok = sum(1 for g, m in pr.items() if m == truth[g])
    V[nm] = dict(feloldott=len(pr), helyes=ok, pontossag=round(ok / max(1, len(pr)), 3), hibak=[(g, pr[g], truth[g]) for g in pr if pr[g] != truth[g]][:10])
# kerület nélküli próba: visszatartott, kerülettel ismert tételek kerületjelét töröljük
H_ = known[known.g2.isin(hold)].copy(); H_['ker'] = ''; H_['g2'] = '|' + H_.kt
pr = kernelkul(H_, known[~known.g2.isin(hold)])
tr2 = known[known.g2.isin(hold)].assign(g3='|' + known.kt).groupby('g3').mai.agg(lambda s: s.value_counts().index[0])
ok = sum(1 for g, m in pr.items() if m == tr2.get(g)); V['kerulet_nelkul'] = dict(feloldott=len(pr), helyes=ok, pontossag=round(ok / max(1, len(pr)), 3))
print('ELLENŐRZÉS', json.dumps(V, ensure_ascii=False)[:1500])
# ---------- éles futás ----------
before = int(A.mai.isna().sum())
for kor in range(3):
    n0 = int(A.mai.isna().sum())
    for nm, fn in [('pontos_nev', lambda u: exact(u)), ('ocr_valtozat', lambda u: ocr(u, A[A.mai.notna() & (A.k.str.len() >= 3)])),
                   ('kerulet_nelkul', lambda u: kernelkul(u, A[A.mai.notna() & (A.k.str.len() >= 3)]))]:
        res = fn(unres(A))
        for g, m in res.items():
            mm = A.mai.isna() & (A.g2 == g); A.loc[mm, 'mai'] = m; A.loc[mm, 'mod'] = 'n015_' + nm
        print(kor, nm, len(res), int(A.mai.isna().sum()))
    if int(A.mai.isna().sum()) == n0: break
new = A['mod'].astype(str).str.startswith('n015')
def pont(mai, h):
    if h == h and (mai, int(h)) in PT: return PT[(mai, int(h))] + ('hazszam',)
    if h == h and HN.get(mai):
        hh = int(h); cc = [x for x in HN[mai] if x % 2 == hh % 2] or list(HN[mai]); b = min(cc, key=lambda x: abs(x - hh))
        return PT[(mai, b)] + ('hazszam_kozeli',)
    if mai in CEN.index: return (CEN.at[mai, 'lat'], CEN.at[mai, 'lon'], 'utca_kozep')
    return (None, None, 'nincs_osm')
pp = [pont(a, b) for a, b in zip(A.loc[new, 'mai'], A.loc[new, 'h'])]
A.loc[new, 'lat_uj'] = [p[0] for p in pp]; A.loc[new, 'lon_uj'] = [p[1] for p in pp]; A.loc[new, 'pont_uj'] = [p[2] for p in pp]
A['pont_vegso'] = np.where(new, A.pont_uj, A.pont_vegso)
# korábban „nincs_osm”-ként maradt tételek: ha a mai utca neve OSM-alakban másként szerepel (pl. kötőjel), egyeztetés név szerint
R = []
for y, g in A.groupby('ev'):
    R.append(dict(ev=y, budapest=len(g), N014_utan=int((~g.pont_vegso.isin(['nincs', 'nincs_osm']) | ~g['mod'].astype(str).str.startswith('n015')).sum() - ((g.pont_vegso.isin(['nincs', 'nincs_osm'])) & ~g['mod'].astype(str).str.startswith('n015')).sum()),
                  uj=int((~g.pont_vegso.isin(['nincs', 'nincs_osm'])).sum()), hazszam=int((g.pont_vegso == 'hazszam').sum())))
R = pd.DataFrame(R)
R['N014_%'] = (100 * (R.uj - [int(((g['mod'].astype(str).str.startswith('n015')) & ~g.pont_vegso.isin(['nincs', 'nincs_osm'])).sum()) for _, g in A.groupby('ev')]) / R.budapest).round(1)
R['uj_%'] = (100 * R.uj / R.budapest).round(1); R['hazszam_%'] = (100 * R.hazszam / R.budapest).round(1)
print(R[['ev', 'budapest', 'N014_%', 'uj_%', 'hazszam_%']].to_string(index=False))
S = dict(ellenorzes=V, n015_potolt=int(new.sum()), modszer=A.loc[new, 'mod'].value_counts().to_dict(), pontossag=A.loc[new, 'pont_uj'].value_counts().to_dict(), kotetenkent=R.to_dict('records'))
json.dump(S, open('N015_stat_b.json', 'w'), ensure_ascii=False, indent=1, default=int)
A.to_pickle('out_b.pkl')
rest = A[A.pont_vegso.isin(['nincs', 'nincs_osm']) & (A.k.str.len() >= 3)]
RL = rest.groupby('g2').agg(tetel=('ev', 'size'), evek=('ev', lambda s: ','.join(map(str, sorted(set(s))))), alak=('utca_nyers', lambda s: s.value_counts().index[0]),
                            hazszamok=('h', lambda s: ','.join(str(int(x)) for x in sorted(set(s.dropna()))[:10]))).sort_values('tetel', ascending=False).reset_index()
RL.to_csv('N015_maradek_utcak_b.csv', sep=';', index=False)
print('maradék', len(rest), 'csoport', len(RL), 'top100', RL.tetel.head(100).sum(), 'top300', RL.tetel.head(300).sum())
print(RL.head(50).to_string())
