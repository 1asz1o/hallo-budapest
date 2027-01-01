# J01 – torzult kisbetűs szavak (foglalkozás, leírás) javítása a tíz kötetben
# Elv: egy ritka szóalak akkor javítható egy gyakori alakra, ha
#   - a kettő OCR-szerű, súlyozott szerkesztési távolságon belül van (betűcsere a szokásos OCR-párok közt olcsó),
#   - a gyakori alak legalább tízszer gyakoribb az összes kötetben, és
#   - nincs két, egyformán közeli versengő javaslat.
# Nagybetűs szavak (tulajdonnevek) kimaradnak. Összetett szavaknál az utótag javítható ismert előtag után.
import pickle, re, collections, json
from rapidfuzz.distance import Levenshtein
from rapidfuzz import process
F, FE = pickle.load(open('F.pkl', 'rb'))
def kulcs(w): return w.rstrip('.')
C = collections.Counter()
for w, c in F.items():
    if w[:1].islower(): C[kulcs(w)] += c
OCR = [set(x) for x in ('iíl1jt', 'oóöő0', 'uúüűü', 'aá', 'eéc', 'ce', 'nh', 'mn', 'rt', 'sz', 'kh', 'bh', 'gq', 'yv')]
def sub(a, b):
    if a == b: return 0
    for g in OCR:
        if a in g and b in g: return 0.4
    return 1.0
def wdist(a, b, lim=3.0):
    n, m = len(a), len(b); D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        best = 9
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + sub(a[i - 1], b[j - 1]))
            best = min(best, D[i][j])
        if best > lim: return 9
    return D[n][m]
def kuszob(n): return 0.4 if n <= 4 else 0.8 if n <= 5 else 1.2 if n <= 8 else 1.6
GYAK = [w for w, c in C.items() if c >= 20 and len(w) >= 3]
TISZTA = collections.Counter()
for w0, e in FE.items():
    if w0[:1].islower(): TISZTA[kulcs(w0)] += e.get(1906, 0) + e.get(1917, 0)
import unicodedata
def ekt(x): return unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode()
def morf(w, v):
    if ekt(w) == ekt(v): return False
    if morf0(ekt(w), ekt(v)): return True
    return morf0(w, v)
def morf0(w, v):
    # toldalék, előtag vagy rövidítés: nem OCR-hiba
    if w.startswith(v) and len(w) - len(v) <= 4: return True
    if v.startswith(w): return True
    if w.endswith(v) or v.endswith(w): return True
    return False
HUN = pickle.load(open('HUN_OK.pkl', 'rb'))
import subprocess, os
_HP = subprocess.Popen(['hunspell', '-a', '-i', 'utf-8', '-d', '/home/claude/h/dic/hu_HU'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
_HP.stdout.readline()
_HC = {}
def hun(w):
    if w in HUN: return True
    if w in _HC: return _HC[w]
    _HP.stdin.write('^' + w + '\n'); _HP.stdin.flush()
    r = []; 
    while True:
        l = _HP.stdout.readline()
        if l.strip() == '': break
        r.append(l)
    ok = bool(r) and r[0][:1] in '*+-'
    _HC[w] = ok; return ok
RTOLD = ('keresk', 'nagykeresk', 'kiskeresk', 'kereskedés', 'üzl', 'kesk', 'gyár', 'tul', 'váll', 'képv', 'műsz', 'tisztv', 'szerk', 'oszt', 'ig', 'vez', 'rakt', 'kft', 'bizom', 'kiadóhiv', 'cégtul', 'cégv', 'igazg')
def ismert(w):
    if w in HUN or TISZTA[w] >= 2: return True
    for t in RTOLD:                      # ismert előtag + rövidítés (órakeresk, porcellánkeresk)
        if w.endswith(t) and len(w) > len(t) + 1 and hun(w[:-len(t)].rstrip('-')): return True
    return False
def tiszta_jelolt(v):
    if v in HUN: return True
    for t in RTOLD:
        if v == t and C[v] >= 50: return True
        if v.endswith(t) and len(v) > len(t) + 1 and v[:-len(t)] in HUN and C[v] >= 20: return True
    return False
from functools import lru_cache
@lru_cache(maxsize=None)
def javaslat(w):
    cw = C[w]; n = len(w)
    if ismert(w): return None
    jel = process.extract(w, GYAK, scorer=Levenshtein.distance, score_cutoff=2, limit=12)
    L = []
    for v, _, _ in jel:
        if v == w or C[v] < max(20, 10 * cw) or morf(w, v): continue
        if not tiszta_jelolt(v): continue
        d = wdist(w, v)
        if d > kuszob(n) and w not in KEZI: continue
        ops = Levenshtein.editops(w, v)
        if any(o.tag == 'replace' and w[o.src_pos] == 'i' and v[o.dest_pos] == 'í' for o in ops): continue   # korabeli ékezetlen írásmód (készitő), nem hiba
        if any(o.tag == 'replace' and o.src_pos == len(w) - 1 and w[-1] in 'aáeéiíoóöőuúüű' and v[o.dest_pos] in 'aáeéiíoóöőuúüű' for o in ops): continue   # végső magánhangzó: toldalék, nem OCR
        ins = [o for o in ops if o.tag == 'insert']
        if ins:
            if C[v] < 50: continue                       # beszúrással kapott ritka összetétel: gyanús
            if any(o.dest_pos > 0 and v[o.dest_pos] == v[o.dest_pos - 1] or o.dest_pos + 1 < len(v) and v[o.dest_pos] == v[o.dest_pos + 1] for o in ins): continue   # kettőzött betűt hozna létre
        L.append((d, -C[v], v))
    L.sort()
    if not L: return None
    if len(L) > 1 and L[1][0] == L[0][0] and -L[1][1] > 0.2 * -L[0][1] and kulcs(L[1][2]) != kulcs(L[0][2]): return ('ketes', L[0][2], L[1][2])
    return L[0][2]
if __name__ == '__main__':
    import sys
    # 1) gyakori gyanús alakok listája kézi átnézésre
    gy = []
    for w, c in C.most_common():
        if c < 30: break
        if len(w) < 3: continue
        j = javaslat(w)
        if j: gy.append((w, c, j))
    json.dump(gy, open('J01_gyakori_jeloltek.json', 'w'), ensure_ascii=False, indent=0)
    print(len(gy)); [print(x) for x in gy]

# 2) összetett szavak: ismert előtag + torzult utótag (pl. porcellánresk → porcellánkeresk, cseegeüzl → csemegeüzl)
UTO = [w for w, c in C.items() if c >= 50 and len(w) >= 4]
ELO = {w for w, c in C.items() if c >= 5 and len(w) >= 3}
CSONKA = {'resk': 'keresk', 'eresk': 'keresk', 'reskedő': 'kereskedő', 'ereskedő': 'kereskedő', 'resked': 'keresked'}
@lru_cache(maxsize=None)
def osszetett(w):
    if ismert(w) or len(w) < 7: return None
    for t, v in CSONKA.items():
        if w.endswith(t) and not w.endswith(v):
            h = w[:-len(t)]
            if len(h) >= 3 and h[-1] != v[0] and (hun(h.rstrip('-')) or C[h.rstrip('-')] >= 5): return h + v
    return None
UTO_KE = {}
for v in UTO:
    for k in (1, 2):                      # az utótag első 1–2 betűje elveszett (keresk → resk / eresk)
        if len(v) - k >= 3: UTO_KE.setdefault(v[k:], v)
for t in list(UTO_KE):
    if C[t] >= 0.2 * C[UTO_KE[t]] and t in UTO: del UTO_KE[t]   # maga is gyakori, valódi szó
TOK = re.compile(r"[a-záéíóöőúüűäëç]+(?:\.)?")
def javit_szoveg(s, naplo=None):
    def r(m):
        w = m.group(0); k = kulcs(w); pont = w[len(k):]
        if len(k) < 4 and k not in KEZI: return w
        if m.start() == len(s) - len(s.lstrip(' "\'.,;:-–—[]()/|')) and re.match(r'\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+', s[m.end():]): return w   # névkezdet (elveszett nagybetű)
        # nagybetűs szó részét ne javítsuk: ha előtte betű áll (szó közepe), kihagyjuk
        st = m.start(); en = m.end()
        if st > 0 and s[st - 1].isalpha(): return w
        if s[en:en + 1] == '-' or re.search(r'[-—][^A-Za-zÁ-űá-ű]*$', s[max(0, st - 6):st]) and not re.search(r'[A-Za-zÁ-űá-ű]', s[max(0, st - 6):st].split('-')[-1].split('—')[-1]) and re.search(r'[A-Za-zÁ-űá-ű][-—][^A-Za-zÁ-űá-ű]*$', s[max(0, st - 6):st]): return w
        j = javaslat(k) if C[k] < 30 or k in KEZI else None
        if isinstance(j, tuple): j = None
        if not j: j = osszetett(k)
        if j and j != k:
            if naplo is not None: naplo.append((k, j))
            return j + pont
        return w
    return TOK.sub(r, s)
KEZI = {'kít', 'nől', 'nói', 'müsz', 'műss', 'őzv', 'músz', 'mín', 'magkeresk', 'építészmérnők', 'váli', 'tísztv', 'gyar', 'űgyv', 'vezéríg', 'müszaki', 'vált'}
