import json, re, unicodedata
D = '/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'
EVEK = [1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950]
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
TIP = r'(utca|utja|ut|u|korut|krt|ter|tere|rakpart|rkp|sor|koz|fasor|lejto|setany|park|liget|telep)'
def nstreet(s):
    s = re.sub(r'[^a-z ]', ' ', fold(s)); s = re.sub(r'\b' + TIP + r'\b', ' ', s); return re.sub(r'\s+', '', s)
def hely(cim):
    m = re.match(r'^\s*([IVX]+)\.?\s+(.*?)\s*(\d+)', cim or '')
    return (m.group(1), nstreet(m.group(2)), int(m.group(3))) if m else None
TITLES = r'^(?:(?:özv|dr|ifj|id|néhai|vitéz|v|br|gr|b|gróf|báró)\.?\s+)+'
def nkey(n):
    n = re.sub(TITLES, '', str(n or '').strip(), flags=re.I)
    w = re.findall(r"[a-z]{2,}", fold(n)); return ' '.join(w[:2])
ORG = re.compile(r'r\.?\s?-?t\b|\brt\.|\bkft|társ|váll|gyár|bank|szövetk|egyesül|egylet|intézet|hivatal|iroda|igazgatós|szerk|kiadó|üzem|telep|\bés\s+fia|&|testvérek|társulat|szövetség|kamara|r\.-t|műhely|raktár|osztály|minisztér|kórház|iskola|templom|plébánia|hitközs|klub|szálló|kávéház|vendéglő|nyomda|biztosító|pénztár|kereskedelmi|ipari', re.I)
def load(y):
    S = json.load(open(D + f'elofizetok_{y}.json')); M = S['mezok']
    return [dict(zip(M, r)) for r in S['tetelek']]
def numkey(t, y):
    t = str(t or '')
    if y == 1929:
        m = re.match(r'^\s*([A-Za-zÁ]+)\s*([\d-]+)', t); return (m.group(1)[0].upper() + re.sub(r'\D', '', m.group(2))) if m else None
    if y == 1917:
        m = re.match(r'^\s*(József)?\s*([\d-]+)', t); return ((('J' if m.group(1) else 'T')) + re.sub(r'\D', '', m.group(2))) if m else None
    m = re.match(r'^\s*([A-Za-zÁÉÓÖŐÚÜŰáéóöőúüű]+)?\s*([\d-]+)', t)
    if not m: return None
    return ((m.group(1) or '')[:3] + re.sub(r'\D', '', m.group(2))) or None
SUFFIX = {(1906, 1917): 4, (1917, 1929): 4, (1929, 1936): 5, (1945, 1946): 6, (1946, 1947): 6, (1947, 1948): 6, (1948, 1949): 6, (1949, 1950): 6}
def digits(k): return re.sub(r'\D', '', k or '')
def num_eq(a, b, k):
    a, b = digits(a), digits(b)
    if len(a) < k or len(b) < k: return False
    a, b = a[-k:], b[-k:]
    if k == 6: return sum(x != y for x, y in zip(a, b)) <= 1
    return a == b
