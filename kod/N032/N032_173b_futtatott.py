# 173b – Az 1933→1942 tulajdonosváltás időzítése az 1938-as háztulajdonosi címtár alapján
# Az 1938-as kötet csak nevet és lakcímet ad (kerületenként, ahol a ház fekszik), ezért tulajdonosszinten kapcsolunk:
# a kapcsolt (1933↔1942) házaknál a régi (A) és az új (B) tulajdonos szerepel-e az 1938-as kötetben a ház kerületében.
#   csak A → a váltás 1938 után (1938–1942); csak B → 1938 előtt (1933–1938); mindkettő / egyik sem → nem dönthető el.
# Kerület: az 1942-es kötet I–X. kerülete = az 1938-as adófelügyelőségi kerület (a XII. az I.-ben, a XIII. a VI.-ban – az 1942-es kötetben nincs).
import json, re, sys, collections, unicodedata
from rapidfuzz import process, fuzz
sys.path.insert(0, '/home/claude/N032/work/ing')
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
CIM = r'(?:(?:özv|dr|ifj|id|idősb|ifjabb|néhai|néh|br|báró|gr|gróf|hg|herczeg|herceg|v|vitéz|kk|kisk|kiskorú|kiskorúak|tb|m\. kir)\.?\s+)+'
def torzs(n):
    n = re.sub(r'^' + CIM, '', (n or '').strip(), flags=re.I)
    n = re.sub(r'^[a-záéíóöőúüű]+i\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', n)   # nemesi előnév (beczkói, belatini)
    n = re.split(r'\s+és\s+|,|\(|\s+sz\.\s', n)[0]
    return re.sub(r'[^a-z]', '', fold(n))[:10]
def utca(c):
    """utcanév-váz: a lakcím első szava(i) számok előtt, szóköz nélkül"""
    c = re.sub(r'^\s*(?:[IVX]+|Vl)\s*,\s*', '', c or '')
    m = re.match(r'([^\d]+?)\s*(?:u\.|utca|út|útja|ut|tér|krt\.?|körút|fasor|köz|sor|rakpart|lejtő|sétány|park|dűlő)?\s*(\d+)?', c)
    if not m: return None, None
    return re.sub(r'[^a-z]', '', fold(m.group(1)))[:7], m.group(2)
TIP = {'maganszemely': 'magan', 'hazaspar': 'magan', 'tulajdonostarsak': 'magan', 'hagyatek': 'magan', 'ceg': 'ceg', 'fovaros': 'kozt', 'allam': 'kozt', 'egyhazi': 'kozt', 'egyesulet': 'kozt'}

T38 = json.load(open('/home/claude/N032/work/ing38/ing1938.json'))
IDX = collections.defaultdict(lambda: collections.defaultdict(list))
for e in T38:
    k = torzs(e['tulajdonos_nev'])
    if len(k) >= 5: IDX[e['kerulet']][k].append(e)
KEYS = {k: list(v) for k, v in IDX.items()}
# városszintű tartalék: a kerületi besorolás az 1938-as kötetben nem mindig a ház kerülete (pl. lakóhely szerinti tétel);
# csak ritka névtörzsre (legfeljebb 2 tétel a városban), így a gyakori nevek (Kiss István) nem okoznak hamis találatot
VAROS = collections.defaultdict(list)
for e in T38:
    k = torzs(e['tulajdonos_nev'])
    if len(k) >= 7: VAROS[k].append(e)
VKEYS = [k for k, v in VAROS.items() if len(v) <= 2]

def keres(nev, ker, hutca, hszam):
    """visszaad: (talált, cím-egyezés) az 1938-as kötet adott kerületében"""
    k = torzs(nev)
    if len(k) < 5 or ker not in IDX: return None
    jel = IDX[ker].get(k)
    if not jel:
        m = process.extractOne(k, KEYS[ker], scorer=fuzz.ratio, score_cutoff=85)
        jel = IDX[ker][m[0]] if m else None
    if not jel and len(k) >= 7:
        m = process.extractOne(k, VKEYS, scorer=fuzz.ratio, score_cutoff=90)
        jel = VAROS[m[0]] if m else None
    if not jel: return False
    cim = any(utca(e['lakcim'])[0] and hutca and fuzz.ratio(utca(e['lakcim'])[0], hutca) >= 80 for e in jel)
    return 'cim' if cim else 'nev'

from importlib import util
s = util.spec_from_file_location('c', '/home/claude/N032/work/ing/172c_ingatlan1942_racs.py')
# a 172c csak a tulajdonos_valt-ért kell; a modul futtatása rácsot írna, ezért a függvényt itt ismételjük
def nevtorzs(n): return torzs(n)
def tulajdonos_valt(a, r):
    ta, tr = TIP.get(a.get('tulajdonos_tipus'), 'magan'), TIP.get(r['tulajdonos_tipus'], 'magan')
    if ta == tr == 'kozt': return False
    x, y = nevtorzs(a.get('tulajdonos_nev')), nevtorzs(r['tulajdonos_nev'])
    if not x or not y: return False
    return max(fuzz.ratio(x, y), fuzz.ratio(x[:6], y[:6])) < 75

A = {r['haz_id']: r for r in json.load(open('/home/claude/N032/work/ing/ing1933_geo.json'))}
B = [r for r in json.load(open('/home/claude/N032/work/ing/ing1942_geo.json')) if r['tetel_tipus'] == 'ingatlan' and r.get('haz1933')]
out, st = [], collections.Counter()
for r in B:
    a = A.get(r['haz1933'])
    if not a: continue
    ker = r['kerulet']; hu = re.sub(r'[^a-z]', '', fold(re.sub(r'-?(utca|út|tér|körút|köz|fasor|sor|rakpart).*$', '', r['utca'])))[:7]
    valt = tulajdonos_valt(a, r)
    fa = keres(a.get('tulajdonos_nev'), ker, hu, r['hazszam'])
    fb = keres(r['tulajdonos_nev'], ker, hu, r['hazszam']) if valt else fa
    if fa is None or fb is None: idoz = 'nincs_nev'
    elif not valt: idoz = 'nincs_valtas'
    elif fa and not fb: idoz = '1938_utan'
    elif fb and not fa: idoz = '1938_elott'
    elif fa and fb:
        # mindkettő szerepel: ha csak az egyik lakcíme egyezik a házzal, az dönt
        idoz = '1938_utan' if fa == 'cim' and fb == 'nev' else '1938_elott' if fb == 'cim' and fa == 'nev' else 'mindketto'
    else: idoz = 'egyik_sem'
    st[(valt, idoz)] += 1
    out.append(dict(haz1942=r['haz_id'], haz1933=a['haz_id'], kerulet=ker, lat=r.get('lat'), lon=r.get('lon'), valt=valt,
                    talalt_a=fa, talalt_b=fb, idozites=idoz, tip33=TIP.get(a.get('tulajdonos_tipus'), 'magan'), tip42=TIP.get(r['tulajdonos_tipus'], 'magan')))
json.dump(out, open('/home/claude/N032/work/ing38/173b_idozites.json', 'w'), ensure_ascii=False)
nv = [o for o in out if not o['valt'] and o['talalt_a'] is not None]
print('változatlan tulajdonos, 1938-ban megtalálva:', round(sum(bool(o['talalt_a']) for o in nv) / len(nv), 3), len(nv))
V = [o for o in out if o['valt']]
print('váltás:', len(V), collections.Counter(o['idozites'] for o in V))
