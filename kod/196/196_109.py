# 109 – 1945 utáni (és más) átnevezések miatt geokódolatlanul maradt tételek pótlása adatvezérelt konkordanciával
# Probléma: pl. 1950-ben a „Lenin-körút” (824 tétel) és a „Sztálin-út” (529) nem kapott helyet, mert a mai névre nem volt megfeleltetés.
# Módszer (névtábla és találgatás nélkül): ugyanaz az előfizető (hívószám, illetve névkulcs) ugyanazzal a házszámmal egy szomszédos kötetben
# már geokódolt címen szerepel → szavazat „(kerület, korabeli utcanév) → mai utca”. Elfogadás: ≥ 3 szavazat és ≥ 70% egyetértés.
# Ezután a tétel az OSM-címpontra kerül (mai utca + házszám), ennek hiányában az utca OSM-pontjainak középpontjára (utcaszintű pontosság).
# Kerületenként külön dönt (pl. Lenin-körút VI. → Teréz körút, VII. → Erzsébet körút).
# A geokódolt alapállapotra fut (a mentés visszaállítása után, a 102 előtt); a tetelek_<év>_geo.json fájlokat írja.
import json, re, collections, unicodedata, sys
EVEK = {'06': 1906, '17': 1917, '36': 1936, '45': 1945, '46': 1946, '47': 1947, '48': 1948, '49': 1949, '50': 1950}
W = '/home/claude/w{}/tetelek_19{}_geo.json'
OSM = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv'

def tel(x): return re.sub(r'\D', '', x or '')
def hsz(x): m = re.match(r'\s*(\d+)', x or ''); return m.group(1) if m else ''
def nevk(x):
    x = unicodedata.normalize('NFKD', (x or '').lower()).encode('ascii', 'ignore').decode()
    w = re.findall(r'[a-z]{3,}', x); return ' '.join(w[:2])
def utk(x):   # korabeli utcanév kulcs (OCR-szemét nélkül)
    x = re.sub(r'^[^A-ZÁÉÍÓÖŐÚÜŰ]*', '', x or ''); x = re.sub(r'^([IVXLÍ]\.?|[A-Z])\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', x)
    return unicodedata.normalize('NFKD', x.lower()).encode('ascii', 'ignore').decode().replace('cz', 'c')

G = {k: json.load(open(W.format(k, k))) for k in EVEK}
# ismert (geokódolt) címek: hívószám+házszám és névkulcs+házszám → mai utca
ISM = collections.defaultdict(collections.Counter)
for k, g in G.items():
    for x in g:
        if x.get('geo_pontossag') in ('hazszam', 'utca') and x.get('mai_utca') and hsz(x.get('hsz')):
            h = hsz(x.get('hsz'))
            if len(tel(x.get('szam'))) >= 4: ISM[('t', tel(x['szam']), h)][x['mai_utca']] += 1
            if nevk(x.get('teljes_nev')): ISM[('n', nevk(x['teljes_nev']), h)][x['mai_utca']] += 1
# szavazás a geokódolatlan tételekre
SZ = collections.defaultdict(collections.Counter)
for k, g in G.items():
    for x in g:
        if x.get('geo_pontossag') != 'nincs' or not x.get('utca') or not hsz(x.get('hsz')): continue
        kulcs = (x.get('kerulet') or '', utk(x['utca']))
        h = hsz(x['hsz'])
        for kk in (('t', tel(x.get('szam')), h), ('n', nevk(x.get('teljes_nev')), h)):
            if kk in ISM:
                m, _ = ISM[kk].most_common(1)[0]; SZ[kulcs][m] += 1
KONK = {}
for kulcs, c in SZ.items():
    m, db = c.most_common(1)[0]; ossz = sum(c.values())
    if db >= 3 and db >= 0.7 * ossz: KONK[kulcs] = (m, db, ossz)
# kézi kiegészítés, ahol a szavazás nem dönt (az előző kötetben a cím hiányos): ismert, dokumentált átnevezések
KEZI = {('VI', 'lenin-korut'): 'Teréz körút', ('VII', 'lenin-korut'): 'Erzsébet körút'}   # 1950: Teréz és Erzsébet körút → Lenin körút
for kk, m in KEZI.items(): KONK[kk] = (m, 0, 0)
KONK.pop(('', 'lenin-korut'), None)   # kerületjel nélkül nem dönthető el, melyik körútszakasz
# OSM-címpontok
PT = {}; UTP = collections.defaultdict(list)
for l in open(OSM, encoding='utf-8'):
    f = l.rstrip('\n').split('\t')
    if len(f) < 6 or f[0] == '@type': continue
    try: la, lo = float(f[2]), float(f[3])
    except ValueError: continue
    PT[(f[4], hsz(f[5]))] = (la, lo); UTP[f[4]].append((la, lo))
SZAMOS = {}
for (u, hh), pt in PT.items():
    if hh: SZAMOS.setdefault(u, []).append((int(hh), pt))
for u in SZAMOS: SZAMOS[u].sort()
TART = {}   # (kötet, (kerület, korabeli név)) → a kötetben előforduló házszámok tartománya
for k, g in G.items():
    for x in g:
        kk = (x.get('kerulet') or '', utk(x.get('utca') or '')); h = hsz(x.get('hsz'))
        if kk in KONK and h:
            a, b = TART.get((k, kk), (10**6, 0)); TART[(k, kk)] = (min(a, int(h)), max(b, int(h)))
pot = collections.Counter(); hs = collections.Counter()
for k, g in G.items():
    for x in g:
        if x.get('geo_pontossag') != 'nincs' or not x.get('utca'): continue
        kk = (x.get('kerulet') or '', utk(x['utca']))
        if kk not in KONK: continue
        mai = KONK[kk][0]; h = hsz(x.get('hsz'))
        if (mai, h) in PT:
            x['lat'], x['lon'] = PT[(mai, h)]; x['geo_pontossag'] = 'hazszam'
        elif SZAMOS.get(mai) and h:
            # a házszám nem létezik ma (pl. az 1950-es egységes Lenin-körúti számozás): a kötet csoportjában elfoglalt sorrendi helye szerint
            # a mai utca számozott címpontjainak azonos kvantilisére kerül – az utca mentén, sorrendhelyesen, de csak utcaszintű pontossággal
            lo_, hi_ = TART[(k, kk)]; q = (int(h) - lo_) / max(1, hi_ - lo_)
            sp = SZAMOS[mai]; x['lat'], x['lon'] = sp[min(len(sp) - 1, max(0, round(q * (len(sp) - 1))))][1]; x['geo_pontossag'] = 'utca'
        elif UTP.get(mai):
            p = UTP[mai]; x['lat'] = sum(a for a, _ in p) / len(p); x['lon'] = sum(b for _, b in p) / len(p); x['geo_pontossag'] = 'utca'
        else: continue
        x['mai_utca'] = mai; x['geo_modszer'] = 'atnevezes_konkordancia'
        pot[EVEK[k]] += 1; hs[(EVEK[k], x['geo_pontossag'])] += 1
for k, g in G.items(): json.dump(g, open(W.format(k, k), 'w'), ensure_ascii=False)
json.dump({f'{a[0]}|{a[1]}': v for a, v in sorted(KONK.items())}, open('/home/claude/work/code/109_konkordancia.json', 'w'), ensure_ascii=False, indent=0)
print('konkordancia-sor:', len(KONK), '· pótolt tétel:', dict(pot), '· pontosság:', dict(hs))
for a, v in sorted(KONK.items(), key=lambda z: -z[1][2])[:25]: print(' ', a, '→', v)
