"""B012 – A két világháború közötti gazdasági elit az 1945–1949-es (és 1950–1956-os) büntetőperekben.

Elit = aki 1920–1944 között közjegyzői cégjegyzési okiratban cég nevében jegyzőként szerepel
(164_kj_kapcsolatok.csv), illetve egyéni cég tulajdonosaként saját nevén.
Párosítás: név (vezetéknév + első utónév). Megbízhatóság:
  'cim'    – a név mellett a lakcím (utca + házszám) is egyezik
  'ritka'  – a név ritka: a telefonkönyvekben (1929, 1936, 1947, 1948) legfeljebb 1 címen fordul elő,
             és a korszak vádlottjai között legfeljebb 2 személynél
  'gyakori'– minden más névegyezés (az elemzésből kimarad)
Ellenőrzés: a 'ritka' egyezéseknél a kerület egyezése a véletlen párosításhoz képest.

Használat: python B012_elit_perek.py <B003_ugy_szemely_geo.csv> <B003_ugy.csv> <AI_BP_TELEFON gyökér> <B011_parositas.py mappa> <kimenet>
"""
import csv, os, re, sys, json, random, collections, importlib.util

SRC, UGY, ROOT, B011DIR, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
# a B011 névkulcs- és címfüggvényeinek újrahasznosítása (a modul betöltése nélkül futtatva)
src = open(os.path.join(B011DIR, 'B011_parositas.py'), encoding='utf-8').read()
src = src.split('# ---------------------------------------------------------------- források')[0]
ns = {}; exec(compile(src.replace('SRC, ROOT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]', 'SRC=ROOT=OUT="."')
                       .replace('os.makedirs(OUT, exist_ok=True)', ''), 'B011', 'exec'), ns)
nkey, locs, same_loc, split_addr, deacc = ns['nkey'], ns['locs'], ns['same_loc'], ns['split_addr'], ns['deacc']

ROM = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11, 'xii': 12, 'xiii': 13, 'xiv': 14,
       'xv': 15, 'xvi': 16, 'xvii': 17, 'xviii': 18, 'xix': 19, 'xx': 20, 'xxi': 21, 'xxii': 22}
def ker(addr):
    m = re.search(r'budapest\s*,?\s*([ivx]+)\b', deacc(addr or ''))
    return ROM.get(m.group(1)) if m else None
def strip_bp(a):
    a = re.sub(r'^\s*(Budapest|Bp\.?)\s*,?\s*', '', a or '', flags=re.I)
    return re.sub(r'^[IVX]+\s*\.?\s*(ker\.?)?\s*,?\s*', '', a)

# ---------------------------------------------------------------- elit
E = {}
for r in csv.DictReader(open(os.path.join(ROOT, '10_halozat', '164_kj_kapcsolatok.csv'), encoding='utf-8-sig')):
    k = nkey(r['szemely'])
    if not k: continue
    e = E.setdefault(k, dict(nev=r['szemely'], cegek=collections.Counter(), szerep=collections.Counter(), evek=set(), lak=set(),
                             ker=set(), statusz=collections.Counter(), tipus=collections.Counter()))
    e['evek'].add(int(r['ev']))
    if r['ceg']: e['cegek'][r['ceg']] += 1; e['tipus'][r['ceg_tipus']] += 1
    sz = r['szerep'] or ('saját cég' if not r['ceg'] else 'képviselő')
    sz = {'képv.': 'képviselője', 'ig.tagja': 'igazgatósági tagja', 'ig. tagja': 'igazgatósági tagja', 'ig tagja': 'igazgatósági tagja'}.get(sz, sz)
    e['szerep'][sz] += 1
    if r['statusz']: e['statusz'][r['statusz']] += 1
    if r['lakhely']:
        st, hs = split_addr(strip_bp(r['lakhely']))
        e['lak'] |= locs((st, hs))
        if ker(r['lakhely']): e['ker'].add(ker(r['lakhely']))
def elit_reteg(e):
    if e['tipus'].get('rt') and (e['szerep'].get('igazgatósági tagja') or e['szerep'].get('igazgatója') or e['szerep'].get('ügyvezetője')):
        return 'rt. igazgatóság'
    if e['tipus'].get('rt') or e['tipus'].get('kft'): return 'rt./kft. cégjegyző'
    if e['cegek']: return 'egyéb cég jegyzője (szövetkezet, kkt., egyéni cég)'
    return 'egyéni cégtulajdonos (saját néven)'
for e in E.values(): e['reteg'] = elit_reteg(e); e['utolso'] = max(e['evek'])
print('elit személy', len(E), collections.Counter(e['reteg'] for e in E.values()))

# ---------------------------------------------------------------- névgyakoriság a telefonkönyvekben
G = os.path.join(ROOT, '05_geokodolas')
gyak = collections.defaultdict(set)
for ev, f in [(1929, '035_BPTEL_1929-05_geokodolt.csv'), (1936, '1936/077_BPTEL_1936_geokodolt.csv'),
              (1947, '1947/196_BPTEL_1947_geokodolt.csv'), (1948, '1948/077_BPTEL_1948_geokodolt.csv')]:
    for r in csv.DictReader(open(os.path.join(G, f), encoding='utf-8-sig'), delimiter=';'):
        nm = (r.get('nev') or '').split(',')[0]; k = nkey(nm)
        if k: gyak[k].add((ev, deacc(r.get('cim') or r.get('utca') or '')[:25]))
def tk_cimek(k):  # a legtöbb címet adó év címszáma
    c = collections.Counter(ev for ev, _ in gyak.get(k, ()))
    return max(c.values()) if c else 0

# ---------------------------------------------------------------- vádlottak, vádtípus
leiras = {}
for r in csv.DictReader(open(UGY, encoding='utf-8-sig')): leiras[r['id']] = r['leiras']
def vad(jog, lei):
    s = (jog + ' ' + lei).lower()
    if re.search(r'árdrág|közellát|feketéz|valut|deviza|üzérked|árurejt|szabotázs|gazdasági|zárolt|beszolgáltat|jegyrendszer', s): return 'gazdasági (árdrágítás, közellátás, deviza, szabotázs)'
    if re.search(r'1946\.?\s*vii|demokratikus államrend|köztársaság', s): return 'a demokratikus államrend elleni (1946:VII.)'
    if re.search(r'igazol|1080/1945', s): return 'igazolási eljárás'
    if re.search(r'81/1945|háborús|népellenes|népbíró|\b1[13579]\.\s*\d|\b1[13579]\.\d', s): return 'háborús és népellenes bűntett (népbíróság)'
    return 'egyéb'
V = []
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')):
    if not r['ev'].isdigit() or 'védett' in r['nev']: continue
    e = int(r['ev'])
    if not 1945 <= e <= 1956: continue
    k = nkey(r['nev'])
    if not k: continue
    V.append(dict(r=r, ev=e, kor='1945–1949' if e <= 1949 else '1950–1956', k=k, vad=vad(r['jogcim'], leiras.get(r['id'], '')),
                  lk=locs((r['utca'], r['hazszam']), (r['geo_mai_utca'], r['hazszam'])) if r['cim_szint'] == 'hazszam' else set(),
                  ker=int(r['kerulet']) if r['kerulet'].isdigit() else None))
vgyak = collections.defaultdict(set)
for v in V: vgyak[(v['kor'], v['k'])].add((v['r']['szuletesi_hely'], v['r']['foglalkozas'][:10]))
print('vádlott név', len(V), collections.Counter(v['kor'] for v in V))

# ---------------------------------------------------------------- párosítás
M = []
for v in V:
    e = E.get(v['k'])
    if not e or e['utolso'] < 1930: continue
    if v['lk'] and e['lak'] and same_loc(v['lk'], e['lak']): biz = 'cim'
    elif tk_cimek(v['k']) <= 1 and len(vgyak[(v['kor'], v['k'])]) <= 2: biz = 'ritka'
    else: biz = 'gyakori'
    M.append(dict(v=v, e=e, biz=biz))
print('egyezés', collections.Counter((m['v']['kor'], m['biz']) for m in M))

# kerület-próba: ritka/gyakori egyezés vs. véletlen pár
def kerproba(ms):
    pairs = [(m['v']['ker'], m['e']['ker']) for m in ms if m['v']['ker'] and m['e']['ker']]
    if len(pairs) < 20: return None
    obs = sum(1 for a, b in pairs if a in b) / len(pairs)
    random.seed(12); A = [a for a, _ in pairs]; B = [b for _, b in pairs]; s = 0
    for _ in range(200):
        random.shuffle(A); s += sum(1 for a, b in zip(A, B) if a in b) / len(pairs)
    return dict(n=len(pairs), azonos_kerulet=round(100 * obs, 1), veletlen=round(100 * s / 200, 1))

# ---------------------------------------------------------------- összesítés
R = {'elit_szemely': len(E), 'elit_reteg': dict(collections.Counter(e['reteg'] for e in E.values())), 'korszak': {}}
def egyedi(ms): return {id(m['e']) for m in ms}
for K in ('1945–1949', '1950–1956'):
    vk = [v for v in V if v['kor'] == K]
    mk = [m for m in M if m['v']['kor'] == K]
    jo = [m for m in mk if m['biz'] in ('cim', 'ritka')]
    d = dict(vadlott_nevvel=len(vk), egyezes={b: len([m for m in mk if m['biz'] == b]) for b in ('cim', 'ritka', 'gyakori')},
             kerulet_proba={'ritka': kerproba([m for m in mk if m['biz'] == 'ritka']), 'gyakori': kerproba([m for m in mk if m['biz'] == 'gyakori'])},
             elit_szemely_perben=len(egyedi(jo)))
    # a kortárs (1935 után is aktív) elit hány %-a kerül perbe – rétegenként
    akt = [e for e in E.values() if e['utolso'] >= 1935]
    rk = {}
    for rt in sorted(set(e['reteg'] for e in akt)):
        base = [e for e in akt if e['reteg'] == rt]
        # csak a ritka nevűek között: ott a párosítás megbízható
        base_r = [e for e in base if tk_cimek(nkey(e['nev'])) <= 1]
        hit = egyedi([m for m in jo if m['e']['reteg'] == rt])
        hit_r = {id(e) for e in base_r} & hit
        rk[rt] = dict(aktiv=len(base), ritka_nevu=len(base_r), perben=len(hit_r), arany=round(100 * len(hit_r) / len(base_r), 2) if base_r else None)
    d['reteg_perben'] = rk
    # vádtípus: elit vs. mindenki
    allv = collections.Counter(v['vad'] for v in vk); elv = collections.Counter(m['v']['vad'] for m in jo)
    d['vadtipus'] = {t: dict(mindenki=round(100 * allv[t] / len(vk), 1), elit=round(100 * elv[t] / max(1, len(jo)), 1), elit_n=elv[t]) for t in allv}
    d['evek'] = {y: dict(mindenki=sum(1 for v in vk if v['ev'] == y), elit=sum(1 for m in jo if m['v']['ev'] == y)) for y in sorted({v['ev'] for v in vk})}
    cg = collections.Counter()
    for m in jo:
        for c in m['e']['cegek']: cg[c] += 1
    d['cegek_top'] = cg.most_common(25)
    R['korszak'][K] = d

# ---------------------------------------------------------------- kontroll és pontosság
# (a) kontrollcsoport: az 1936-os telefonkönyv elitbe nem tartozó, ritka nevű magánszemélyei – ugyanazzal a szabállyal
tk36 = set()
for r in csv.DictReader(open(os.path.join(G, '1936/077_BPTEL_1936_geokodolt.csv'), encoding='utf-8-sig'), delimiter=';'):
    nm = (r.get('nev') or '').split(',')[0]
    if r.get('tipus') != 'fo' or re.search(r'\b(rt|kft|bt|szövetkezet|egyesület|társaság|gyár|bank|iroda|és)\b', nm.lower()): continue
    k = nkey(nm)
    if k and k not in E and tk_cimek(k) <= 1: tk36.add(k)
vkeys = collections.defaultdict(set)
for v in V: vkeys[v['kor']].add(v['k'])
for K in ('1945–1949', '1950–1956'):
    hit = [k for k in tk36 if k in vkeys[K] and len(vgyak[(K, k)]) <= 2]
    R['korszak'][K]['kontroll_1936_telefon'] = dict(n=len(tk36), perben=len(hit), arany=round(100 * len(hit) / len(tk36), 2))
# (b) a valódi azonos személyek kerület-egyezése: az elit tagjai saját korábbi és későbbi (≥5 év) lakhelye között
st = []
by = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(ROOT, '10_halozat', '164_kj_kapcsolatok.csv'), encoding='utf-8-sig')):
    k = nkey(r['szemely']); kk = ker(r['lakhely'])
    if k and kk and tk_cimek(k) <= 1: by[k].append((int(r['ev']), kk))
for k, l in by.items():
    l.sort()
    if l[-1][0] - l[0][0] >= 5: st.append(l[0][1] == l[-1][1])
R['kerulet_stabilitas_azonos_szemely'] = dict(n=len(st), azonos=round(100 * sum(st) / len(st), 1))
for K in ('1945–1949', '1950–1956'):
    kp = R['korszak'][K]['kerulet_proba']['ritka']
    if kp:
        s_true = R['kerulet_stabilitas_azonos_szemely']['azonos']
        R['korszak'][K]['ritka_pontossag_becsles'] = round(100 * (kp['azonos_kerulet'] - kp['veletlen']) / (s_true - kp['veletlen']), 0)

# (c) foglalkozás-egyezés: a vádlott foglalkozása és az elit státusza közös szótövet tartalmaz-e
TOV = ['igazgat', 'ügyvéd', 'kereskedő', 'mérnök', 'orvos', 'gyáros', 'tisztviselő', 'cégvezet', 'bank', 'könyvel', 'vegyész', 'építész',
       'gyógyszer', 'nyomd', 'tulajdonos', 'iparos', 'mester', 'őrnagy', 'ezredes', 'tábornok', 'tanár', 'földbirtok', 'hírlapíró', 'szerkeszt', 'biztosít']
def tovek(s): s = (s or '').lower(); return {t for t in TOV if t in s}
def fogl_ok(m): return bool(tovek(m['v']['r']['foglalkozas']) & tovek(' '.join(m['e']['statusz'])))
for K in ('1945–1949', '1950–1956'):
    ms = [m for m in M if m['v']['kor'] == K and m['biz'] == 'ritka' and tovek(m['v']['r']['foglalkozas']) and tovek(' '.join(m['e']['statusz']))]
    if len(ms) >= 20:
        obs = sum(fogl_ok(m) for m in ms) / len(ms)
        random.seed(13); A = [m['v']['r']['foglalkozas'] for m in ms]; s = 0
        for _ in range(200):
            random.shuffle(A); s += sum(bool(tovek(a) & tovek(' '.join(m['e']['statusz']))) for a, m in zip(A, ms)) / len(ms)
        R['korszak'][K]['foglalkozas_proba'] = dict(n=len(ms), egyezik=round(100 * obs, 1), veletlen=round(100 * s / 200, 1))
json.dump(R, open(os.path.join(OUT, 'B012_eredmenyek.json'), 'w'), ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'B012_elit_vadlottak.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['ugy_id', 'sorszam', 'nev', 'ev', 'vadtipus', 'jogcim', 'foglalkozas', 'lakcim', 'bizonyossag', 'elit_reteg', 'kj_evek', 'kj_cegek', 'kj_szerep', 'kj_statusz', 'telefonkonyv_cimszam', 'foglalkozas_egyezik'])
    for m in M:
        if m['biz'] == 'gyakori': continue
        v, e = m['v'], m['e']; r = v['r']
        w.writerow([r['id'], r['sorszam'], r['nev'], v['ev'], v['vad'], r['jogcim'], r['foglalkozas'], r['lakcim_nyers'], m['biz'], e['reteg'],
                    f"{min(e['evek'])}–{max(e['evek'])}", ' | '.join(c for c, _ in e['cegek'].most_common(4)), ', '.join(e['szerep']), ', '.join(s for s, _ in e['statusz'].most_common(2)), tk_cimek(v['k']), int(fogl_ok(m))])
print(json.dumps({K: {k: R['korszak'][K][k] for k in ('vadlott_nevvel', 'egyezes', 'kerulet_proba', 'elit_szemely_perben', 'reteg_perben')} for K in R['korszak']}, ensure_ascii=False, indent=1))
