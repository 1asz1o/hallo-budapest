# N017 – közös, OCR-tűrő utcanév-kulcs: a (gyakran torzult) típusszó levágása és a típus felismerése
import re, unicodedata
from rapidfuzz import fuzz
TIPUSOK = {'utca': 'U', 'utcza': 'U', 'u': 'U', 'ucca': 'U', 'ut': 'O', 'utja': 'O', 'útja': 'O', 'ter': 'T', 'tere': 'T', 'korut': 'K', 'krt': 'K', 'rakpart': 'R', 'rkp': 'R',
           'sor': 'S', 'fasor': 'S', 'koz': 'Z', 'lejto': 'L', 'setany': 'L', 'lepcso': 'L', 'dulo': 'D', 'part': 'R', 'udvar': 'Z', 'sziget': 'H', 'telep': 'H'}
TW = sorted(TIPUSOK, key=len, reverse=True)
def fold(s): return unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode()
def bont(s):
    """→ (kulcs, típus, tisztított név)"""
    s0 = str(s or '')
    s0 = re.sub(r'(?<=[a-záéíóöőúüű]{4})(tér|tere|út|útja|köz)\s*$', r' \1', s0)   # ékezetes, egybeírt típusszó (Egyetemtér, Orczytér; az ékezet nélküli Eszter/Mester nem érintett)
    f = fold(s0); f = re.sub(r"[*'»«!_\"`/|]", '', f); f = f.replace('cz', 'c')
    f = re.sub(r'[^a-z0-9 \-\.]', ' ', f)
    tok = [t for t in re.split(r'[\s\-\.]+', f) if t]
    tp = 'U'
    # záró típusszó (OCR-torzulással: utczji, ntcza, uica, fit/lit/tit/üt = út, börút = körút)
    while tok:
        last = tok[-1]
        best = max(TW, key=lambda w: fuzz.ratio(last, w))
        sc = fuzz.ratio(last, best)
        if last in ('fit', 'lit', 'tit', 'iit', 'iut', 'nt', 'at') or (len(last) <= 4 and re.fullmatch(r'[a-z]?[tf]', last)): tp = 'O'; tok.pop(); continue
        if (len(last) >= 4 and sc >= 70) or (len(last) < 4 and last in TIPUSOK) or (4 <= len(last) <= 7 and last[0] in 'un' and max(fuzz.ratio(last, 'utca'), fuzz.ratio(last, 'utcza')) >= 60):
            if best not in TIPUSOK or sc < 70: best = 'utca'
            tp = TIPUSOK[best]; tok.pop(); continue
        # összeírt típusszó: ...utca, ...korut, ...erdosor
        m = re.match(r'^(.{4,}?)(utca|utcza|utja|korut|fasor|rakpart)$', last)
        if m: tp = TIPUSOK[m.group(2)]; tok[-1] = m.group(1); continue
        if last.endswith('erdosor'): tp = 'S'; tok[-1] = last[:-3]; continue
        break
    k = re.sub(r'[^a-z]', '', ''.join(tok))
    return k, tp
def kulcs(s): k, t = bont(s); return k + '#' + t
if __name__ == '__main__':
    for x in ['Doiiáti-utczji', 'líóna-ntcza', 'Pasaréti fit', 'Margit-börút', 'Zápor-uto*a', 'N agy bold ogaszony-ut', 'W e k e r le Sán*', 'Felsőerdősor', 'Mester-utca', 'Lehel-tér',
              'Kiseaselli utcasa', 'Zöldmáli lit', 'Kassa/i-ut', 'Sóbáz-utcza', 'Lónyay-uica', 'Szent Imre herceg-útja', 'Ajtósi Dürer-sor', 'Óbudai rakpart', 'Eszter-u', 'Kuruczles.  Kuruczilesi üt', 'Egyetemtér', 'Orczytér', 'Deák Ferencztér', 'Mester-utca', 'Rudolftér']:
        print(x, '→', kulcs(x))
