# 107 – a név- és foglalkozásmezők (2, 3) köznévi szavainak nyelvi ellenőrzése kötetenként, Hunspell (hu_HU) magyar szótárral
# Csak a kisbetűs, legalább 4 betűs, ponttal nem rövidített szavakat nézzük (a tulajdonneveket és rövidítéseket nem).
# Érvényes: a Hunspell elfogadja; vagy korabeli helyesírás (cz → c, hiányzó hosszú ékezet után elfogadja); vagy rövidítés (≥ 3-szor ponttal áll);
#   vagy nagybetűvel gyakori tulajdonnév kisbetűs olvasata.
# Gépi javítás (SymSpell a kötetek érvényes szavai + Tesseract magyar szólista fölött):
#   – 1 betű eltérés, egyértelmű legjobb jelölt, és tipikus OCR-betűpár / ékezet, vagy a jelölt legalább háromszor gyakoribb a kötetekben;
#   – 2 betű eltérés csak legalább 8 betűs szónál, egyértelmű, a kötetekben ≥ 3-szor előforduló jelölttel;
#   – „Xés” → „X- és”, ha X érvényes szó (elveszett kötőjel).
# Ami nem érvényes és nem javítható biztonsággal: „gyanús” jelölés javaslatokkal (a honlap felugró ablakban szól, a látogató javítást küldhet be).
# Kimenet: elofizetok_<év>.json mezőinek javított szövege; data/javitas/nyelvi_<év>.json (tételazonosító → javítások és gyanús szavak).
import json, re, subprocess, collections, unicodedata, os
from rapidfuzz.distance import Levenshtein
D = '/home/claude/work/site/data/'
EVEK = (1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950)
UJ = (1945, 1946, 1947)   # 196: csak az új kötetek íródnak
SZO = re.compile(r'(?<![\wÁÉÍÓÖŐÚÜŰáéíóöőúüű.])([a-záéíóöőúüű]{4,})(?![\wáéíóöőúüű]|\.)')
ENV = dict(os.environ, LANG='C.UTF-8', LC_ALL='C.UTF-8')

def hunspell_rossz(szavak):
    """a Hunspell által el nem fogadott szavak halmaza (gyors listázó mód)"""
    p = subprocess.run(['hunspell', '-d', 'hu_HU', '-l'], input='\n'.join(szavak), capture_output=True, text=True, env=ENV)
    return set(p.stdout.split())

def fold(c): return unicodedata.normalize('NFKD', c).encode('ascii', 'ignore').decode()
HOSSZIT = {'i': 'í', 'u': 'ú', 'o': 'ó', 'ü': 'ű', 'ö': 'ő', 'e': 'é', 'a': 'á'}
def korabeli(w):   # korabeli helyesírás: cz → c, illetve hiányzó hosszú ékezet (épitési → építési); fordítva (írodája) nem
    v = {w.replace('cz', 'c')}
    for i, c in enumerate(w):
        if c in HOSSZIT: v.add(w[:i] + HOSSZIT[c] + w[i + 1:])
    return v - {w}
OCR = set('il lí ít tf fí ec ce oc co ni nu un rn mn ii hb bh éc ée ae ea ta at ős sz zs nm ri ír lt tl'.split())
def ocr_par(a, b):   # egy helyettesítés, tipikus OCR-betűpár, vagy csak ékezet
    if len(a) != len(b): return False
    d = [(x, y) for x, y in zip(a, b) if x != y]
    if len(d) != 1: return False
    x, y = d[0]
    return fold(x) == fold(y) or x + y in OCR or y + x in OCR

# 1) szógyakoriság a hét kötetben; rövidítések (ponttal gyakran álló alakok) és kisbetűsen olvasott tulajdonnevek
E = {ev: json.load(open(D + f'elofizetok_{ev}.json')) for ev in EVEK}
GY = collections.Counter(); PONT = collections.Counter(); NAGY = collections.Counter()
for ev in EVEK:
    for t in E[ev]['tetelek']:
        for i in (2, 3):
            if isinstance(t[i], str):
                GY.update(SZO.findall(t[i])); PONT.update(re.findall(r'([a-záéíóöőúüű]{3,})\.', t[i]))
                NAGY.update(re.findall(r'(?<![\wáéíóöőúüű])([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{3,})', t[i]))
ROSSZ = hunspell_rossz(GY)
KV = {w: korabeli(w) for w in ROSSZ}
KR = hunspell_rossz({v for vs in KV.values() for v in vs})
JO = set(GY) - ROSSZ
KOR = set(); PUHA = set()   # csak korabeli alakként érvényes; rövidítésként / névként elfogadott (felülírható erős javítással)
for w in ROSSZ:
    if any(v not in KR for v in KV[w]): JO.add(w); KOR.add(w)
    elif (len(w) <= 8 and PONT[w] >= 3 and PONT[w] >= GY[w]) or (NAGY[w.capitalize()] >= 3 and GY[w] * 2 <= NAGY[w.capitalize()]): JO.add(w); PUHA.add(w)
HU_JO = set(GY) - ROSSZ
def osszetett(w):   # két érvényes tagból álló összetétel (úriszabó, nagyfuvaros, vegyitermékek)
    return any(w[:k] in HU_JO and w[k:] in HU_JO for k in range(3, len(w) - 2))
for w in ROSSZ - JO:
    if osszetett(w): JO.add(w)
# szótár a javaslatokhoz: a kötetek érvényes szavai (gyakorisággal) + a Tesseract magyar szólistája
from symspellpy import SymSpell, Verbosity
SS = SymSpell(max_dictionary_edit_distance=2, prefix_length=10)
for w in JO: SS.create_dictionary_entry(w, 1000 * GY[w])
for l in open('/tmp/hunlex/word-dawg.txt', encoding='utf-8'):
    l = l.strip()
    if re.fullmatch(r'[a-záéíóöőúüű]{4,}', l) and l not in JO: SS.create_dictionary_entry(l, 1)

def jelolt(w):
    r = SS.lookup(w, Verbosity.ALL, max_edit_distance=2, include_unknown=False)
    return sorted([(x.distance, -x.count, x.term) for x in r if x.term != w])
JAV = {}; GYAN = {}
for w in ROSSZ - JO:
    if w[0] in 'lí' and NAGY['I' + w[1:]] >= 3 and 'i' + w[1:] not in HU_JO: JAV[w] = 'I' + w[1:]   # kisbetűs l/í-vel olvasott I (lgnácz → Ignácz)
for w in PUHA:   # rövidítésként/névként elfogadott alak, de egy betűre van nála tízszer gyakoribb érvényes szó (űgyvéd, íroda)
    c = [x for x in jelolt(w) if x[0] == 1 and x[2] in HU_JO and -x[1] // 1000 >= 10 * max(1, GY[w] + PONT[w]) and ocr_par(w, x[2])]
    if c: JAV[w] = c[0][2]
for w in ROSSZ - JO - set(JAV):
    if w.endswith('és') and len(w) > 5 and w[:-2] in JO:   # „fűszerés” = „fűszer- és” (elveszett kötőjel)
        JAV[w] = w[:-2] + '- és'; continue
    if w.startswith('és') and w[2:] in JO: JAV[w] = 'és ' + w[2:]; continue
    c = jelolt(w)
    if c:
        d, nc, x = c[0]; n = -nc // 1000
        egyertelmu = len(c) == 1 or c[1][0] > d or -c[1][1] * 5 <= -nc
        jo_jelolt = x in HU_JO or (x in JO and not (x in KOR and fold(x) == fold(w)))   # régiesebb ékezetre nem „javítunk” (sütődéje ↛ sütödéje)
        modern = w.replace('c', 'k') == x or w.replace('cz', 'c') == x   # korabeli írásmódot (confektió, czég) nem modernizálunk
        ok = jo_jelolt and egyertelmu and not modern and n >= GY[w] and (
             (d == 1 and len(w) >= 6 and (ocr_par(w, x) or n >= 3 * max(1, GY[w])))
             or (d == 1 and len(w) < 6 and ocr_par(w, x) and n >= 10)
             or (d == 2 and len(w) >= 8 and n >= 3 and n >= 3 * GY[w]))
        if ok:
            if x.endswith('és') and x[:-2] in JO and x not in HU_JO: x = x[:-2] + '- és'
            if w[0] in 'lijí' and NAGY[x.capitalize()] >= 3 and x not in HU_JO: x = x.capitalize()   # kisbetűsen olvasott tulajdonnév (lgnácz → Ignácz)
            JAV[w] = x; continue
    if len(w) <= 5 or GY[w] >= 15: continue   # sortörési szótöredék vagy gyakori, valószínűleg szakszó: nem jelöljük
    GYAN[w] = [x for _, _, x in c[:3]]
print('rossz:', len(ROSSZ), '· elfogadva (korabeli/rövidítés/név):', len(ROSSZ & JO), '· javítás:', len(JAV), '· gyanús:', len(GYAN))
json.dump(dict(jav=JAV, gyan=GYAN), open('/home/claude/work/v47/196_107_szotar.json', 'w'), ensure_ascii=False, indent=0)
stat = {}
os.makedirs(D + 'javitas', exist_ok=True)
for ev in UJ:
    J = {}; nj = ng = 0
    for t in E[ev]['tetelek']:
        for i in (2, 3):
            if not isinstance(t[i], str) or not t[i]: continue
            jav = []; gy = []
            def cs(m):
                w = m.group(1)
                if w in JAV: jav.append([i, w, JAV[w]]); return JAV[w]
                if w in GYAN: gy.append([i, w, GYAN[w]])
                return w
            t[i] = SZO.sub(cs, t[i])
            if jav or gy:
                r = J.setdefault(t[9], {})
                if jav: r.setdefault('j', []).extend(jav); nj += len(jav)
                if gy: r.setdefault('g', []).extend(gy); ng += len(gy)
    json.dump(E[ev], open(D + f'elofizetok_{ev}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(J, open(D + f'javitas/nyelvi_{ev}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    stat[ev] = dict(tetel=len(E[ev]['tetelek']), javitott_szo=nj, gyanus_szo=ng, erintett_tetel=len(J))
json.dump(stat, open('/home/claude/work/v47/196_107_stat.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(stat, ensure_ascii=False))
print('szóalak:', len(GY), '· érvényes:', len(JO))
