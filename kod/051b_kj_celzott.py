# 051b – célzott közjegyzői rekordok (565 okirat, 1925–1935) betöltése és összekötése
import sys, re, json, collections, sqlite3, unicodedata
sys.path.insert(0, '/home/claude/work/geo')
import geokod as G, match_osm as M
import pandas as pd, geopandas as gpd
from shapely.geometry import Point
P = '/home/claude/work/ing/048_hallo_budapest_1929-1933.gpkg'
L = open('/mnt/user-data/uploads/AI_BP_TELEFON/051_kj_celzott.txt', encoding='utf-8').read().split('\n')
Q = dict(x.split('=', 1) for x in L[1].split('§') if '=' in x)
U = dict(x.split('=', 1) for x in L[2].split('§') if '=' in x)
F = dict(x.split('=', 1) for x in L[3].split('§') if '=' in x)
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
src = open('/home/claude/work/ing/048_adatbazis.py', encoding='utf-8').read()
ns = {}; exec("import re,json\n" + src[src.index("UIX ="):src.index("for r in R:\n    hs")], ns); cs = ns['clean_street']
con = sqlite3.connect(P)
T = pd.read_sql("select tetel_id,nev,kerulet,utca,hazszam,elofizeto_tipus from tetel where forras_id='TK1929B' and tipus in ('fo','al')", con)
SZ = pd.read_sql('select szervezet_id,nev from szervezet', con)
szemely_ids = set(pd.read_sql('select szemely_id from szemely', con).szemely_id)
R = json.load(open('/home/claude/work/ing/ing1933_geo.json'))
PREF = re.compile(r'^(?:(?:özv|dr|ifj|id|néhai|kk|br|báró|gr|gróf|v|vitéz|lovag)\.?,?\s+)+', re.I)
def pkey(n):
    n = PREF.sub('', (n or '').strip(" .,'\"„")).strip()
    n = re.split(r'\s+és\s+|,|\(', n)[0]; n = re.sub(r'\s+(dr|id|ifj)\.?$', '', n)
    m = re.match(r"^([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüűA-Z\-']{2,})\s+([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{2,})", n)
    return fold(m.group(1)) + '|' + fold(m.group(2)) if m else None
tel_by = collections.defaultdict(list); surc = collections.Counter()
for a in T.itertuples():
    if a.elofizeto_tipus == 'szervezet': continue
    k = pkey(a.nev)
    if k: tel_by[k].append(a); surc[k.split('|')[0]] += 1
STOP = set('rt r t reszvenytarsasag reszvenytarsasaga ceg cege a az es kft kepviseloje budapest budapesti magyar sz szam alatti'.split())
def ftok(s): return [w for w in re.findall(r'[a-z0-9]+', fold(re.sub(r'r\.\s?-?\s?t\.?', ' rt ', s or ''))) if w not in STOP and len(w) > 1]
fidx = collections.defaultdict(set); ftk = {}
for s in SZ.itertuples():
    t = ftok(s.nev); ftk[s.szervezet_id] = set(t)
    for w in t[:3]: fidx[w].add(s.szervezet_id)
def mfirm(n):
    t = set(ftok(n))
    if not t: return None, 0
    best = (None, 0)
    for c in set().union(*[fidx.get(w, set()) for w in list(t)[:3]]):
        if ftk[c]:
            j = len(t & ftk[c]) / len(t | ftk[c])
            if j > best[1]: best = (c, j)
    return best if best[1] >= 0.6 else (None, best[1])
ADDR = re.compile(r'^\s*([IVX]+)\s*\.?\s*(?:ker\.?\s*)?,?\s*(.+?)\s+(\d+)')
def link_person(k, ker, u, h):
    if not k: return None, 0, ''
    c = tel_by.get(k, [])
    if u:
        nk = M.nkey(cs(u)); hh = M.hsz(h)
        for a in c:
            if M.nkey(cs(a.utca)) == nk and (not ker or a.kerulet == ker) and hh and M.hsz(a.hazszam) == hh: return a.tetel_id, 0.95, 'nev+cim(lakcim)'
        for a in c:
            if M.nkey(cs(a.utca)) == nk and (not ker or a.kerulet == ker): return a.tetel_id, 0.75, 'nev+utca(lakcim)'
    if len(c) == 1 and surc[k.split('|')[0]] <= 3: return c[0].tetel_id, 0.5, 'csak_nev_ritka'
    return None, 0, ''
own = collections.defaultdict(list)
for r in R:
    if r['tetel_tipus'] == 'ingatlan' and r.get('szemely_kulcs'): own[r['szemely_kulcs']].append(r)
ownfirm = collections.defaultdict(list)
for r in R:
    if r['tetel_tipus'] == 'ingatlan' and r['tulajdonos_tipus'] == 'ceg': ownfirm[' '.join(sorted(set(ftok(r['tulajdonos_nev']))))].append(r)
def split_addr(s):
    m = re.match(r'^(.*?\D)\s*(\d+)', (s or '').strip(' .,')); return (m.group(1).strip(' ,'), m.group(2)) if m else (s, '')
def link_owner(k, ker, u, h):
    best = None
    for o in own.get(k, []) if k else []:
        sc = 0.5 if surc[k.split('|')[0]] <= 3 and len(own[k]) <= 8 else 0
        if u:
            nk = M.nkey(cs(u))
            if o['tulajdonos_lakcim'] == 'ugyanott' and M.nkey(cs(o['utca'])) == nk and o['kerulet'] == ker: sc = 0.95 if M.hsz(o['hazszam']) == M.hsz(h) else 0.75
            elif o['tulajdonos_lakcim'] != 'ugyanott':
                ou, oh = split_addr(o['tulajdonos_lakcim'])
                if M.nkey(cs(ou)) == nk: sc = 0.9 if M.hsz(oh) == M.hsz(h) else 0.7
        if sc and (not best or sc > best[1]): best = (o, sc)
    return best
exist = set(pd.read_sql('select okirat_id from kozjegyzoi_okirat', con).okirat_id)
okr, res, K = [], [], []; st = collections.Counter(); firms = {}
for line in L[4:]:
    if not line.strip(): continue
    rid, j, u, qs, pp = line.split('|', 4)
    oid = 'KJ' + rid
    m = re.search(r'- (\d{4}) -', j)
    cels = [Q.get(x, '') for x in qs.split(',') if x]
    if oid in exist: st['mar_megvolt'] += 1; continue
    okr.append(dict(okirat_id=oid, jelzet='VII.' + j, ev=int(m.group(1)) if m else None, tipus=U.get(u, ''), kozjegyzo=j.split(' - ')[0], url=f'https://archives.hungaricana.hu/hu/lear/Kozjegyzoi/{rid}/', letoltve='2026-11-18', gyujtes='051_celzott', celnev=' / '.join(cels)))
    for i, p in enumerate(pp.split('¦')):
        f = p.split('~'); nm = f[0]; stt = f[1] if len(f) > 1 else ''; lak = f[2] if len(f) > 2 else ''
        ceg = ''; szerep = ''
        if '@' in nm:
            nm, rest = nm.split('@', 1); fi, _, rl = rest.partition(':'); ceg = F.get(fi, ''); szerep = {'tula': 'tulajdonosa', 'belt': 'beltagja', 'cégv': 'cégvezetője', 'igaz': 'igazgatója', 'cégt': 'cégtulajdonos'}.get(rl, 'képviselő')
        nm = nm.strip(' ,')
        is_firm = not ceg and bool(re.search(r'\b(Rt|rt|Bank|Társaság|Takarékpénztár|Vállalat|Egyesület|Szövetkezet|gyár|Kft)\b', nm))
        am = ADDR.match(lak) if lak else None
        ker, us, hs = (am.group(1), am.group(2), am.group(3)) if am and am.group(1) in ROM else (None, '', '')
        k = None if is_firm else pkey(nm)
        tid, b, how = link_person(k, ker, us, hs)
        sid, jj = mfirm(ceg or (nm if is_firm else ''))
        ob = None if is_firm else link_owner(k, ker, us, hs)
        g = None
        if ker:
            bb, yr, ip = G.resolve(ker, '', cs(us))
            if bb:
                pts = G.street_pts(bb[1], M.ALLOW.get(ker)); hh = M.hsz(hs)
                hit = [x for x in pts if x[3] == hh]
                if hit: g = hit[0]
        rrid = f'{oid}-{i+1}'
        res.append(dict(resztvevo_id=rrid, okirat_id=oid, nev=nm, ceg_nev=ceg if ceg else (nm if is_firm else ''), szerep=szerep or ('cég' if is_firm else ''), foglalkozas=stt, cim_szoveg=lak,
                        kerulet=ker or '', lat=g[0] if g else None, lon=g[1] if g else None, geo_pontossag='hazszam' if g else 'nincs', szemely_id=k if k in szemely_ids else '',
                        szervezet_id=sid or '', tetel_id_kapcsolt=tid or '', kapcs_bizonyossag=b or None, kapcs_modszer=how, haz_id_kapcsolt=ob[0]['haz_id'] if ob else ''))
        st['resztvevo'] += 1; st['tel_' + (how.split('(')[0] if how else 'nincs')] += 1; st['haz'] += bool(ob); st['cimes'] += bool(ker); st['ceg_kepviselet'] += bool(ceg)
        if tid: K.append(dict(tipus='kozjegyzoi_telefon', honnan=rrid, hova=tid, szerep='ugyanaz_a_szemely', bizonyossag=b, modszer='051:' + how, forras_id='BFLKJ'))
        if sid: K.append(dict(tipus='kepviselo', honnan=rrid, hova=sid, szerep=szerep or 'cég', bizonyossag=round(jj, 2), modszer='051:cegnev', forras_id='BFLKJ'))
        if ob: K.append(dict(tipus='kozjegyzoi_haztulajdonos', honnan=rrid, hova=ob[0]['haz_id'], szerep='ugyanaz_a_szemely', bizonyossag=ob[1], modszer='051:nev+cim', forras_id='BFLKJ'))
        fn = ceg or (nm if is_firm else '')
        if fn: firms[fn] = sid
old_firms = set(pd.read_sql("select honnan from kapcsolat where tipus='kozjegyzoi_ceg_ingatlan'", con).honnan)
fh = 0
for fn in firms:
    key = ' '.join(sorted(set(ftok(fn))))
    if not key or fn in old_firms: continue
    for o in ownfirm.get(key, []):
        fh += 1; K.append(dict(tipus='kozjegyzoi_ceg_ingatlan', honnan=fn, hova=o['haz_id'], szerep='cég tulajdona', bizonyossag=0.8, modszer='051:cegnev_azonos', forras_id='BFLKJ'))
st['uj_okirat'] = len(okr); st['ceg'] = len(firms); st['ceg_telefonkonyvben'] = sum(1 for v in firms.values() if v); st['ceg_ingatlan_kapcsolat'] = fh
# írás
O = pd.read_sql('select * from kozjegyzoi_okirat', con)
for c in ['gyujtes', 'celnev']:
    if c not in O.columns: O[c] = '047_kulcsszavas' if c == 'gyujtes' else ''
O = pd.concat([O, pd.DataFrame(okr)], ignore_index=True)
con.execute('drop table kozjegyzoi_okirat'); con.commit()
O.to_sql('kozjegyzoi_okirat', con, index=False)
pd.DataFrame(K).to_sql('kapcsolat', con, index=False, if_exists='append'); con.commit(); con.close()
old = gpd.read_file(P, layer='kozjegyzoi_resztvevo')
new = gpd.GeoDataFrame(pd.DataFrame(res), geometry=[Point(x, y) if x is not None else None for x, y in zip([r['lon'] for r in res], [r['lat'] for r in res])], crs=4326)
gpd.GeoDataFrame(pd.concat([old, new], ignore_index=True), crs=4326).to_file(P, layer='kozjegyzoi_resztvevo', driver='GPKG')
json.dump(dict(st), open('/home/claude/work/ing/051b_stat.json', 'w'), ensure_ascii=False, indent=1)
print(dict(st))
