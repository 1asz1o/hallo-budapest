# H007 – az 1942→1933 házkapcsolás (172b) javítása.
# 1) Kerületeltérés: a 172b a helyrajzi számot kerület nélkül hasonlította, ezért a kis hrsz-ek (1, 2, 3…) más kerület házához kötődtek.
#    Ezeket kerületen belül újrakapcsoljuk (hrsz → hrsz-főszám+utca → telekkönyvi betét+utca → kerület+utca+házszám); ha nem sikerül,
#    a kapcsolat és a kapcsolatból származó koordináta törlődik.
# 2) Többszörös kapcsolat (több 1942-es tétel ugyanarra az 1933-as házra): 1:1 szabály, a H006 mintájára:
#    a) ha egy tétel hrsz-e egyezik az 1933-as házéval, az marad; ha több ilyen van, az utcát és házszámot is egyeztető;
#    b) ha egyik sem egyezik, de minden tétel azonos hrsz-ű és utcájú (kettős közlés), egy marad;
#    c) a többi `kapcs_biztos=False` (a kapcsolat megmarad, a változási mutatókban nem számít).
#    Az eltérő utcájú, visszaminősített tételeket cím szerint újrakapcsoljuk; ha nem sikerül, a (rossz házból vett) koordinátájuk törlődik.
# 3) Egyedi kapcsolat eltérő utcával és legfeljebb háromjegyű, törtrész nélküli hrsz-szel: ugyanígy cím szerinti újrakapcsolás vagy koordináta törlése
#    (a kis hrsz-ek kerületen belül is ismétlődnek a különböző kataszteri községekben).
#    Kivétel az 1) alól: azonos utca és hrsz eltérő kerülettel (kerülethatáron fekvő utca) – a kapcsolat marad.
import csv, re, sys, json, collections, unicodedata
C33, C42, OUT = sys.argv[1:4]
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
def vaz(u):
    u = re.sub(r'[\s\-]*(utca|uica|u\.|út|ut|útja|tér|ter|körút|korut|krt\.?|köz|koz|fasor|sor|rakpart|lejtő|sétány|dűlő|lépcső|park|híd|tere)\b.*$', '', (u or '').strip(), flags=re.I)
    return re.sub(r'[^a-z]', '', fold(u))[:7]
nh = lambda h: re.sub(r'[^\d/]', '', h or '').strip('/')
hn1 = lambda h: (re.match(r'\d+', (h or '').strip()) or [None])[0]
A = list(csv.DictReader(open(C33, encoding='utf-8-sig'), delimiter=';')); A = [a for a in A if a['tetel_tipus'] == 'ingatlan']; AH = {a['haz_id']: a for a in A}
ih, ihf, itb, iad = (collections.defaultdict(list) for _ in range(4))
for a in A:
    for h in re.split(r'[,;]|\s+és\s+', a['helyrajzi_szam'] or ''):
        if nh(h): ih[(a['kerulet'], nh(h))].append(a); ihf[(a['kerulet'], nh(h).split('/')[0])].append(a)
    if a['telekkonyvi_betet']: itb[(a['kerulet'], a['telekkonyvi_betet'])].append(a)
    if hn1(a['hazszam']): iad[(a['kerulet'], vaz(a['utca']), hn1(a['hazszam']))].append(a)
def hrszek(a): return {nh(h) for h in re.split(r'[,;]|\s+és\s+', a['helyrajzi_szam'] or '') if nh(h)}
def ujra(r, csak_cim=False):
    k, u, h, n = r['kerulet'], vaz(r['utca']), nh(r['helyrajzi_szam']), hn1(r['hazszam'])
    if not csak_cim:
        L = ih.get((k, h))
        if L:
            s = [x for x in L if vaz(x['utca']) == u]; return (s or L)[0], 'hrsz'
        if h:
            L = [x for x in ihf.get((k, h.split('/')[0]), []) if vaz(x['utca']) == u]
            if L: return L[0], 'hrsz_foszam_utca'
        L = [x for x in itb.get((k, r['telekkonyvi_betet']), []) if vaz(x['utca']) == u]
        if L: return L[0], 'tb_utca'
    if n and (k, u, n) in iad: return iad[(k, u, n)][0], 'cim'
    return None, None
R = list(csv.DictReader(open(C42, encoding='utf-8-sig'))); cols = list(R[0].keys())
for c in ('kapcs_biztos', 'haz1933_eredeti', 'H007'): 
    if c not in cols: cols.append(c)
for r in R:
    for c in ('kapcs_biztos', 'haz1933_eredeti', 'H007'): r.setdefault(c, '')
st = collections.Counter()
def athelyez(r, a, mod, ok):
    """új kapcsolat; a koordináta az új házé (ha volt a régiből vett koordináta, vagy nem volt)"""
    regi = AH.get(r['haz1933']) if r['haz1933'] else None
    geo_regi = regi is not None and r['lat'] and regi['lat'] and abs(float(r['lat']) - float(regi['lat'])) < 1e-9 and abs(float(r['lon']) - float(regi['lon'])) < 1e-9
    r['haz1933_eredeti'] = r['haz1933_eredeti'] or r['haz1933']; r['H007'] = ok
    if a is None:
        r['haz1933'] = ''; r['kapcs_modszer'] = ''
        if geo_regi: r['lat'] = r['lon'] = ''; r['geo_pontossag'] = 'H007_torolve'; st[ok + '_geo_torolve'] += 1
        return
    r['haz1933'] = a['haz_id']; r['kapcs_modszer'] = mod + '_H007'
    if (geo_regi or not r['lat']) and a['lat']: r['lat'], r['lon'], r['geo_pontossag'] = a['lat'], a['lon'], a['geo_pontossag'] or 'hazszam'
    elif geo_regi: r['lat'] = r['lon'] = ''; r['geo_pontossag'] = 'H007_torolve'; st[ok + '_geo_torolve'] += 1
I = [r for r in R if r['tetel_tipus'] == 'ingatlan']
# hrszek már definiálva
# 1) kerületeltérés (kivéve: azonos utca és hrsz – kerülethatáron fekvő utca)
for r in I:
    if r['haz1933'] and AH[r['haz1933']]['kerulet'] != r['kerulet']:
        if vaz(r['utca']) == vaz(AH[r['haz1933']]['utca']) and nh(r['helyrajzi_szam']) in hrszek(AH[r['haz1933']]): st['kerulet_hatar_megtartva'] += 1; continue
        a, mod = ujra(r); athelyez(r, a, mod, 'kerulet'); st['kerulet_' + ('ujra_' + mod if a else 'torolve')] += 1
# 2) többszörös kapcsolatok
def csoportok():
    g = collections.defaultdict(list)
    for r in I:
        if r['haz1933']: g[r['haz1933']].append(r)
    return g
for r in I: r['kapcs_biztos'] = 'True' if r['haz1933'] else ''
demote = []
for hid, L in csoportok().items():
    if len(L) < 2: continue
    a = AH[hid]; H = hrszek(a); ua, na = vaz(a['utca']), hn1(a['hazszam'])
    sc = lambda r: (nh(r['helyrajzi_szam']) in H, vaz(r['utca']) == ua, hn1(r['hazszam']) == na)
    E = [r for r in L if sc(r)[0]]
    keep = None
    if len(E) == 1: keep, typ = E[0], 'a'
    elif E:
        E2 = sorted([r for r in E if sc(r)[1] or sc(r)[2]], key=lambda r: (not (sc(r)[1] and sc(r)[2]), not sc(r)[1]))
        keep, typ = (E2[0], 'a') if E2 else (None, 'c')
    elif len({(nh(r['helyrajzi_szam']), vaz(r['utca'])) for r in L}) == 1 and nh(L[0]['helyrajzi_szam']): keep, typ = L[0], 'b'
    else: typ = 'c'
    st['csoport_' + typ] += 1; st['csoport_tetel'] += len(L)
    for r in L:
        if r is not keep: r['kapcs_biztos'] = 'False'; demote.append(r)
# a visszaminősített, eltérő utcájú tételek: cím szerinti újrakapcsolás
for r in demote:
    if vaz(r['utca']) != vaz(AH[r['haz1933']]['utca']):
        a, mod = ujra(r, csak_cim=True)
        if a and a['haz_id'] != r['haz1933']:
            athelyez(r, a, mod, 'tobbszoros'); st['tobbszoros_ujra_cim'] += 1
        else:
            athelyez(r, None, None, 'tobbszoros'); r['kapcs_biztos'] = ''; st['tobbszoros_torolve'] += 1
    else: st['tobbszoros_visszaminositve_azonos_utca'] += 1
# 3) egyedi, eltérő utcájú, kis hrsz-ű kapcsolatok
for r in I:
    if r['kapcs_biztos'] == 'True' and r['kapcs_modszer'] == 'hrsz' and vaz(r['utca']) != vaz(AH[r['haz1933']]['utca']) and re.fullmatch(r'\d{1,3}', nh(r['helyrajzi_szam'])):
        a, mod = ujra(r, csak_cim=True)
        athelyez(r, a, mod, 'kis_hrsz'); st['kis_hrsz_' + ('ujra_cim' if a else 'torolve')] += 1
# az újrakapcsolások után újra: egy 1933-as házra legfeljebb egy biztos tétel (az eredeti biztos marad előnyben)
for hid, L in csoportok().items():
    B = [r for r in L if r['kapcs_biztos'] == 'True']
    if len(B) > 1:
        B.sort(key=lambda r: r['kapcs_modszer'].endswith('_H007'))
        for r in B[1:]: r['kapcs_biztos'] = 'False'; st['utolagos_visszaminosites'] += 1
for r in I:
    if not r['haz1933']: r['kapcs_biztos'] = ''
st['biztos'] = sum(r['kapcs_biztos'] == 'True' for r in I); st['nem_biztos'] = sum(r['kapcs_biztos'] == 'False' for r in I)
st['kapcsolt_elotte'] = 13332; st['kapcsolt_utana'] = sum(bool(r['haz1933']) for r in I)
with open(OUT + '172_ingatlanok_1942.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(R)
json.dump(dict(st), open(OUT + 'H007_stat.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(dict(st), ensure_ascii=False, indent=0))
