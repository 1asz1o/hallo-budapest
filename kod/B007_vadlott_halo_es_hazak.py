"""B007 – A büntetőügyi adatok első két hálózati lépése (B006 terv 1–2.):
  1. vádlott-társ háló (ügy–személy kétmódusú háló, személyazonosítás az adatbázison belül)
  2. ház mint híd: a vádlottak lakóházai és tulajdonosaik (1926 / 1931 / 1933 jegyzék), vegyes házak (1917-es telefon-előfizetők)
Bemenet: B003 táblák, 12_ingatlan_cimtar, 05_geokodolas/1917. Kimenet: out/ (csv, json, png)."""
import csv, json, math, random, re, sys, collections, statistics
sys.path.insert(0, '/home/claude/bunugy')
from B003_geokod import nkey, hnum, deacc, ker_rom
OUT = '/home/claude/b007/out'; import os; os.makedirs(OUT, exist_ok=True)
SRC = '/home/claude/bunugy/out'; ING = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar'
GEO = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas'
random.seed(1)

S = list(csv.DictReader(open(f'{SRC}/B003_ugy_szemely_geo.csv', encoding='utf-8-sig')))
U = {r['id']: r for r in csv.DictReader(open(f'{SRC}/B003_ugy.csv', encoding='utf-8-sig'))}
for r in S:
    r['e'] = int(r['ev']) if r['ev'].isdigit() else 0
    r['szev'] = int(r['szuletesi_ev_becsult']) if r['szuletesi_ev_becsult'].lstrip('-').isdigit() else None

def nevkulcs(n):
    n = deacc(re.sub(r'\(.*?\)|\bdr\.?|\bifj\.?|\bid\.?|\bözv\.?|\bés társa[i]?\b|\bés tsa\b', ' ', n.lower()))
    t = re.findall(r'[a-z]+', n)
    return ' '.join(t[:3]) if len(t) >= 2 else ''

def km(a, b):
    return 6371 * math.hypot(math.radians(b[1] - a[1]) * math.cos(math.radians(47.5)), math.radians(b[0] - a[0]))

FOG = [('ipari munkás, segéd', r'munkás|segéd|lakatos|esztergály|szerelő|kovács|asztalos|nyomdász|szedő|cipész|szabó|kőműves|ács|festő|bádogos|vasöntő|gépész|kazán|fűtő|napszámos|kocsis|sofőr|soffőr'),
       ('tanító, tanár', r'tanító|tanár|tanárnő|tanítónő'),
       ('hivatalnok, tisztviselő', r'hivatalnok|tisztviselő|könyvelő|irodai|titkár|pénztáros|díjnok|ügynök'),
       ('kereskedő, iparos (önálló)', r'kereskedő|mester|vendéglős|kocsmáros|gyáros|tulajdonos|vállalkozó'),
       ('újságíró, író, művész', r'újságíró|hírlapíró|író|szerkesztő|művész|színész|zenész|festőművész'),
       ('jogász, orvos, mérnök', r'ügyvéd|orvos|mérnök|gyógyszerész|jogász|bíró|ügyész'),
       ('katona, rendőr', r'katona|tiszt\b|őrmester|rendőr|csendőr|honvéd|vöröskatona|vörösőr|hadnagy|százados'),
       ('vasutas, postás, közalkalmazott', r'vasut|máv|posta|villamos|kalauz|altiszt|szolga|közalkalmazott'),
       ('háztartás, cseléd', r'háztartás|cseléd|szakácsnő|mosónő|varrónő|házvezető|nélküli')]
def fogcsop(f):
    f = f.lower()
    if not f or 'védett' in f: return ''
    for k, rx in FOG:
        if re.search(rx, f): return k
    return 'egyéb'

def kor(e):
    return '1919–1920' if 1919 <= e <= 1920 else ('1945–1949' if 1945 <= e <= 1949 else ('1921–1944' if 1921 <= e <= 1944 else ''))

res = {}
# ---------------------------------------------------------------- 1. személyazonosítás a BFL-en belül
# azonos személy: azonos névkulcs ÉS (azonos utca+házszám VAGY becsült születési év ±1) ÉS ugyanabban az időszakban
pid = {}; P = collections.defaultdict(list)   # személy -> rekordindexek
idx_cim = {}; idx_szev = collections.defaultdict(list)
for i, r in enumerate(S):
    if not kor(r['e']): continue
    nk = nevkulcs(r['nev'])
    if not nk or nk.startswith('ismeretlen'): continue
    k_cim = (kor(r['e']), nk, nkey(r['utca']), hnum(r['hazszam'])) if r['cim_szint'] == 'hazszam' else None
    hit = None
    if k_cim and k_cim in idx_cim: hit = idx_cim[k_cim]
    if hit is None and r['szev'] is not None:
        for (sz, p) in idx_szev[(kor(r['e']), nk)]:
            if abs(sz - r['szev']) <= 1: hit = p; break
    if hit is None: hit = len(P)
    pid[i] = hit; P[hit].append(i)
    if k_cim: idx_cim[k_cim] = hit
    if r['szev'] is not None: idx_szev[(kor(r['e']), nk)].append((r['szev'], hit))
tobb_ugy = collections.Counter(kor(S[v[0]]['e']) for v in P.values() if len({S[i]['id'] for i in v}) >= 2)
res['szemely_azonositas'] = {'szemely': len(P), 'tobb_ugyben': dict(tobb_ugy),
                             'szabaly': 'azonos névkulcs (első 3 névelem) és azonos utca+házszám vagy becsült születési év ±1, időszakon belül'}

# ---------------------------------------------------------------- 2. ügy–személy háló, komponensek
for K in ('1919–1920', '1945–1949', '1921–1944'):
    ugy_sz = collections.defaultdict(set); sz_ugy = collections.defaultdict(set)
    for i, p in pid.items():
        if kor(S[i]['e']) != K: continue
        ugy_sz[S[i]['id']].add(p); sz_ugy[p].add(S[i]['id'])
    # union-find a kétmódusú hálón
    par = {}
    def f(x):
        while par.setdefault(x, x) != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for u, ps in ugy_sz.items():
        for p in ps: par[f(('p', p))] = f(('u', u))
    comp = collections.defaultdict(lambda: [set(), set()])
    for u in ugy_sz: comp[f(('u', u))][0].add(u)
    for p in sz_ugy: comp[f(('p', p))][1].add(p)
    sizes = sorted(((len(c[1]), len(c[0])) for c in comp.values()), reverse=True)
    tobbes = [c for c in comp.values() if len(c[1]) >= 2]
    big = max(comp.values(), key=lambda c: len(c[1]))
    big_ugy = sorted(big[0])
    res[f'legnagyobb_komponens_{K}'] = {'szemely': len(big[1]), 'ugy': len(big[0]),
        'evek': collections.Counter(U[u]['ev'] for u in big_ugy).most_common(6),
        'kategoria': collections.Counter(U[u]['kategoria'] for u in big_ugy).most_common(4),
        'leiras_minta': [U[u]['leiras'][:90] for u in big_ugy if U[u]['leiras']][:6],
        'osszekoto_szemelyek': collections.Counter(S[P[p][0]]['nev'] for p in big[1] if len(sz_ugy[p]) >= 3).most_common(12)}
    res[f'halo_{K}'] = {'ugy': len(ugy_sz), 'szemely': len(sz_ugy), 'komponens': len(comp),
                        'tobbszemelyes_komponens': len(tobbes),
                        'legnagyobb_komponensek_(szemely,ugy)': sizes[:10],
                        'tobb_ugyet_osszekoto_komponens': sum(1 for c in comp.values() if len(c[0]) >= 2),
                        'izolalt_egyszemelyes': sum(1 for c in comp.values() if len(c[1]) == 1)}

# ---------------------------------------------------------------- 3. a közös perek térbeli és foglalkozási összetartása (permutációs teszt)
def per_meres(K):
    ugyek = collections.defaultdict(list)
    for i, r in enumerate(S):
        if kor(r['e']) == K: ugyek[r['id']].append(i)
    multi = {u: v for u, v in ugyek.items() if len(v) >= 2}
    def mer(csoportok):
        d = []; hz = 0; hzn = 0; fg = 0; fgn = 0
        for v in csoportok:
            g = [(float(S[i]['lon']), float(S[i]['lat'])) for i in v if S[i]['lat']]
            for a in range(len(g)):
                for b in range(a + 1, len(g)): d.append(km(g[a], g[b]))
            h = [(nkey(S[i]['utca']), hnum(S[i]['hazszam'])) for i in v if S[i]['cim_szint'] == 'hazszam']
            for a in range(len(h)):
                for b in range(a + 1, len(h)): hzn += 1; hz += h[a] == h[b]
            fo = [fogcsop(S[i]['foglalkozas']) for i in v]; fo = [x for x in fo if x and x != 'egyéb']
            for a in range(len(fo)):
                for b in range(a + 1, len(fo)): fgn += 1; fg += fo[a] == fo[b]
        return (statistics.median(d) if d else None, len(d), hz / hzn if hzn else None, hzn, fg / fgn if fgn else None, fgn)
    # csak a 2–9 fős perek (a nagy tömegperek torzítanának)
    cs = [v for v in multi.values() if 2 <= len(v) <= 9]
    obs = mer(cs)
    # nullmodell: a vádlottakat az azonos évi, azonos méretű perek között keverjük
    pool = collections.defaultdict(list)
    for v in cs:
        for i in v: pool[S[i]['e']].append(i)
    sims = []
    for _ in range(50):
        sh = {e: random.sample(l, len(l)) for e, l in pool.items()}; pos = collections.Counter(); ncs = []
        for v in cs:
            e = S[v[0]]['e']; ncs.append(sh[e][pos[e]:pos[e] + len(v)]); pos[e] += len(v)
        sims.append(mer(ncs))
    def ms(j):
        xs = [s[j] for s in sims if s[j] is not None]; return round(statistics.mean(xs), 4) if xs else None
    return {'per_2_9_fo': len(cs), 'tomegper_10plusz': sum(1 for v in multi.values() if len(v) >= 10),
            'tav_median_km': round(obs[0], 3) if obs[0] is not None else None, 'tav_parok': obs[1], 'tav_median_km_veletlen': ms(0),
            'azonos_haz_arany': round(obs[2], 4) if obs[2] is not None else None, 'haz_parok': obs[3], 'azonos_haz_veletlen': ms(2),
            'azonos_foglcsop_arany': round(obs[4], 4) if obs[4] is not None else None, 'fogl_parok': obs[5], 'azonos_foglcsop_veletlen': ms(4)}
res['kozos_perek_osszetartas'] = {K: per_meres(K) for K in ('1919–1920', '1921–1944', '1945–1949')}

# foglalkozási összetétel (1919–20 vádlottak, minden ügy)
res['foglalkozas_1919_1920'] = collections.Counter(fogcsop(r['foglalkozas']) or 'nincs adat' for r in S if kor(r['e']) == '1919–1920').most_common()

# legnagyobb tömegperek 1919–20 (jelzet, létszám, jogcím, leírás eleje, leggyakoribb utca és foglalkozás)
tp = collections.defaultdict(list)
for i, r in enumerate(S):
    if kor(r['e']) == '1919–1920': tp[r['id']].append(i)
top = sorted(tp.items(), key=lambda x: -len(x[1]))[:15]
res['tomegperek_1919_1920'] = [{'jelzet': U[u]['jelzet'], 'url': U[u]['url'], 'vadlott': len(v),
    'jogcim': collections.Counter(S[i]['jogcim'] for i in v).most_common(1)[0][0][:60],
    'leiras': U[u]['leiras'][:120],
    'top_fogl': collections.Counter(fogcsop(S[i]['foglalkozas']) for i in v if fogcsop(S[i]['foglalkozas'])).most_common(3),
    'top_ker': collections.Counter(S[i]['kerulet_geo'] for i in v if S[i]['kerulet_geo']).most_common(3),
    'geokodolt': sum(1 for i in v if S[i]['lat'])} for u, v in top]

# ---------------------------------------------------------------- 4. ház mint híd
def ingatlan(f, kc, uc, hc, tc, nc, ev):
    D = {}
    for r in csv.DictReader(open(f'{ING}/{f}', encoding='utf-8-sig'), delimiter=';'):
        if r['tetel_tipus'] != 'ingatlan': continue
        h = hnum(r[hc]); k = nkey(r[uc])
        if h is None or not k: continue
        t = r[tc]
        t = {'maganszemely': 'magan', 'hazaspar': 'magan', 'tulajdonostarsak': 'magan', 'hagyatek': 'magan',
             'fovaros': 'kozt', 'allam': 'kozt', 'egyhazi': 'kozt', 'egyesulet': 'kozt'}.get(t, t)
        D.setdefault((ker_rom(r[kc]), k, h), (t, r[nc][:80], r['haz_id'], ev))
    return D
I26 = ingatlan('177_haztulajdonosok_1926.csv', 'kerulet', 'utca', 'hazszam', 'tulajdonos_tipus', 'tulajdonos_nev', 1926)
I31 = ingatlan('174_hazjegyzek_1931.csv', 'kerulet', 'utca', 'hazszam', 'tulajdonos_tipus', 'tulajdonos_nev', 1931)
I33 = ingatlan('048_haztulajdonosok_1933.csv', 'kerulet', 'utca', 'hazszam', 'tulajdonos_tipus', 'tulajdonos_nev', 1933)
# kerület nélküli index (csak egyértelmű utca+házszám)
def nokr(D):
    c = collections.defaultdict(list)
    for (kr, k, h), v in D.items(): c[(k, h)].append(v)
    return {k: v[0] for k, v in c.items() if len(v) == 1}
N26, N31, N33 = nokr(I26), nokr(I31), nokr(I33)
def haz(r):
    k, h = nkey(r['utca']), hnum(r['hazszam'])
    kr = ker_rom(r['kerulet']) or r['kerulet_geo']
    for D, N in ((I26, N26), (I31, N31), (I33, N33)):
        if (kr, k, h) in D: return D[(kr, k, h)]
        if (k, h) in N: return N[(k, h)]
    return None
# 1917-es előfizetők címei (vegyes ház)
T17 = collections.Counter()
for r in csv.DictReader(open(f'{GEO}/1917/075_BPTEL_1917_geokodolt.csv', encoding='utf-8-sig'), delimiter=';'):
    k, h = nkey(r.get('utca', '')), hnum(r.get('hsz', ''))
    if k and h is not None: T17[(k, h)] += 1
hb = collections.Counter(); htip = collections.defaultdict(collections.Counter); hazak = collections.defaultdict(list)
for r in S:
    K = kor(r['e'])
    if K not in ('1919–1920', '1921–1944') or r['cim_szint'] != 'hazszam': continue
    hb[(K, 'cimes')] += 1
    x = haz(r)
    if not x: continue
    hb[(K, 'hazhoz_kotve')] += 1; htip[(K, r['kategoria'])][x[0]] += 1; htip[(K, 'mind')][x[0]] += 1
    hazak[(K, x[2])].append(r)
res['haz_hid_lefedes'] = {f'{a}|{b}': v for (a, b), v in sorted(hb.items())}
res['haz_tulajdonostipus'] = {f'{a}|{b}': dict(v) for (a, b), v in sorted(htip.items())}
# alapeloszlás: a jegyzékek összes háza (1931) tulajdonostípus szerint
res['alap_tulajdonostipus_1931'] = dict(collections.Counter(v[0] for v in I31.values()))
res['alap_tulajdonostipus_1926'] = dict(collections.Counter(v[0] for v in I26.values()))
# házak, ahol több 1919–20-as vádlott lakott
hk = sorted(((len(v), k[1]) for k, v in hazak.items() if k[0] == '1919–1920'), reverse=True)
res['tobb_vadlottas_hazak_1919_1920'] = {'haz': len([1 for n, _ in hk if n >= 2]), 'haz_5plusz': len([1 for n, _ in hk if n >= 5]),
                                         'vadlott_ezekben': sum(n for n, _ in hk if n >= 2), 'osszes_haz': len(hk)}
toph = []
for n, hid in hk[:12]:
    rr = hazak[('1919–1920', hid)]; x = haz(rr[0])
    toph.append({'cim': f"{rr[0]['kerulet_geo']}. {rr[0]['utca']} {rr[0]['hazszam']}", 'vadlott': n, 'ugy': len({r['id'] for r in rr}),
                 'tulajdonos_tipus': x[0], 'tulajdonos': x[1], 'jegyzek': x[3],
                 'fogl': collections.Counter(fogcsop(r['foglalkozas']) for r in rr if fogcsop(r['foglalkozas'])).most_common(2),
                 'elofizeto_1917': T17.get((nkey(rr[0]['utca']), hnum(rr[0]['hazszam'])), 0)})
res['legsurubb_hazak_1919_1920'] = toph
# vegyes házak: 1919–20-as vádlott és 1917-es telefon-előfizető ugyanabban a házban
vh = collections.Counter()
for r in S:
    if kor(r['e']) != '1919–1920' or r['cim_szint'] != 'hazszam': continue
    vh['vadlott_cimes'] += 1
    if T17.get((nkey(r['utca']), hnum(r['hazszam'])), 0): vh['elofizetos_hazban'] += 1
res['vegyes_hazak_1919_1920'] = dict(vh)
json.dump(res, open(f'{OUT}/B007_eredmenyek.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)

# élek és csomópontok fájlba (a későbbi egységes entitásgráfhoz)
with open(f'{OUT}/B007_el_vadlott_ugy.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['szemely_id', 'ugy_id', 'jelzet', 'ev', 'kategoria', 'nev', 'foglalkozas', 'lakcim', 'lat', 'lon', 'bizonyossag'])
    for i, p in sorted(pid.items()):
        r = S[i]; w.writerow([f'BV{p:06d}', r['id'], U[r['id']]['jelzet'], r['ev'], r['kategoria'], r['nev'], r['foglalkozas'], r['lakcim_nyers'], r['lat'], r['lon'], 1.0])
with open(f'{OUT}/B007_el_vadlott_haz.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['szemely_id', 'ugy_id', 'ev', 'haz_id', 'jegyzek_ev', 'tulajdonos_tipus', 'tulajdonos', 'bizonyossag'])
    for i, p in sorted(pid.items()):
        r = S[i]
        if r['cim_szint'] != 'hazszam' or kor(r['e']) not in ('1919–1920', '1921–1944'): continue
        x = haz(r)
        if x: w.writerow([f'BV{p:06d}', r['id'], r['ev'], x[2], x[3], x[0], x[1], 0.95 if x[3] == 1926 else 0.75])
print(json.dumps({k: res[k] for k in ['szemely_azonositas', 'halo_1919–1920', 'halo_1945–1949', 'halo_1921–1944', 'kozos_perek_osszetartas',
                                      'haz_hid_lefedes', 'haz_tulajdonostipus', 'alap_tulajdonostipus_1931', 'alap_tulajdonostipus_1926',
                                      'tobb_vadlottas_hazak_1919_1920', 'vegyes_hazak_1919_1920']}, ensure_ascii=False, indent=0, default=list))
