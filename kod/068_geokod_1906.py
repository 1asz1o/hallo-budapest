# 068 – az 1906-os előfizetők geokódolása (035-ös geokódoló + 1929-es konkordancia + Időgép 1908)
import sys, os, re, json, csv, collections, unicodedata
sys.path.insert(0, '/home/claude/work/geo')
import geokod as G, match_osm as M

SRC = '/home/claude/w06/tetelek_1906.json'
KONK35 = '/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/035_utcanev_konkordancia_1929.csv'
IGEXTRA = '/home/claude/w06/idogep_1906.jsonl'          # 1906-ra pótlólag lekérdezett utcanevek
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']

if os.path.exists(IGEXTRA):
    for l in open(IGEXTRA, encoding='utf-8'):
        d = json.loads(l); G.IG[d['q']] = d['r']

TIP = [(r'utcz?[aá]|uteza|ntcza|ulcza|nlcza|utezá|ucza|ntca|ulca|u', 'utca'), (r'körút|kőrút|körut|kőrut|korút|körül|kőrül', 'körút'),
       (r'út|ut|úl|úi|ót|át|úť', 'út'), (r'tér|ter|tere', 'tér'), (r'rakpart|rkp', 'rakpart'), (r'sor', 'sor'), (r'köz', 'köz'),
       (r'fasor', 'fasor'), (r'lejtő', 'lejtő'), (r'sétány', 'sétány'), (r'dűlő|dülő', 'dűlő'), (r'lépcső', 'lépcső'), (r'part', 'part')]
TIPRE = re.compile(r'^(?P<nev>.*?[a-záéíóöőúüűA-ZÁÉÍÓÖŐÚÜŰ\.\)])(?:\s+|\s*-\s*|(?=u[tl1][cz]))(?P<tip>' + '|'.join(t for t, _ in TIP) + r')(?:\b|(?=\d))\.?\s*(?P<hsz>\d[\d\-–—/,\s\.a-zA-Z]{0,14})?', re.I)

def bont(cim):
    """'Dorottya utcza 1.' -> ('Dorottya-utca', '1'); helynévvel kezdődő címnél a helynév levágva"""
    c = re.sub(r'^(Újpest|Kispest|Rákospalota|Erzsébetfalva|Kőbánya|Zugló|Svábhegy|Zugliget|Hűvösvölgy|Lipótmező|Gellérthegy|Kelenföld|Óbuda|Angyalföld|Városliget|Rózsadomb|Pasarét)\s*,\s*', '', cim.strip())
    m = TIPRE.match(c)
    if not m: return None, None
    nev = re.sub(r'\s+', ' ', m['nev']).strip(' .-,')
    tip = next(n for p, n in TIP if re.fullmatch(p, m['tip'], re.I))
    hsz = (m['hsz'] or '').strip()
    hsz = re.match(r'\d+', hsz)[0] if hsz else ''
    return f'{nev}-{tip}', hsz

K35 = {}
for k in csv.DictReader(open(KONK35, encoding='utf-8-sig'), delimiter=';'):
    if k['mai_utca']: K35[(k['kerulet_1929'], M.nkey(k['utcanev_1929']))] = k['mai_utca']

T = json.load(open(SRC))
for t in T:
    t['utca'], t['hsz'] = bont(t['cim']) if t['cim'] else (None, None)
    if t['utca'] and t['kerulet'] and t['hsz']:
        h = M.hsz(t['hsz'])
        if h: G.HN[(t['kerulet'], '', t['utca'])].add(h)

cache = {}
def feloldas(ker, u):
    """kerület + 1906-os utcanév -> (best, ip). Ha a megadott kerületben nincs, a szomszédos római-szám-olvasatokat is kipróbálja."""
    if (ker, u) in cache: return cache[(ker, u)]
    kerek = [ker] + [k for k in ROM if k != ker] if ker else ROM
    best = ip = None; kerv = ker
    vari = [u]
    # 1906 novemberében a belső Kerepesi út = a mai Rákóczi út (átnevezés: 1906); a „Külső kerepesi út” a mai Kerepesi út
    if re.match(r'^[JKk]\S?erep', u) and 'ls' not in u.lower():
        vari = ['Rákóczi-út']; kerek = [k for k in (['VII', 'VIII'] if ker not in ('VII', 'VIII') else [ker, 'VIII' if ker == 'VII' else 'VII'])]
    for v in (re.sub(r'czy\b', 'czi', u), re.sub(r'czy\b', 'ci', u).replace('cz', 'c'), u.replace('cz', 'c'), u.replace('y-', 'i-')):
        if v not in vari: vari.append(v)
    for k in kerek:
      for uu in vari:
        b, yr, ip0 = G.resolve(k, '', uu)
        if not b and (k, M.nkey(uu)) in K35:
            b, yr, ip0 = G.resolve(k, '', K35[(k, M.nkey(uu))])
            if b: b = (b[0], b[1], 'konkordancia_035', b[3])
        if b:
            best, ip, kerv = b, ip0, k; break
        ip = ip or ip0
      if best or (k == ker and ip): break     # találat, vagy Időgép-pont a megadott kerületben
    cache[(ker, u)] = (best, ip, kerv)
    return cache[(ker, u)]

def geokod(t):
    if not t['utca']: return None
    best, ip, kerv = feloldas(t['kerulet'], t['utca'])
    if not best:
        if ip: return dict(lat=ip[0][0], lon=ip[0][1], pont='utca_idogep', mai='', mod='csak_idogep', ker=t['kerulet'])
        return None
    _, k, how, dmin = best
    pts = G.street_pts(k, M.ALLOW.get(kerv)); mai = next((x[3] for x in M.streets.get(k, [])), k)
    h = M.hsz(t['hsz'] or '')
    hit = [x for x in pts if x[3] == h] if h else []
    mod = how + ('' if kerv == t['kerulet'] else f'+kerulet_javitva({t["kerulet"] or "-"}→{kerv})')
    if hit:
        if ip: hit.sort(key=lambda x: min(G.dist(p, x) for p in ip))
        x = hit[0]; return dict(lat=x[0], lon=x[1], pont='hazszam', mai=mai, mod=mod, ker=kerv)
    if h and any(x[3].isdigit() for x in pts):
        hi = int(h); same = [x for x in pts if x[3].isdigit() and int(x[3]) % 2 == hi % 2] or [x for x in pts if x[3].isdigit()]
        x = min(same, key=lambda x: abs(int(x[3]) - hi)); return dict(lat=x[0], lon=x[1], pont='hazszam_kozeli', mai=mai, mod=mod, ker=kerv)
    if ip: return dict(lat=ip[0][0], lon=ip[0][1], pont='utca_idogep', mai=mai, mod=mod, ker=kerv)
    la = sum(x[0] for x in pts) / len(pts); lo = sum(x[1] for x in pts) / len(pts)
    return dict(lat=la, lon=lo, pont='utca_kozep', mai=mai, mod=mod, ker=kerv)

# kézi helynév-táblázat a gyakori, utcanévvel nem azonosítható 1906-os címekhez (közelítő pont, pontosság: hely_kozelito)
HELY = [(r'nagy\s?korona', 47.50090, 19.05170, 'Nagykorona u. (ma Hercegprímás u.)'),
        (r'központi városháza|városház tér', 47.49430, 19.05450, 'Központi városháza'),
        (r'újpest,?\s*árpád', 47.56000, 19.09000, 'Újpest, Árpád út'),
        (r'felső erdő', 47.50850, 19.07050, 'Felső erdősor'), (r'alsó erdő', 47.50320, 19.07450, 'Alsó erdősor'),
        (r'^deák tér', 47.49750, 19.05450, 'Deák tér'), (r'városliget', 47.51450, 19.08000, 'Városliget'),
        (r'keleti p', 47.50030, 19.08390, 'Keleti pályaudvar'), (r'józsefvárosi p', 47.49250, 19.08900, 'Józsefvárosi pályaudvar'),
        (r'nyugo?a?ti p', 47.51040, 19.05670, 'Nyugati pályaudvar'), (r'margitsziget', 47.52700, 19.04800, 'Margitsziget'),
        (r'kishíd', 47.49500, 19.04900, 'Kishíd u. (ma Apáczai Csere J. u.)'), (r'lip[óoól]+t körút', 47.51200, 19.05100, 'Lipót körút (ma Szent István krt.)'),
        (r'^kőbánya', 47.48700, 19.14000, 'Kőbánya'), (r'^angyalföld', 47.53500, 19.07500, 'Angyalföld'),
        (r'hungária út', 47.51300, 19.09300, 'Hungária út (ma körút)')]
def hely(cim):
    c = cim.lower().strip()
    for p, la, lo, nev in HELY:
        if re.search(p, c): return la, lo, nev
    return None

st = collections.Counter(); hianyzo = collections.Counter()
for t in T:
    g = geokod(t) if t['szakasz'] == 'budapest' else None
    if not g and t['szakasz'] == 'budapest' and t['cim']:
        h = hely(t['cim'])
        if h: g = dict(lat=h[0], lon=h[1], pont='hely_kozelito', mai=h[2], mod='kezi_helynev', ker=t['kerulet'])
    if g:
        t.update(lat=round(g['lat'], 6), lon=round(g['lon'], 6), geo_pontossag=g['pont'], mai_utca=g['mai'], geo_modszer=g['mod'], kerulet_geo=g['ker'])
    else:
        t.update(lat=None, lon=None, geo_pontossag='nincs', mai_utca='', geo_modszer='', kerulet_geo=t['kerulet'])
        if t['utca']: hianyzo[(t['kerulet'], t['utca'])] += 1
    if t['szakasz'] == 'budapest': st[t['geo_pontossag']] += 1
n = sum(st.values())
print(n, {k: f'{v} ({v / n:.0%})' for k, v in st.most_common()})
print('utca nélkül', sum(1 for t in T if t['szakasz'] == 'budapest' and not t['utca']), '; geokódolatlan utcák', len(hianyzo), 'tétel', sum(hianyzo.values()))
json.dump(T, open('/home/claude/w06/tetelek_1906_geo.json', 'w'), ensure_ascii=False)
json.dump([[k[0], k[1], v] for k, v in hianyzo.most_common()], open('/home/claude/w06/hianyzo_utcak_1906.json', 'w'), ensure_ascii=False)
