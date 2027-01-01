# 229 – személy–cég kapcsolatok az 1906-os telefonkönyvből (igazgató, vezérigazgató, cégvezető, beltag stb.), a részvénytársaságokhoz kötve
import json, re, unicodedata
from rapidfuzz import fuzz, process
T = json.load(open('/home/claude/fs/srv/data/elofizetok_1906.json'))
canon = json.load(open('/home/claude/fs/rt/rt_kanonikus.json'))
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
SZEREP = r'(vezérigazgató|vezető igazgató|igazgató|ügyvezető igazgató|cégvezető|beltag|elnök|alelnök|titkár|főkönyvelő|ügyvezető)'
NEV = r"([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű'\-]+(?: [A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\.]*){1,3}(?: dr\.)?)"
# A: cégtétel, zárójelben a vezető: „Atlantica tengerhajózási r. t. (Pollacsek Jenő vezérigazgató)”
PA = re.compile(r'^(?P<ceg>.+?)\s*\((?:dr\.\s*)?' + NEV + r'\s+(?P<sz>[a-zéáő ]*' + SZEREP + r')\)')
# B: személytétel: „Benes József a «Hungária» műtrágya ... r. t. központi igazgatója”, „Beer Arthur az Engl Bernát és Társa czég beltagja”
PB = re.compile(r'^' + NEV + r'.*?\baz?\s+(?P<ceg>.+?)\s+(?P<sz>[a-zéáő ]*(vezérigazgató|igazgató|cégvezető|beltag|elnök|alelnök|titkár|főkönyvelő))(ja|je|a|e)\b')
STOP = set('es a az r t rt reszvenytarsasag tarsasag budapesti budapest magyar elso czeg ceg igazgatosaga'.split())
def nrm(s):
    s = fold(s); s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'r\.\s*-?\s*t\.?|reszvenytarsasag|\brt\b', ' ', s)
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', s)).strip()
CN = [nrm(c['nev']) for c in canon]
def rt_kot(ceg):
    n = nrm(ceg)
    if len([w for w in n.split() if len(w) > 3 and w not in STOP]) == 0: return None
    dw = {w for w in n.split() if len(w) > 4 and w not in STOP}
    for cand, sc, j in process.extract(n, CN, scorer=fuzz.token_set_ratio, score_cutoff=85, limit=5):
        cw = {w for w in cand.split() if len(w) > 4 and w not in STOP}
        if len(dw & cw) >= min(2, len(dw), len(cw)) and fuzz.partial_ratio(n, cand) >= 80: return j
    return None
out = []
for i, t in enumerate(T['tetelek']):
    s = (t[2] or '').replace('«', '').replace('»', '')
    for tip, P in (('A', PA), ('B', PB)):
        m = P.search(s)
        if not m: continue
        nev = m.group(2 if tip == 'A' else 1).strip(); ceg = m.group('ceg').strip(' ,.–-')
        if tip == 'A': nev = m.group(2).strip()
        k = rt_kot(ceg)
        out.append(dict(i=i, tip=tip, szemely=nev, szerep=m.group('sz').strip(), ceg=ceg[:120], rt=k,
                        rt_nev=canon[k]['nev'] if k is not None else None, lon=t[0], lat=t[1], cim=t[4]))
        break
json.dump(out, open('/home/claude/fs/rt/rt_vezetok_1906.json', 'w'), ensure_ascii=False, indent=0)
print('kapcsolat', len(out), 'ebből rt-hez kötve', sum(o['rt'] is not None for o in out), 'különböző rt', len({o['rt'] for o in out if o['rt'] is not None}))
for o in out[:30]: print(o['tip'], o['szemely'], '|', o['szerep'], '|', o['ceg'][:50], '→', o['rt_nev'])
