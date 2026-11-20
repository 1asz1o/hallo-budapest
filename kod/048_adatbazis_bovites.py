# 048 – háztulajdonosok (1933) és közjegyzői cégjegyzések (1929) betöltése, geokódolás, összekötés
import sys, os, re, json, csv, collections, difflib, shutil, sqlite3, unicodedata
sys.path.insert(0, '/home/claude/work/geo')
import geokod as G, match_osm as M
import pandas as pd, geopandas as gpd
from shapely.geometry import Point

SRC_DB = '/home/claude/work/db/hallo_budapest_1929.gpkg'
OUT = '/home/claude/work/ing/048_hallo_budapest_1929-1933.gpkg'
KJ = '/mnt/user-data/uploads/AI_BP_TELEFON/047_kozjegyzoi_cegjegyzes_1929.json'
TEL = '/mnt/user-data/outputs/AI_BP_TELEFON/07_szaknevsor/037_BPTEL_1929-05_tetelek_v27_agazattal.csv'
KONK35 = '/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/035_utcanev_konkordancia_1929.csv'
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
sys.path.insert(0, '/home/claude/work/ing')
from importlib import util
spec = util.spec_from_file_location('p', '/home/claude/work/ing/048_ingatlan_parse.py')

D = json.load(open('/home/claude/work/ing/ing1933.json'))
R = D['rows']

# ---------- 1. utcaellenőrzés (házszám-visszaesés kihagyott utcafejre utal) ----------
prev = None; flag = False
for r in R:
    m = re.match(r'\d+', r['hazszam'] or '')
    key = (r['kerulet'], r['utca'])
    if prev and prev[0] != key: flag = False
    if m:
        h = int(m.group())
        if prev and prev[0] == key and h + 12 < prev[1] and h <= 3: flag = True
        prev = (key, h)
    r['utca_ellenorizendo'] = int(flag)

# ---------- 2. geokódolás ----------
K35 = {}
for k in csv.DictReader(open(KONK35, encoding='utf-8-sig'), delimiter=';'):
    if k['mai_utca']: K35[(k['kerulet_1929'], M.nkey(k['utcanev_1929']))] = k['mai_utca']
UIX = json.load(open('/home/claude/work/ing/utcaindex.json'))['illesztes']
def clean_street(u):
    u = (u or '').strip()
    toks = u.split()
    if len(toks) >= 4 and sum(len(t) <= 2 for t in toks) >= 3: u = ''.join(toks)
    u = re.sub(r"[\.\_/'’]+\s*(?=[uU]\s?[tn]|[Uu]tca|ut\b|út\b|tér|köz|krt|körut|körút)", '-', u)
    u = re.sub(r"[^\wÁÉÍÓÖŐÚÜŰáéíóöőúüű\.\- ]", '', u).strip()
    u = re.sub(r'[-\s]?(utea|ntca|nlca|u[ií]ca|iitca|mtca|riitca|ntca|utcaJ|utcaj|Utca|ucca|atca)\b\.?$', '-utca', u)
    u = re.sub(r'(?<=[a-zéáőűöüóíú])(mtca|ntca|iitca)$', '-utca', u)
    u = re.sub(r'[-\s]?(u[ií]|nt|iét|uf|ut\.)$', '-út', u)
    u = re.sub(r'\s*-\s*', '-', u)
    u = re.sub(r'-(ucca|atca|u[ií]ca)$', '-utca', u)
    u = re.sub(r'-?ut\.?$', '-út', u) if re.search(r'-ut\.?$', u) else u
    return u
for r in R:
    hs = M.hsz(r['hazszam'])
    if hs: G.HN[(r['kerulet'], '', clean_street(r['utca']))].add(hs)
cache = {}
def geocode(ker, utca, hazszam):
    u = clean_street(utca)
    if not ker or not u: return None
    key = (ker, u)
    if key not in cache:
        cands = [u]
        ix = UIX.get(ker + '|' + (utca or ''))
        if ix and ix[0]: cands.append(ix[0])
        best = ip = None
        for c in cands:
            b, yr, ip0 = G.resolve(ker, '', c)
            if not b and (ker, M.nkey(c)) in K35:
                b, yr, ip0 = G.resolve(ker, '', K35[(ker, M.nkey(c))])
                if b: b = (b[0], b[1], 'konkordancia_035', b[3])
            if b: best, ip = (b if c == u else (b[0], b[1], b[2] + '+utcamutato', b[3])), ip0; break
            ip = ip or ip0
        cache[key] = (best, ip)
    best, ip = cache[key]
    if not best:
        if ip: return (ip[0][0], ip[0][1], 'utca_idogep', '', 'csak_idogep')
        return None
    _, k, how, dmin = best
    pts = G.street_pts(k, M.ALLOW.get(ker))
    mai = next((x[3] for x in M.streets.get(k, [])), k)
    h = M.hsz(hazszam)
    hit = [x for x in pts if x[3] == h] if h else []
    if hit:
        if ip: hit.sort(key=lambda x: min(G.dist(p, x) for p in ip))
        x = hit[0]; return (x[0], x[1], 'hazszam', mai, how)
    if h and any(x[3].isdigit() for x in pts):
        hi = int(h); same = [x for x in pts if x[3].isdigit() and int(x[3]) % 2 == hi % 2] or [x for x in pts if x[3].isdigit()]
        x = min(same, key=lambda x: abs(int(x[3]) - hi)); return (x[0], x[1], 'hazszam_kozeli', mai, how)
    if ip: return (ip[0][0], ip[0][1], 'utca_idogep', mai, how)
    la = sum(x[0] for x in pts) / len(pts); lo = sum(x[1] for x in pts) / len(pts)
    return (la, lo, 'utca_kozep', mai, how)

gs = collections.Counter()
for r in R:
    g = geocode(r['kerulet'], r['utca'], r['hazszam'])
    if g: r.update(lat=round(g[0], 6), lon=round(g[1], 6), geo_pontossag=g[2], mai_utca=g[3], geo_modszer=g[4])
    else: r.update(lat=None, lon=None, geo_pontossag='nincs', mai_utca='', geo_modszer='')
    if r['tetel_tipus'] == 'ingatlan': gs[r['geo_pontossag']] += 1

# ---------- 3. telefonkönyvi index ----------
A = pd.read_csv(TEL, sep=';', dtype=str, encoding='utf-8-sig').fillna('')
A = A[A.type.isin(['fo', 'al']) & (A.nev != '')]
PERS = re.compile(r"^([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüűA-Z\-']{2,})\s+([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{2,})")
PREF = re.compile(r'^(?:(?:özv|dr|ifj|id|néhai|néh|kk|kisk|br|báró|gr|gróf|v|vitéz|lovag|dir)\.?,?\s+)+', re.I)
def pkey(n):
    n = PREF.sub('', (n or '').strip(" .,'\"„")).strip()
    n = re.split(r'\s+és\s+|,|\(|\s+mint\s+', n)[0]
    n = re.sub(r'\s+dr\.?$', '', n)
    m = PERS.match(n)
    return fold(m.group(1)) + '|' + fold(m.group(2)) if m else None
def akey(ker, utca, hsz):
    return (ker or '', M.nkey(clean_street(utca)) if utca else '', M.hsz(hsz))
tel_by_name = collections.defaultdict(list); sur_cnt = collections.Counter()
for a in A.itertuples():
    if a.elofizeto_tipus == 'szervezet': continue
    k = pkey(a.nev)
    if k:
        tel_by_name[k].append(a); sur_cnt[k.split('|')[0]] += 1
szemely_ids = set(pd.read_sql('select szemely_id from szemely', sqlite3.connect(SRC_DB)).szemely_id)
SZ = pd.read_sql('select szervezet_id,nev,nev_norm,tetel_id from szervezet', sqlite3.connect(SRC_DB))
FIRMSTOP = set('rt r t reszvenytarsasag reszvenytarsasaga ceg cege a az es kft kepviseloje budapest budapesti magyar'.split())
def ftok(s):
    s = fold(s); s = re.sub(r'r\.\s?-?\s?t\.?', ' rt ', s)
    return [w for w in re.findall(r'[a-z0-9]+', s) if w not in FIRMSTOP and len(w) > 1]
firm_idx = collections.defaultdict(set); firm_tok = {}
for s in SZ.itertuples():
    t = ftok(s.nev); firm_tok[s.szervezet_id] = set(t)
    for w in t[:3]: firm_idx[w].add(s.szervezet_id)
def match_firm(name):
    t = ftok(name)
    if not t: return None, 0
    cands = set().union(*[firm_idx.get(w, set()) for w in t[:3]])
    best = (None, 0)
    for c in cands:
        ct = firm_tok[c]
        if not ct: continue
        j = len(set(t) & ct) / len(set(t) | ct)
        if j > best[1]: best = (c, j)
    return best if best[1] >= 0.6 else (None, best[1])

ADDR = re.compile(r'^(.*?\D)\s*(\d+)(?:\s*[/\-—]\s*\w+)?\s*\.?\s*$')
def split_addr(s):
    s = (s or '').strip(' .,')
    m = ADDR.match(s)
    return (m.group(1).strip(' ,'), m.group(2)) if m else (s, '')

def link_person(k, addrs):
    """addrs: [(ker or None, utca, hsz, label)]; return (tetel_id, bizonyossag, modszer)"""
    if not k: return None, 0, ''
    cands = tel_by_name.get(k, [])
    for ker, u, h, lab in addrs:
        if not u: continue
        nk = M.nkey(clean_street(u)); hh = M.hsz(h)
        for a in cands:
            if M.nkey(clean_street(a.utca)) == nk and (not ker or a.kerulet == ker):
                if hh and M.hsz(a.hazszam) == hh: return a.id, 0.95, 'nev+cim(%s)' % lab
        for a in cands:
            if M.nkey(clean_street(a.utca)) == nk and (not ker or a.kerulet == ker):
                return a.id, 0.75, 'nev+utca(%s)' % lab
    if len(cands) == 1 and sur_cnt[k.split('|')[0]] <= 3:
        return cands[0].id, 0.5, 'csak_nev_ritka'
    return None, 0, ''

# ---------- 4. háztulajdonos-összekötés ----------
lk = collections.Counter(); K = []
for r in R:
    r.update(szemely_id='', szervezet_id='', tetel_id_kapcsolt='', kapcs_bizonyossag=None, kapcs_modszer='')
    if r['tetel_tipus'] != 'ingatlan': continue
    if r['tulajdonos_tipus'] in ('ceg', 'egyesulet', 'egyhazi'):
        sid, j = match_firm(r['tulajdonos_nev'])
        if sid:
            r['szervezet_id'] = sid; r['kapcs_bizonyossag'] = round(j, 2); r['kapcs_modszer'] = 'cegnev_hasonlosag'; lk['szervezet'] += 1
            K.append(dict(tipus='haztulajdonos_szervezet', honnan=r['haz_id'], hova=sid, szerep='tulajdonos', bizonyossag=round(j, 2), modszer='048:cegnev', forras_id='INGC1933'))
        continue
    k = r.get('szemely_kulcs')
    if not k: continue
    if k in szemely_ids: r['szemely_id'] = k
    addrs = [(r['kerulet'], r['utca'], r['hazszam'], 'ingatlan')]
    if r['tulajdonos_lakcim'] and r['tulajdonos_lakcim'] != 'ugyanott':
        u, h = split_addr(r['tulajdonos_lakcim']); addrs.insert(0, (None, u, h, 'lakcim'))
    tid, b, how = link_person(k, addrs)
    if tid:
        r.update(tetel_id_kapcsolt=tid, kapcs_bizonyossag=b, kapcs_modszer=how); lk[how.split('(')[0] + ('_' + how.split('(')[1][:-1] if '(' in how else '')] += 1
        K.append(dict(tipus='haztulajdonos_telefon', honnan=r['haz_id'], hova=tid, szerep='tulajdonos', bizonyossag=b, modszer='048:' + how, forras_id='INGC1933'))

# ---------- 5. közjegyzői cégjegyzések ----------
KJD = json.load(open(KJ, encoding='utf-8'))
ok_rows = []; res_rows = []
KJADDR = re.compile(r'^Budapest\s*,?\s*([IVX]+)\s*\.?\s*(?:ker(?:ület)?\.?\s*)?,?\s*(.+?)\s+(\d+)\b')
own_by_name = collections.defaultdict(list)
for r in R:
    if r['tetel_tipus'] == 'ingatlan' and r.get('szemely_kulcs'): own_by_name[r['szemely_kulcs']].append(r)
own_firm = collections.defaultdict(list)
for r in R:
    if r['tetel_tipus'] == 'ingatlan' and r['tulajdonos_tipus'] == 'ceg':
        own_firm[' '.join(sorted(set(ftok(r['tulajdonos_nev']))))].append(r)
kstat = collections.Counter(); firms = {}
for rec in KJD['rekordok']:
    oid = 'KJ' + rec['id']
    ok_rows.append(dict(okirat_id=oid, jelzet=rec['j'], ev=int(rec['e']) if rec['e'].isdigit() else None, tipus=rec['u'], kozjegyzo=(re.search(r'VII\.\d+\.a', rec['j']) or [''])[0],
                        url='https://archives.hungaricana.hu/hu/lear/Kozjegyzoi/%s/' % rec['id'], letoltve=KJD['letoltve'][:10]))
    for i, p in enumerate(rec['p']):
        n = p.get('n', ''); m = re.split(r'\s*mint\s+(?:az|a)?\b\s*', n, maxsplit=1)
        nev = re.sub(r'\s+', ' ', m[0]).strip(); ceg = ''
        if len(m) > 1:
            ceg = re.sub(r'\s*(cég\s+)?(cégtulajdonos|képviselője|beltagja|tulajdonosa|cégvezetője|igazgatója)\.?\s*$', '', m[1]).strip()
            ceg = re.split(r'\s+(?:cég\b|cégnek|képviselő|Képviselő|igazgató|cégvezet|beltag|vezérigazg|budapesti\b|bu\.\.\.)', ceg)[0].strip(' ,.')
        szerep = re.search(r'(képviselője|tulajdonosa|beltagja|cégvezetője|igazgatója|cégtulajdonos)', n)
        lak = p.get('l', ''); am = KJADDR.match(lak)
        ker, u, h = (am.group(1), am.group(2), am.group(3)) if am else (None, '', '')
        g = geocode(ker, u, h) if ker in ROM else None
        k = pkey(nev)
        tid, b, how = link_person(k, [(ker, u, h, 'lakcim')] if u else [])
        sid, j = match_firm(ceg) if ceg else (None, 0)
        rid = '%s-%d' % (oid, i + 1)
        row = dict(resztvevo_id=rid, okirat_id=oid, nev=nev, ceg_nev=ceg, szerep=szerep.group(1) if szerep else ('' if not ceg else 'képviselő'),
                   foglalkozas=p.get('s', ''), cim_szoveg=lak, kerulet=ker or '', lat=round(g[0], 6) if g else None, lon=round(g[1], 6) if g else None,
                   geo_pontossag=g[2] if g else 'nincs', szemely_id=k if k in szemely_ids else '', szervezet_id=sid or '', tetel_id_kapcsolt=tid or '',
                   kapcs_bizonyossag=b or None, kapcs_modszer=how, haz_id_kapcsolt='')
        kstat['resztvevo'] += 1; kstat['cim_geokodolt'] += bool(g); kstat['tel_' + (how.split('(')[0] if how else 'nincs')] += 1
        if ceg:
            firms.setdefault(ceg, sid);
        if tid: K.append(dict(tipus='kozjegyzoi_telefon', honnan=rid, hova=tid, szerep='ugyanaz_a_szemely', bizonyossag=b, modszer='048:' + how, forras_id='BFLKJ'))
        if sid: K.append(dict(tipus='kepviselo', honnan=rid, hova=sid, szerep=row['szerep'], bizonyossag=round(j, 2), modszer='048:cegnev', forras_id='BFLKJ'))
        # háztulajdonos?
        best = None
        for o in own_by_name.get(k, []) if k else []:
            sc = 0.5 if sur_cnt[k.split('|')[0]] <= 3 and len(own_by_name[k]) <= 2 else 0
            if u:
                nk = M.nkey(clean_street(u))
                if o['tulajdonos_lakcim'] == 'ugyanott' and M.nkey(clean_street(o['utca'])) == nk and o['kerulet'] == ker:
                    sc = 0.95 if M.hsz(o['hazszam']) == M.hsz(h) else 0.75
                elif o['tulajdonos_lakcim'] != 'ugyanott':
                    ou, oh = split_addr(o['tulajdonos_lakcim'])
                    if M.nkey(clean_street(ou)) == nk: sc = 0.9 if M.hsz(oh) == M.hsz(h) else 0.7
            if sc and (not best or sc > best[1]): best = (o, sc)
        if best:
            row['haz_id_kapcsolt'] = best[0]['haz_id']; kstat['haztulajdonos_' + str(best[1])] += 1
            K.append(dict(tipus='kozjegyzoi_haztulajdonos', honnan=rid, hova=best[0]['haz_id'], szerep='ugyanaz_a_szemely', bizonyossag=best[1], modszer='048:nev+cim', forras_id='BFLKJ'))
        res_rows.append(row)
# cégek ↔ cégtulajdonú ingatlanok
fh = 0
for ceg, sid in firms.items():
    key = ' '.join(sorted(set(ftok(ceg))))
    for o in own_firm.get(key, []):
        fh += 1; K.append(dict(tipus='kozjegyzoi_ceg_ingatlan', honnan=ceg, hova=o['haz_id'], szerep='cég tulajdona', bizonyossag=0.8, modszer='048:cegnev_azonos', forras_id='BFLKJ'))
kstat['ceg'] = len(firms); kstat['ceg_telefonkonyvben'] = sum(1 for v in firms.values() if v); kstat['ceg_ingatlan_kapcsolat'] = fh

# ---------- 6. GPKG ----------
shutil.copy(SRC_DB, OUT)
con = sqlite3.connect(OUT)
for t in ['haztulajdonos', 'kozjegyzoi_okirat', 'kozjegyzoi_resztvevo']:
    con.execute(f'drop table if exists {t}'); con.execute('delete from gpkg_contents where table_name=?', (t,))
    try: con.execute('delete from gpkg_geometry_columns where table_name=?', (t,))
    except Exception: pass
con.execute("update forras set feldolgozas='szövegréteg (pypdf) + szabályalapú elemzés (048)' where forras_id='INGC1933'")
con.execute("update forras set feldolgozas='Hungaricana-rekordok, 543 okirat (047–048)', ev=1929 where forras_id='BFLKJ'")
con.commit(); con.close()
HCOLS = ['haz_id', 'forras_id', 'ev', 'oldal', 'kerulet', 'utca', 'hazszam', 'tetel_tipus', 'lasd', 'telekkonyvi_betet', 'helyrajzi_szam', 'terulet_negyszogol', 'terulet_m2',
         'emelet', 'amb_pengo', 'akb_pengo', 'rendeltetes', 'tulajdonos_nev', 'tulajdonos_tipus', 'no', 'tulajdonos_lakcim', 'szemely_kulcs', 'szemely_id', 'szervezet_id',
         'tetel_id_kapcsolt', 'kapcs_bizonyossag', 'kapcs_modszer', 'mai_utca', 'lat', 'lon', 'geo_pontossag', 'geo_modszer', 'utca_ellenorizendo', 'eredeti']
H = pd.DataFrame([{c: r.get(c) for c in HCOLS} for r in R])
gpd.GeoDataFrame(H, geometry=[Point(x, y) if x is not None and x == x else None for x, y in zip(H.lon, H.lat)], crs='EPSG:4326').to_file(OUT, layer='haztulajdonos', driver='GPKG')
RS = pd.DataFrame(res_rows)
gpd.GeoDataFrame(RS, geometry=[Point(x, y) if x is not None and x == x else None for x, y in zip(RS.lon, RS.lat)], crs='EPSG:4326').to_file(OUT, layer='kozjegyzoi_resztvevo', driver='GPKG')
con = sqlite3.connect(OUT)
pd.DataFrame(ok_rows).to_sql('kozjegyzoi_okirat', con, index=False)
con.execute("insert into gpkg_contents(table_name,data_type,identifier,description) values('kozjegyzoi_okirat','attributes','kozjegyzoi_okirat','BFL közjegyzői okiratok – cégjegyzési aláírás-hitelesítések (1929)')")
con.execute("delete from kapcsolat where forras_id in ('INGC1933','BFLKJ')")
pd.DataFrame(K).to_sql('kapcsolat', con, index=False, if_exists='append')
con.commit(); con.close()

ING = [r for r in R if r['tetel_tipus'] == 'ingatlan']
summary = dict(tetelek=dict(collections.Counter(r['tetel_tipus'] for r in R)), utcafej=len(D['heads']), utca_ellenorizendo=sum(r['utca_ellenorizendo'] for r in ING),
               geokod=dict(gs), tulajdonos_tipus=dict(collections.Counter(r['tulajdonos_tipus'] for r in ING)),
               kapcsolat_telefon=dict(lk), kozjegyzoi=dict(kstat), kapcsolatok_uj=dict(collections.Counter(k['tipus'] for k in K)))
json.dump(summary, open('/home/claude/work/ing/048_stat.json', 'w'), ensure_ascii=False, indent=1)
json.dump(R, open('/home/claude/work/ing/ing1933_geo.json', 'w'), ensure_ascii=False)
print(json.dumps(summary, ensure_ascii=False, indent=1))
