"""B015 – A politikai ügyek vádlottjainak foglalkozási megoszlása 1890-től a hatvanas évekig.
Politikai ügy: a B003 'politikai' és 'politikai_1919' kategóriája; 1945–1949-ben a népbírósági (háborús, népellenes)
és az 1946:VII. tc. szerinti ügyek külön sorban (a B012 vádtípus-szabályával).
Összevetés: ugyanabban a korszakban a nem politikai büntetőügyek vádlottjai.
Használat: python B015_politikai_foglalkozas.py <B003_ugy_szemely_geo.csv> <B003_ugy.csv> <kimenet>
"""
import csv, re, sys, json, os, collections
SRC, UGY, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
FOG = [  # sorrend számít
 ('foglalkozás nélküli, eltartott, magánzó', r'foglalkozás nélküli|állásnélküli|állás nélküli|munkanélküli|eltartott|magánzó'),
 ('tanító, tanár', r'tanító|tanár|óvónő|iskolaigazgató'),
 ('gazdasági vezető, igazgató', r'igazgató|cégvezető|üzemvezető|nyomdavezető|nyomda vezető|üzletvezető|vállalatvezető'),
 ('napszámos, segédmunkás, fuvaros', r'napszámos|segédmunkás|alkalmi munkás|kocsis|sofőr|soffőr|gépkocsivezető|kocsivezető|kocsikísérő|hordár|rakodó|kifutó|fuvaros|hajtó|kubikus'),
 ('kereskedelmi és vendéglátó alkalmazott', r'kereskedősegéd|kereskedő segéd|kereskedelmi alkalmazott|eladó|pincér|elárusító|boltos|kereskedelmi utazó|szakács'),
 ('ipari munkás, iparos segéd', r'munkás|segéd|lakatos|esztergály|szerelő|kovács|asztalos|nyomdász|szedő|cipész|szabó|kőműves|\bács|festő|bádogos|öntő|gépész|kazán|fűtő|műszerész|bányász|könyvkötő|kárpitos|pék|varrónő|vasas|hegesztő|marós|szövő|fonó|művezető|mázoló|állványozó|gépkezelő|mechanikus|technikus|kőfaragó|kéményseprő'),
 ('mezőgazdaság', r'földműves|gazdálkodó|földmunkás|kertész|gazdasági cseléd|mezőgazdasági|béres|birtokos|parasztg'),
 ('kereskedő, kisárus, önálló iparos', r'kereskedő|mester|vendéglős|kocsmáros|korcsmáros|gyáros|tulajdonos|vállalkozó|iparos|árus|trafik|szatócs|ószeres|fodrász|hentes|mészáros|cukrász|fényképész|ékszerész|borbély|órás|aranyműves|szűcs|szíjgyártó|molnár|fogtechnikus'),
 ('hivatalnok, tisztviselő', r'hivatalnok|tisztviselő|könyvelő|irodai|titkár|pénztáros|díjnok|ügynök|előadó|gépíró|adminisztrátor|ügyintéző|könyvtáros|tanácsos|jegyző|felügyelő|ellenőr|osztályvezető|alkalmazott|raktárnok|raktárkezelő|üzletszerző'),
 ('újságíró, író, művész', r'újságíró|hírlapíró|hirlapíró|író\b|szerkesztő|művész|színész|zenész|szobrász|artista|kiadó'),
 ('jogász, orvos, mérnök, pap', r'ügyvéd|orvos|mérnök|építész|gyógyszerész|jogász|bíró|ügyész|lelkész|pap\b|plébános|káplán|szerzetes|képviselő|közgazda|vegyész'),
 ('katona, rendőr', r'katona|tiszt\b|őrmester|rendőr|csendőr|honvéd|hadnagy|százados|őrnagy|ezredes|tábornok|államvédelmi|határőr|detektív|fegyőr'),
 ('vasutas, postás, közalkalmazott', r'vasut|vasút|máv|posta|villamos|kalauz|mozdonyvezető|altiszt|szolga|közalkalmazott|tűzoltó|ápoló|szülésznő'),
 ('házmester, portás, cseléd, háztartás', r'háztartás|htb|cseléd|szakácsnő|mosónő|házvezető|házmester|házfelügyelő|takarítónő|portás|éjjeliőr'),
 ('tanuló, egyetemi hallgató', r'tanuló|hallgató|diák|tanonc'),
 ('nyugdíjas', r'nyugdíjas|nyug\.|ny\.'),
]
def fogcsop(f):
    f = (f or '').lower().strip()
    if not f or 'védett' in f or f in ('x', '-', '?'): return ''
    for k, rx in FOG:
        if re.search(rx, f): return k
    return 'egyéb'
leiras = {r['id']: r['leiras'] for r in csv.DictReader(open(UGY, encoding='utf-8-sig'))}
def vad45(jog, lei):
    s = (jog + ' ' + lei).lower()
    if re.search(r'1946\.?\s*vii|demokratikus államrend|köztársaság', s): return '1946:VII'
    if re.search(r'igazol|1080/1945', s): return ''
    if re.search(r'81/1945|háborús|népellenes|népbíró|\b1[13579]\.\s*\d|\b1[13579]\.\d', s): return 'nepbirosag'
    return ''
KOR = [('1890–1914', 1890, 1914), ('1915–1918', 1915, 1918), ('1919–1920', 1919, 1920), ('1921–1932', 1921, 1932), ('1933–1944', 1933, 1944),
       ('1945–1949', 1945, 1949), ('1950–1956', 1950, 1956), ('1957–1962', 1957, 1962), ('1963–1989', 1963, 1989)]
def kor(e): return next((k for k, a, b in KOR if a <= e <= b), None)
P = collections.defaultdict(collections.Counter); NP = collections.defaultdict(collections.Counter)
N = collections.Counter(); NF = collections.Counter(); NONP = collections.Counter()
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')):
    if not r['ev'].isdigit(): continue
    e = int(r['ev']); K = kor(e)
    if not K: continue
    if K == '1945–1949':
        v = vad45(r['jogcim'], leiras.get(r['id'], ''))
        sor = {'nepbirosag': '1945–1949 népbíróság', '1946:VII': '1945–1949 államrend (1946:VII.)'}.get(v)
        if r['kategoria'] in ('politikai', 'politikai_1919') and not sor: sor = '1945–1949 államrend (1946:VII.)'
    else:
        sor = K if r['kategoria'] in ('politikai', 'politikai_1919') else None
    g = fogcsop(r['foglalkozas'])
    if sor:
        N[sor] += 1
        if g: P[sor][g] += 1; NF[sor] += 1
    else:
        if g: NP[K][g] += 1; NONP[K] += 1
SOROK = [k for k, _, _ in KOR if k != '1945–1949'][:5] + ['1945–1949 népbíróság', '1945–1949 államrend (1946:VII.)'] + [k for k, _, _ in KOR][6:]
R = {'csoportok': [k for k, _ in FOG] + ['egyéb'], 'sorok': {}}
for s in SOROK:
    K = s[:9]
    R['sorok'][s] = dict(vadlott=N[s], foglalkozassal=NF[s], lefedettseg=round(100 * NF[s] / N[s], 1) if N[s] else None,
                         megoszlas={g: round(100 * P[s][g] / NF[s], 1) for g in R['csoportok']} if NF[s] else {},
                         nem_politikai={g: round(100 * NP[K][g] / NONP[K], 1) for g in R['csoportok']} if NONP[K] else {},
                         nem_politikai_n=NONP[K])
json.dump(R, open(f'{OUT}/B015_eredmenyek.json', 'w'), ensure_ascii=False, indent=1)
with open(f'{OUT}/B015_politikai_foglalkozas.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['korszak', 'vadlott', 'foglalkozassal', 'lefedettseg_%'] + R['csoportok'])
    for s, d in R['sorok'].items(): w.writerow([s, d['vadlott'], d['foglalkozassal'], d['lefedettseg']] + [d['megoszlas'].get(g, '') for g in R['csoportok']])
for s, d in R['sorok'].items():
    print(s, d['vadlott'], d['foglalkozassal'], d['lefedettseg'], {g[:12]: v for g, v in sorted(d['megoszlas'].items(), key=lambda x: -x[1])[:6]})
