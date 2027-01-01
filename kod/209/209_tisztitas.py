# 209 – a tíz telefonkönyvi kötet névmezőjének tisztítása a honlap rétegén (1906–1950)
# Lépések: (1) OCR-szemét (zárójelek, margójelek, beolvadt hívószám-töredékek) eltávolítása,
#          (2) torzult kisbetűs szavak javítása (J01_szojavitas: gyakorisági szótár + hunspell hu_HU + OCR-szerű távolság),
#          (3) a gyakori rövidítések feloldása teljes alakra (kézi táblázat, összetételekre is: csemegekeresk. → csemegekereskedő),
#          (4) elveszett névkezdet pótlása csak biztos esetben (ugyanazon oldal betűrendi szomszédai egyértelműen megadják).
# A nagybetűs szavakat (tulajdonnevek, cégnevek) a (2)–(3) lépés nem érinti. Az eredeti szöveg minden tételnél megmarad.
import json, re, sys, collections, pickle
sys.argv = ['x']
exec(open('209a_szojavitas.py').read().split("if __name__ == '__main__':")[0])
exec(open('209a_szojavitas.py').read().split("print(x) for x in gy]")[1])
EVEK = [1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950]

# ---------- (1) szemét ----------
SZEMET_JEL = re.compile(r'[\[\]{}|€§£¥¢©®°¤]')
HIVO = re.compile(r'(?<![\w.])(?:\d-\d{3}-\d{2}|\d{1,2}-\d{2})(?![\w-])')      # beolvadt hívószám (24-83, 1-208-40)
def szemet(s):
    o = s
    s = re.sub(r'(?<!\S)[\[\]{}|€§£]\S{0,2}(?=\s|$)|(?<!\S)\S{0,2}[\[\]{}|€§£](?=\s|$)', ' ', s)    # zárójel + 1–2 jeles töredék ([F, 1], [/)
    s = SZEMET_JEL.sub(' ', s)
    s = re.sub(r'(?<=[a-záéíóöőúüű])0(?=[a-záéíóöőúüű])', 'o', s)               # 0 betű helyett (tanács0s)
    s = re.sub(r',\s+[A-ZÁÉÍÓÖŐÚÜŰ]\s*$', '', s)                                  # magányos nagybetű a végén
    s = HIVO.sub(' ', s)
    s = re.sub(r'(?<=\s)[/\\]+(?=\s)|^[/\\]+|[/\\]+$', ' ', s)                   # magányos perjel
    s = re.sub(r'(?<!\w)[“"„”]+(?=\s|$)|(?<=\s)[“"„”]+(?!\w)', ' ', s)          # páratlan idézőjel-szemét
    s = re.sub(r'(?<=\s)[^\w\s()–-]{1,3}(?=\s)', ' ', s)                          # magányos írásjel-csomó
    # elejéről: írásjel, szám, 1–2 betűs töredék írásjellel (k.., ia., 33 /) – ha utána nagybetűs szó jön
    s = re.sub(r'^\s*(?:[^\wÁ-űA-Za-z]*\d*[^\wÁ-űA-Za-z]+|[a-záéíóöőúüű]{1,2}[.,:;]+\s|\d+\s+)+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', s)
    # végéről: betű nélküli maradék (de a lezáró pont és zárójel marad)
    s = re.sub(r'[\s,;:/\\\-–—_~*+=<>^`\'"„”]*[\d\s,;:/\\\-–—_~*+=<>^`\'"„”]{0,8}$', '', s) if re.search(r'[\s,;:][\d\s,;:/\\\-–—_~*+=<>^`\'"„”]{1,8}$', s) else s
    s = re.sub(r'\s{2,}', ' ', s).strip(' ,;:')
    # sorvégi elválasztás visszaillesztése: „nőor- vos” → „nőorvos”, ha az összeillesztett szó érvényes
    def ill(m):
        a, b = m.group(1), m.group(2); j = a + b
        if b in ('és', 's', 'vagy', 'illetve'): return m.group(0)
        return j if (hun(j.lower()) or C[j.lower()] >= 5) and not hun(b) else m.group(0)
    s = re.sub(r'([A-Za-zÁ-űá-ű]{2,})-[\s;,.:!]*\s([a-záéíóöőúüű]{2,})', ill, s)
    # összeolvadt „X- és” (faés → fa- és), ha X érvényes, de „Xés” nem
    def es(m):
        x = m.group(1)
        return x + '- és' if len(x) >= 2 and (hun(x) or C[x] >= 20) and not hun(x + 'és') and C[x + 'és'] < 5 * max(1, C[x]) else m.group(0)
    s = re.sub(r'(?<![\wÁ-űá-ű])([a-záéíóöőúüű]{2,})és(?=\s+[a-záéíóöőúüűA-Z])', es, s)
    return s if s else o

# ---------- (3) rövidítések ----------
# teljes szóalak (kisbetűvel, ponttal vagy pont nélkül) → feloldás. Kétértelműek kimaradnak (tan., sz., v., m., szül., ügyv.).
ROV = {
 'keresk': 'kereskedő', 'nagykeresk': 'nagykereskedő', 'kiskeresk': 'kiskereskedő', 'kereskedés': 'kereskedés',
 'tul': 'tulajdonos', 'cégtul': 'cégtulajdonos', 'társtul': 'társtulajdonos', 'háztul': 'háztulajdonos',
 'váll': 'vállalat', 'vállalk': 'vállalkozó', 'ig': 'igazgató', 'igazg': 'igazgató', 'vezérig': 'vezérigazgató', 'aligazg': 'aligazgató',
 'tisztv': 'tisztviselő', 'magántisztv': 'magántisztviselő',
 'műsz': 'műszaki', 'szerk': 'szerkesztő', 'oszt': 'osztály', 'főtan': 'főtanácsos', 'egyet': 'egyetemi', 'műegyet': 'műegyetemi',
 'ny': 'nyugalmazott', 'nyug': 'nyugalmazott', 'kir': 'királyi', 'okl': 'okleveles', 'min': 'miniszteri', 'áll': 'állami', 'ált': 'általános',
 'orsz': 'országos', 'főv': 'fővárosi', 'szfőv': 'székesfővárosi', 'kórh': 'kórházi', 'közp': 'központi', 'int': 'intézet',
 'vill': 'villamossági', 'rakt': 'raktár', 'bizom': 'bizományi', 'szöv': 'szövetkezet', 'társ': 'társaság', 'gazd': 'gazdasági',
 'törvsz': 'törvényszéki', 'törv': 'törvényszéki', 'kiadóhiv': 'kiadóhivatal', 'cégv': 'cégvezető', 'cégvez': 'cégvezető',
 'eng': 'engedélyezett', 'nyilv': 'nyilvános', 'hat': 'hatósági', 'udv': 'udvari', 'isk': 'iskola', 'bizt': 'biztosító',
 'vegy': 'vegyészeti', 'magy': 'magyar', 'magyarorsz': 'magyarországi', 'rk': 'rendkívüli', 'vez': 'vezető', 'üzletvez': 'üzletvezető',
 'üzl': 'üzlet', 'tisztv': 'tisztviselő', 'elektrotechn': 'elektrotechnikai', 'kikapcs': 'kikapcsoló', 'berend': 'berendezés',
 'szab': 'szabadalmi', 'techn': 'technikai', 'gyógysz': 'gyógyszerész', 'tanárs': 'tanársegéd', 'kerül': 'kerületi',
 'tiszt': 'tiszti', 'polg': 'polgári', 'székesfőv': 'székesfővárosi', 'ker': 'kerületi',
}
for k in ('szab', 'ker', 'tiszt', 'hat', 'int', 'kir'): pass       # (a táblában maradnak; a 'ker' csak 'ker.' alakban, lásd lent)
CSAK_PONTTAL = {'ny', 'kir', 'min', 'áll', 'ált', 'hat', 'int', 'szab', 'ker', 'tiszt', 'polg', 'rk', 'vez', 'eng', 'udv', 'isk', 'vegy', 'magy', 'oszt', 'szerk', 'társ', 'üzl', 'tul', 'ig'}
OSSZETETT_TOV = ('nagykeresk', 'kiskeresk', 'keresk', 'tisztv', 'tul', 'ig', 'váll', 'vez')   # összetételben is (csemegekeresk, gyárig, cégtul)
KERESKEDELMI_UTAN = re.compile(r'^\s*(?:és ipari|r\.-?t|rt|bank|társ|vállalat|váll|testület|kamara|iskola|akadémia|tanácsos|ügynökség|iroda|kft)', re.I)
RTOK = re.compile(r"(?<![\wÁ-ű])([a-záéíóöőúüű]+)(\.?)")
def rovidites(s, naplo=None):
    out = []; pos = 0
    for m in RTOK.finditer(s):
        w, p = m.group(1), m.group(2); uj = None
        if w in ROV and (p or w not in CSAK_PONTTAL):
            uj = ROV[w]
        else:
            for t in OSSZETETT_TOV:
                if w.endswith(t) and len(w) > len(t) + 2 and w != t and (hun(w[:-len(t)].rstrip('-')) or C[w[:-len(t)].rstrip('-')] >= 5):
                    uj = w[:-len(t)] + ROV[t]; break
        if uj and uj.endswith('kereskedő') and KERESKEDELMI_UTAN.match(s[m.end():]): uj = uj[:-len('kereskedő')] + 'kereskedelmi'
        if uj and uj != w:
            out.append(s[pos:m.start()]); out.append(uj); pos = m.end()
            if naplo is not None: naplo.append((w + p, uj))
    out.append(s[pos:]); return ''.join(out)

# ---------- (4) elveszett névkezdet ----------
def nevkezdet(T):
    """T: egy kötet tételei. Visszaad {index: új név}. Csak ha a fragmentum (első szó) a ±8 szomszédos, ugyanazon oldali,
    nagybetűs első szavak közül pontosan egynek a vége (1–3 betű hiányzik), és az a szó legalább kétszer előfordul a szomszédságban."""
    pg = [t[9].split('-')[1] for t in T]
    elso = [((t[2] or '').split(' ') or [''])[0].strip(',.') for t in T]
    uj = {}
    for i, t in enumerate(T):
        f = elso[i]
        if not f or not re.match(r'^[a-záéíóöőúüű]{2,}$', f): continue
        jel = collections.Counter()
        for j in range(max(0, i - 8), min(len(T), i + 9)):
            if j == i or pg[j] != pg[i]: continue
            g = elso[j]
            if g[:1].isupper() and g.endswith(f) and 1 <= len(g) - len(f) <= 3: jel[g] += 1
        if len(jel) == 1:
            g, n = jel.most_common(1)[0]
            if n >= 2: uj[i] = g + (t[2] or '')[len(f):]
    return uj

def telkulcs(t):
    d = re.sub(r'\D', '', t[5] or '')
    return d[-5:] if len(d) >= 4 else None
def cimkulcs(t):
    c = (t[4] or '').lower(); c = re.sub(r'[^a-záéíóöőúüű0-9]', '', c); return c[:10]
def nevkezdet_kotetkozi(KOT):
    """Elveszett névkezdet más kötetből: ugyanaz a hívószám (utolsó 5 jegy) és ugyanaz a cím eleje, és a másik kötet nevének
    első szava pontosan a töredék + 1–3 hiányzó kezdőbetű. Csak egyértelmű jelölt esetén."""
    IX = collections.defaultdict(set)
    for ev, T in KOT.items():
        for t in T:
            k = telkulcs(t); w = ((t[2] or '').split(' ') or [''])[0].strip(',.')
            if k and w[:1].isupper(): IX[(k, cimkulcs(t))].add(w)
    uj = {}
    for ev, T in KOT.items():
        for i, t in enumerate(T):
            f = ((t[2] or '').split(' ') or [''])[0].strip(',.')
            if not re.match(r'^[a-záéíóöőúüű]{2,}$', f): continue
            k = telkulcs(t)
            if not k: continue
            jel = {g for g in IX.get((k, cimkulcs(t)), ()) if g.endswith(f) and 1 <= len(g) - len(f) <= 3}
            if len(jel) == 1: uj[(ev, i)] = next(iter(jel)) + (t[2] or '')[len(f):]
    return uj

def tisztit(s):
    lep = []
    a = szemet(s)
    if a != s: lep.append('szemét')
    L = []; b = javit_szoveg(a, L)
    if L: lep.append('szó:' + ';'.join(f'{x}>{y}' for x, y in L))
    R = []; c = rovidites(b, R)
    if R: lep.append('rövidítés:' + ';'.join(f'{x}>{y}' for x, y in R))
    return c, lep

if __name__ == '__main__':
    D = '/home/claude/h/'; OUT = D + 'ki/'; import os; os.makedirs(OUT, exist_ok=True)
    naplo = open(OUT + '209_valtozasok.tsv', 'w', encoding='utf-8'); naplo.write('ev\tid\tmezo\teredeti\tuj\tlepesek\n')
    stat = {}
    DK = {ev: json.load(open(D + f'elofizetok_{ev}.json')) for ev in EVEK}
    NKK = nevkezdet_kotetkozi({ev: DK[ev]['tetelek'] for ev in EVEK})
    for ev in EVEK:
        d = DK[ev]; T = d['tetelek']
        NK = nevkezdet(T)
        for (e2, i), v in NKK.items():
            if e2 == ev and i not in NK: NK[i] = v
        n = collections.Counter()
        for i, t in enumerate(T):
            valt = False
            for mi, nev in ((2, 'név'), (3, 'jelleg')):
                ered = t[mi] or ''
                if not ered: continue
                s = ered; lep = []
                if mi == 2 and i in NK: s = NK[i]; lep.append('névkezdet')
                s2, l2 = tisztit(s); lep += l2
                if s2 != ered:
                    while len(t) < len(d['mezok']) + 2: t.append(None)
                    t[len(d['mezok']) + (0 if mi == 2 else 1)] = ered
                    t[mi] = s2; valt = True
                    for x in lep: n[x.split(':')[0]] += 1
                    naplo.write(f"{ev}\t{t[9]}\t{nev}\t{ered}\t{s2}\t{' | '.join(lep)}\n")
            if valt: n['tétel'] += 1
        d['eredeti_mezok'] = {'nev_eredeti': len(d['mezok']), 'jelleg_eredeti': len(d['mezok']) + 1}
        d['nev_tisztitas'] = '209: OCR-szemét, torzult szavak, rövidítések feloldása, biztos névkezdetek; a változott tételeknél az eredeti szöveg az eredeti_mezok helyén'
        json.dump(d, open(OUT + f'elofizetok_{ev}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        stat[ev] = dict(tetel=len(T), **n); print(ev, stat[ev], flush=True)
    json.dump(stat, open(OUT + '209_stat.json', 'w'), ensure_ascii=False, indent=1)
