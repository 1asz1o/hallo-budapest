# V001 – Telefon-előfizetők megmaradása 1929 → 1936 (válság-szál, 6. pont)
#
# Bemenet (a projektmappából):
#   04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv, 04_adat_ocr/<év>/07x_tetelek_<év>.csv  – a teljes kötettáblák
#   08_honlap/hallo-budapest/data/elofizetok_1929.json                                    – az 1929-es szaknévsori ágazat
# Módszer:
#   - kiinduló év: a betűrendes névsor főtételei (type = fo);
#   - célév: főtételek + számnélküli OCR-sorok (type = fo | szam_nelkul), hogy a hívószám-felismerési
#     hibák ne számítsanak lemondásnak;
#   - névkulcs: ékezet nélkül, az első két érdemi szó (dr., ifj., özv. stb. nélkül), a „Kovács János”-féle
#     gyakori nevek darabszám szerint párosítva; utána rapidfuzz (ratio ≥ 90) a maradékra (OCR-hibák);
#   - felismerési kontroll: a célév azonos címén hasonló névvel szereplő tételek közül hányat talál meg a párosító.
#   - viszonyítás: 1917→1929 (12 év) és 1949→1950 (1 év) ugyanezzel; 1949→1950-nél hívószám-alapú kontroll is.
import csv, json, re, sys, unicodedata, collections, math, os
from rapidfuzz import fuzz, process

P = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/AI_BP_TELEFON/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/valsag/out/'
os.makedirs(OUT, exist_ok=True)
FAJL = {1929: '04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv', 1936: '04_adat_ocr/1936/077_tetelek_1936.csv',
        1917: '04_adat_ocr/1917/074_tetelek_1917.csv', 1949: '04_adat_ocr/1949/077_tetelek_1949.csv',
        1950: '04_adat_ocr/1950/077_tetelek_1950.csv'}
STOP = set('dr ifj id ozv az es kir magy rt kft bt tars utoda neje kozp ne'.split())

def ascii_(s):
    s = unicodedata.normalize('NFKD', (s or '').lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.replace('cz', 'c').replace('ss', 's').replace('y', 'i').replace('w', 'v').replace('th', 't')

GEN = set('magiar budapesti budapest orszagos elso magiarorszagi kiralii belvarosi hungaria pesti altalanos telefon uj nemzeti kozponti szekesfovarosi fovarosi'.split())
def kulcs(nev):
    w = [x for x in re.split(r'[^a-z]+', ascii_(nev.split(',')[0])) if len(x) >= 2 and x not in STOP]
    return ' '.join(w[:3] if w and w[0] in GEN else w[:2])   # általános kezdőszónál (Magyar…, Budapesti…) három szó

def cimkulcs(ker, utca, hsz):
    u = re.sub(r'[^a-z]', '', ascii_(utca))[:6]; h = re.match(r'\d+', hsz or '')
    return (ker or '?', u, h.group()) if u and h else None

def szam(s):
    d = re.sub(r'\D', '', s or ''); return d if len(d) >= 5 else None

RCIM = re.compile(r'\b([IVX]{1,4})\.?,?\s+([A-ZÁÉÍÓÖŐÚÜŰa-záéíóöőúüű][^\d,]{2,40}?)\s(\d+)')
def betolt(ev, cel=False):
    sor = []
    with open(P + FAJL[ev], encoding='utf-8-sig') as f:
        r = csv.DictReader(f, delimiter=';')
        for x in r:
            if ev == 1917:
                nev = x['teljes_nev'] or x['nev']; m = RCIM.search(x['nyers'] or '')
                ck = cimkulcs(*m.groups()) if m else None
                sor.append(dict(id=f"1917-{x['oldal']}-{x['hasab']}-{x['y']}", nev=nev, k=kulcs(nev), cim=ck,
                                ker=(m.group(1) if m else '?'), tel=szam(x['szam']), tip='', lakas=''))
                continue
            t = x['type']
            if t not in (('fo', 'szam_nelkul') if cel else ('fo',)): continue
            nev = x['nev'] or (x['raw'] if t == 'szam_nelkul' else '') or x['jelleg']
            ck = cimkulcs(x['kerulet'], x['utca'], x['hazszam'])
            if ck is None:                                      # a cím a nyers sorból (1936: sokszor nincs mezőkre bontva)
                m = RCIM.search(x['raw'] or ''); ck = cimkulcs(*m.groups()) if m else None
            sor.append(dict(id=x['id'], nev=nev, k=kulcs(nev), cim=ck, ker=x.get('kerulet') or '?',
                            tel=szam(x.get('szam')), tip=x.get('elofizeto_tipus', ''), lakas=x.get('lakas', '')))
    return sor

def parosit(A, B, szigoru=False):
    """szigoru=True: a mindkét évben nem egyedi kulcsokat csak azonos címen párosítja.
    Közelítő lépés: vezetéknév és utónév külön-külön ≥ 85 hasonlóság, vagy egészében ≥ 85 és azonos cím."""
    pool = collections.defaultdict(list)
    for j, b in enumerate(B):
        if b['k']: pool[b['k']].append(j)
    ca = collections.Counter(a['k'] for a in A)
    mod = [None] * len(A); par = [None] * len(A)
    csop = collections.defaultdict(list)
    for i, a in enumerate(A):
        if a['k']: csop[a['k']].append(i)
    for k, ai in csop.items():                                   # 1) pontos kulcs, azonos cím előnyben
        bj = pool.get(k)
        if not bj: continue
        egyedi = ca[k] == 1 and len(bj) == 1
        for i in sorted(ai, key=lambda i: not any(B[j]['cim'] == A[i]['cim'] for j in bj)):
            if not bj: break
            same = [j for j in bj if A[i]['cim'] and B[j]['cim'] == A[i]['cim']]
            if szigoru and not egyedi and not same: continue
            j = same[0] if same else bj[0]; bj.remove(j); mod[i] = 'pontos'; par[i] = j
    blokk = collections.defaultdict(list)                        # 2) közelítő, kezdőbetű-blokkban
    for k, js in pool.items():
        for j in js: blokk[k[:2]].append((k, j))
    for i, a in enumerate(A):
        k = a['k']
        if mod[i] or len(k) < 8 or ' ' not in k: continue
        cand = blokk.get(k[:2])
        if not cand: continue
        kw = k.split(' ')
        best = None
        for pos, (kk, j) in enumerate(cand):
            sc = fuzz.ratio(k, kk)
            if sc < 80: continue
            ww = kk.split(' ')
            jo = len(ww) == len(kw) and all(fuzz.ratio(x, y) >= 85 for x, y in zip(kw, ww))
            if not jo and not (sc >= 85 and a['cim'] and B[j]['cim'] == a['cim']): continue
            if best is None or sc > best[0]: best = (sc, pos)
        if best:
            kk, j = cand.pop(best[1]); mod[i] = 'kozelito'; par[i] = j
    return mod, par

def kontroll_cim(A, B, mod):
    bc = collections.defaultdict(list)
    for b in B:
        if b['cim']: bc[b['cim']].append(ascii_(b['nev'])[:30])
    n = h = 0
    for i, a in enumerate(A):
        if not a['cim'] or a['cim'] not in bc: continue
        s = ascii_(a['nev'])[:30]
        if len(s) < 6: continue
        if any(fuzz.ratio(s[:14], b[:14]) >= 80 for b in bc[a['cim']]):
            n += 1; h += mod[i] is not None
    return n, h

def kontroll_tel(A, B, mod):
    bt = collections.defaultdict(list)
    for b in B:
        if b['tel']: bt[b['tel']].append(ascii_(b['nev'])[:20])
    n = h = 0
    for i, a in enumerate(A):
        if a['tel'] in bt and len(ascii_(a['nev'])) >= 6 and any(fuzz.ratio(ascii_(a['nev'])[:14], b[:14]) >= 80 for b in bt[a['tel']]):
            n += 1; h += mod[i] is not None
    return n, h

def cella(lon, lat, m=500):
    return (math.floor(lon * 111320 * math.cos(math.radians(47.5)) / m), math.floor(lat * 110574 / m))

if __name__ == '__main__':
    E = json.load(open(P + '08_honlap/hallo-budapest/data/elofizetok_1929.json'))
    AG = E['agazatok']; geo = {t[9]: t for t in E['tetelek']}
    ossz = {}
    for a, b in ((1929, 1936), (1917, 1929), (1949, 1950)):
        A = betolt(a); B = betolt(b, cel=True)
        mod, par = parosit(A, B); mods, _ = parosit(A, B, szigoru=True)
        nc, hc = kontroll_cim(A, B, mod)
        r = dict(evek=b - a, fotetel_a=len(A), keresett_sorok_b=len(B), kulcs_nelkul=sum(not x['k'] for x in A),
                 megmaradt=sum(m is not None for m in mod), pontos=mod.count('pontos'), kozelito=mod.count('kozelito'),
                 kontroll_azonos_cim=dict(n=nc, talalt=hc, arany=round(hc / nc, 3)))
        r['arany'] = round(r['megmaradt'] / (len(A) - r['kulcs_nelkul']), 3)
        r['arany_szigoru'] = round(sum(m is not None for m in mods) / (len(A) - r['kulcs_nelkul']), 3)
        if (a, b) == (1949, 1950):
            nt, ht = kontroll_tel(A, B, mod); r['kontroll_hivoszam'] = dict(n=nt, talalt=ht, arany=round(ht / nt, 3))
        ossz[f'{a}-{b}'] = r; print(a, b, json.dumps(r, ensure_ascii=False), flush=True)
        if (a, b) != (1929, 1936): continue
        # --- részletes bontás 1929→1936 ---
        sor = collections.defaultdict(lambda: [0, 0, 0, 0])
        cs = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])
        for i, x in enumerate(A):
            if not x['k']: continue
            m = mod[i] is not None; sc = m and x['cim'] is not None and B[par[i]]['cim'] == x['cim']
            g = geo.get(x['id'])
            ag = (AG[g[6]] if g and g[6] >= 0 else 'Szaknévsoron kívüli') if g else 'nincs térképen'
            jel = 'magánlakás (lakás-jelölés)' if x['lakas'] == '1' else ('cég, intézmény' if x['tip'] == 'szervezet' else 'személy (üzleti/szakmai)')
            for kat in (('ossz', 'mind'), ('agazat', ag), ('kerulet', x['ker']), ('jelleg', jel)):
                s = sor[kat]; s[0] += 1; s[1] += m; s[2] += sc; s[3] += mods[i] is not None
            if g:
                c = cs[cella(g[0], g[1])]; c[0] += 1; c[1] += m; c[2] += g[0]; c[3] += g[1]
        with open(OUT + 'V001_megmaradas_1929_1936.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(['dimenzio', 'kategoria', 'fotetel_1929', 'megtalalva_1936', 'arany', 'arany_szigoru', 'azonos_cimen', 'azonos_cimen_arany'])
            for (d, k), v in sorted(sor.items(), key=lambda x: (x[0][0], -x[1][0])):
                w.writerow([d, k, v[0], v[1], round(v[1] / v[0], 3), round(v[3] / v[0], 3), v[2], round(v[2] / v[0], 3)])
        json.dump([dict(lon=round(v[2] / v[0], 5), lat=round(v[3] / v[0], 5), n=v[0], megmaradt=v[1], arany=round(v[1] / v[0], 3))
                   for v in cs.values() if v[0] >= 20], open(OUT + 'V001_cellak_500m.json', 'w'), ensure_ascii=False)
        with open(OUT + 'V001_parok_1929_1936_BELSO.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(['id_1929', 'id_1936', 'mod', 'kulcs', 'nev_1929', 'nev_1936', 'azonos_cim'])
            for i, x in enumerate(A):
                j = par[i]
                w.writerow([x['id'], B[j]['id'] if j is not None else '', mod[i] or '', x['k'], x['nev'][:50],
                            B[j]['nev'][:50] if j is not None else '', int(j is not None and x['cim'] is not None and B[j]['cim'] == x['cim'])])
    json.dump(ossz, open(OUT + 'V001_idoszakok.json', 'w'), ensure_ascii=False, indent=1)
