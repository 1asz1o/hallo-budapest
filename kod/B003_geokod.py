"""B003 – A büntetőügyi lakcímek geokódolása a projekt saját, már geokódolt telefonkönyvi címeiből
(1906, 1917, 1929, 1947) mint történeti címtárból, végső tartalékként az OSM mai címpontjaiból.

Használat: python B003_geokod.py <B003_ugy_szemely.csv> <kimenet.csv> <geokodolas_mappa>
"""
import csv, os, re, sys, unicodedata, collections, statistics

ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI',
       'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII']
TIP = [(r'utcz?a|ucza|ulcza|u', 'u'), (r'k[öo]r[úu]t|krt', 'krt'), (r'[úu]t', 'ut'), (r'tere|t[ée]r', 'ter'),
       (r'rakpart|rkp', 'rkp'), (r'fasor', 'fasor'), (r'sor', 'sor'), (r'k[öo]z', 'koz'), (r'l[ée]pcs[őo]', 'lepcso'),
       (r's[ée]t[áa]ny', 'setany'), (r'lejt[őo]', 'lejto'), (r'd[űu]l[őo]', 'dulo'), (r'part', 'part'), (r'park', 'park')]
TIPRE = re.compile(r'^(?P<nev>.+?)[\s\-\.]*(?P<tip>' + '|'.join(t for t, _ in TIP) + r')\.?$', re.I)


def deacc(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def nkey(utca):
    """utcanév -> normalizált kulcs: 'Juranics u' / 'Juranics-utcza' / 'Juranics utca' -> 'juranics|u'"""
    u = (utca or '').strip(' .,')
    if not u:
        return ''
    u = re.sub(r'\s+', ' ', u)
    m = TIPRE.match(u)
    if m:
        nev, tip = m['nev'], next(n for p, n in TIP if re.fullmatch(p, m['tip'], re.I))
    else:
        nev, tip = u, ''
    n = deacc(nev.lower()).replace('cz', 'c')
    n = re.sub(r'\bszt\.?\s*', 'szent', n)
    n = re.sub(r'y\b', 'i', n)
    n = re.sub(r'[^a-z0-9]', '', n)
    return f'{n}|{tip}'


def hnum(h):
    m = re.match(r'\d+', h or '')
    return int(m.group()) if m else None


def ker_rom(k):
    if k in (None, ''):
        return ''
    if isinstance(k, int) or str(k).isdigit():
        i = int(k)
        return ROM[i - 1] if 1 <= i <= 22 else ''
    return str(k).strip().rstrip('.')


# ---------- történeti címtár ----------
def load_gazetteer(gdir):
    srcs = [
        (1906, os.path.join(gdir, '1906', '068_BPTEL_1906-11_geokodolt.csv'), 'kerulet_geo', 'utca', 'hsz', 'lat', 'lon', 'geo_pontossag', 'mai_utca'),
        (1917, os.path.join(gdir, '1917', '075_BPTEL_1917_geokodolt.csv'), 'kerulet_geo', 'utca', 'hsz', 'lat', 'lon', 'geo_pontossag', 'mai_utca'),
        (1929, os.path.join(gdir, '035_BPTEL_1929-05_geokodolt.csv'), 'kerulet', 'utca', 'hazszam', 'geo_lat', 'geo_lon', 'geo_pontossag', 'geo_mai_utca'),
        (1947, os.path.join(gdir, '1947', '196_BPTEL_1947_geokodolt.csv'), 'kerulet_geo', 'utca', 'hsz', 'lat', 'lon', 'geo_pontossag', 'mai_utca'),
    ]
    HAZ = {}      # (ev, ker, key, hsz) -> (lat, lon, mai)
    UTCA = {}     # (ev, ker, key) -> {'mai': Counter, 'pts': [(hsz, lat, lon)]}
    for ev, f, kc, uc, hc, lac, loc, pc, mc in srcs:
        with open(f, encoding='utf-8-sig') as fh:
            for r in csv.DictReader(fh, delimiter=';'):
                if r.get(pc) not in ('hazszam', 'hazszam_kozeli') or not r.get(lac):
                    continue
                k = nkey(r.get(uc, ''))
                if not k:
                    continue
                ker = ker_rom(r.get(kc, ''))
                lat, lon = float(r[lac]), float(r[loc])
                h = hnum(r.get(hc, ''))
                u = UTCA.setdefault((ev, ker, k), {'mai': collections.Counter(), 'pts': []})
                u['mai'][r.get(mc, '')] += 1
                if h is not None:
                    u['pts'].append((h, lat, lon))
                    if r[pc] == 'hazszam':
                        HAZ.setdefault((ev, ker, k, h), (lat, lon, r.get(mc, '')))
    # konkordancia 1929 (régi név -> mai) a nem telefonkönyvi utcákhoz
    KONK = {}
    with open(os.path.join(gdir, '035_utcanev_konkordancia_1929.csv'), encoding='utf-8-sig') as fh:
        for r in csv.DictReader(fh, delimiter=';'):
            if r['mai_utca']:
                KONK[(r['kerulet_1929'], nkey(r['utcanev_1929']))] = r['mai_utca']
    # OSM mai címpontok
    OSM = collections.defaultdict(list)
    with open(os.path.join(gdir, 'osm', 'budapest_cimpontok.tsv'), encoding='utf-8') as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            h = hnum(r.get('addr:housenumber', ''))
            pc = r.get('addr:postcode', '')
            kd = int(pc[1:3]) if re.fullmatch(r'1\d{3}', pc or '') else None
            if r.get('addr:street') and h is not None and kd and kd <= 14:   # csak a régi városterület (I–XIV.)
                OSM[nkey(r['addr:street'])].append((h, float(r['@lat']), float(r['@lon']), ROM[kd - 1]))
    # típus nélküli kulcs -> a típusos kulcsok (pl. 'rakoci|u' -> 'rakoci|ut'), évenként és kerületenként
    NEV = collections.defaultdict(set)
    for (ev, ker, k) in UTCA:
        NEV[(ev, ker, k.split('|')[0])].add(k)
    UTCA['__NEV__'] = NEV
    return HAZ, UTCA, KONK, OSM


def ev_sorrend(ev):
    """melyik címtár-év a legközelebbi; utána a többi"""
    yrs = [1906, 1917, 1929, 1947]
    return sorted(yrs, key=lambda y: abs(y - (ev or 1920)))


def kozeli(pts, h):
    if not pts:
        return None
    same = [p for p in pts if p[0] % 2 == h % 2] or pts
    return min(same, key=lambda p: abs(p[0] - h))


def geokod(ker, utca, hsz, ev, G):
    k0 = nkey(utca)
    if not k0:
        return None
    r = _geokod(ker, k0, hsz, ev, G)
    if r:
        return r
    # tartalék: azonos név más közterület-típussal (pl. 'Rákóczi u' -> 'Rákóczi út'), ha egyértelmű
    NEV = G[1]['__NEV__']
    for y in ev_sorrend(ev):
        alt = set()
        for kr in ([ker] if ker else ROM):
            alt |= NEV.get((y, kr, k0.split('|')[0]), set())
        alt.discard(k0)
        if len(alt) == 1:
            r = _geokod(ker, alt.pop(), hsz, ev, G)
            if r:
                return r[:4] + (r[4] + '+tipus_javitva', r[5])
    return None


def _geokod(ker, k, hsz, ev, G):
    HAZ, UTCA, KONK, OSM = G
    h = hnum(hsz)
    kers = [ker] if ker else ['']
    for y in ev_sorrend(ev):
        # kerülettel vagy (ha nincs) bármely kerületben, de csak egyértelmű utcanév esetén
        cand = [(y, kr) for kr in ROM if (y, kr, k) in UTCA] if not ker else [(y, ker)] if (y, ker, k) in UTCA else []
        if not ker and len({UTCA[(y, kr, k)]['mai'].most_common(1)[0][0] for (y, kr) in cand}) > 1:
            cand = []      # több kerületben is van ilyen nevű, eltérő mai utca: nem dönthető el
        for (yy, kr) in cand:
            if h is not None and (yy, kr, k, h) in HAZ:
                la, lo, mai = HAZ[(yy, kr, k, h)]
                return la, lo, 'hazszam', mai, f'cimtar_{yy}', kr
            u = UTCA[(yy, kr, k)]
            mai = u['mai'].most_common(1)[0][0]
            if h is not None:
                p = kozeli(u['pts'], h)
                if p and abs(p[0] - h) <= 10:
                    return p[1], p[2], 'hazszam_kozeli', mai, f'cimtar_{yy}', kr
            if u['pts']:
                la = statistics.median(p[1] for p in u['pts']); lo = statistics.median(p[2] for p in u['pts'])
                return la, lo, 'utca_kozep', mai, f'cimtar_{yy}', kr
    # tartalék: konkordancia / azonos név -> OSM mai címpontok
    mai = KONK.get((ker, k)) if ker else None
    for kk in ([nkey(mai)] if mai else []) + [k]:
        pts = OSM.get(kk, [])
        if ker:
            pts = [p for p in pts if p[3] == ker]
        elif len({p[3] for p in pts}) > 1:
            pts = []          # kerület nélkül csak akkor, ha a név egyetlen mai kerületben fordul elő
        if pts:
            if h is not None:
                p = kozeli(pts, h)
                if p and abs(p[0] - h) <= 2:
                    return p[1], p[2], 'hazszam' if p[0] == h else 'hazszam_kozeli', mai or '', 'osm_mai_nev', ker or p[3]
            if ker:   # utcaközép csak kerülettel (különben azonos nevű utcák keveredhetnek)
                la = statistics.median(p[1] for p in pts); lo = statistics.median(p[2] for p in pts)
                return la, lo, 'utca_kozep', mai or '', 'osm_mai_nev', ker
    return None


def main(src, dst, gdir):
    G = load_gazetteer(gdir)
    rows = list(csv.DictReader(open(src, encoding='utf-8-sig')))
    st = collections.Counter()
    for r in rows:
        r.update(lat='', lon='', geo_pontossag='nincs', geo_mai_utca='', geo_modszer='', kerulet_geo='')
        if r['cim_szint'] not in ('hazszam', 'utca'):
            continue
        ev = int(r['ev']) if r['ev'] else None
        g = geokod(ker_rom(r['kerulet']), r['utca'], r['hazszam'], ev, G)
        if g:
            r.update(lat=round(g[0], 6), lon=round(g[1], 6), geo_pontossag=g[2], geo_mai_utca=g[3], geo_modszer=g[4], kerulet_geo=g[5])
        st[(r['cim_szint'], r['geo_pontossag'])] += 1
    with open(dst, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    for k, v in sorted(st.items()):
        print(k, v)


if __name__ == '__main__':
    main(*sys.argv[1:4])
