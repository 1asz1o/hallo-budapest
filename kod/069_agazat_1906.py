# 069 – az 1906-os tételek ágazati besorolása foglalkozás-kulcsszavakból (kézi szótár, a 1929-es 21 ágazat szerint)
# A 1906-os kötetnek nincs szaknévsora: az ágazat a névben szereplő foglalkozásból becsült (agazat_forras = 'kulcsszo').
import json, re, collections, unicodedata
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode().replace('cz', 'c')
AG = json.load(open('/home/claude/work/site/data/elofizetok_1929.json'))['agazatok']
A = {n: i for i, n in enumerate(AG)}
# (ágazat, szótövek) – sorrend = elsőbbség; a szótövek ékezet nélkül, cz->c után
SZOTAR = [
    ('Egészségügy', r'orvos|gyogyszer|korhaz|klinik|szanator|gyogyintez|szulesz|fogasz|fogorvos|drogeri|mentoegyes|betegsegelyz|allategeszseg|allatorvos'),
    ('Pénzügy, bank, biztosítás', r'bank|takarekp|biztosit|hitelint|hitelszov|penzvalt|valtouzl|valtohaz|sorsjegy|zalogh|tozsdebiz'),
    ('Jog, közigazgatás, hatóság', r'ugyved|kozjegyzo|birosag|ugyesz|vegrehajto|ministeri|miniszteri|hivatal|kapitanysag|rendor|eloljarosag|varoshaz|orszaghaz|kepviselohaz|torvenysz|honved|csendor|vamhaz|polgarmester|foispan|felugyelo'),
    ('Papír, nyomda, sajtó, könyv', r'nyomd|konyvkeresk|konyvkiad|kiadohiv|szerkeszt|hirlap|ujsag|folyoirat|konyvkot|papir|betuonto|litograf|kartonag|irodaszer|iroszer|ironrakt'),
    ('Vendéglátás, szálloda, szórakozás', r'kavehaz|vendeglo|szalloda|sorcsarnok|etterem|kaves\b|korcsm|mulato|orfeum|kabare|fogado'),
    ('Élelmiszeripar és -kereskedelem', r'fuszer|liszt|malom|malma|sorfoz|sorgyar|serfoz|borkeresk|bornagyk|hentes|meszaros|sutod|\bpek\b|cukras|csemege|sajt|tejcsarnok|baromfi|szalami|husfust|cukor|kaveporkol|zsir|gyumolcs|szesz|palinka|likor|ecet|konzerv|csokolad|zoldseg|elelmiszer|vagohid|marhakeresk|sertes|sutomester'),
    ('Mezőgazdaság, bánya, energia, nyersanyag', r'gabona|termeny|koszen|szenkeresk|banya|foldbirt|mezogazd|takarmany|faiskol|kertesz|virag|gyapju|jute'),
    ('Vegyipar, olaj, festék', r'vegyi|vegyesz|olajgy|olajker|festek|szappan|gyertya|petrol|koolaj|gyufa|illatszer|kozmetik|ragaszt|lakkgy|gazgyar|legszesz|dohanytozsde|dohanyaru'),
    ('Elektromos ipar, rádió, telefon', r'villamos|elektr|eleclro|telefon|tavbeszelo|villany'),
    ('Közlekedés, jármű, szállítás', r'szallito|szallitm|fuvar|kocsi|vasut|vaspalya|hajoz|automobil|kikoto|palyaudvar|kozlekedes'),
    ('Gép-, vas- és fémipar', r'gepgy|gepker|gepesz|gepkeresk|gepjav|\bgep|vaskeresk|vasaru|vasnagyk|vasonto|lakatos|kovacs|rezmuves|badogos|femaru|femes|onto|szerszam|kazan|acel|bronz|ezust|arany|ekszer|oras\b|orakeresk|musz[eé]r|kerekpar|fegyver|csavar|drot|lamp|kosz[oö]rus|vesnok'),
    ('Építőipar, építőanyag', r'epito|epitesz|epitomest|epulet|tegla|cement|marvany|kofarag|\bacs|uveg|parkett|cserep|kotelep|gipsz|szobafest|mazol|kalyha|vizvezet|csatorn|pala'),
    ('Fa- és bútoripar', r'butor|asztalos|fakeresk|tuzifa|fatelep|faipar|kosar|esztergal|karpit|fafarag|deszka|keretlec|zsindely'),
    ('Textil, ruházat, divat', r'szabo|divat|kalap|poszto|vaszon|selyem|rovid|fehernemu|kesztyu|szovott|szovet|textil|varro|ruha|fono|kotott|harisnya|csipke|paplan|agynemu|fuzo|szucs|prem|kelme|nyakkendo|zaszlo'),
    ('Bőr- és cipőipar', r'borkereskedo|borgyar|boraru|cipo|csizm|szijgyart|nyerges|timar|talpbor'),
    ('Oktatás, kultúra, egyház, egyesület', r'iskol|gimnaz|realisk|egyesul|egylet|tarsulat|kaszin|egyhaz|templom|pleban|plebani|szinhaz|muzeum|akadem|egyetem|intezet|szovetseg|\bklub|club|zarda|lelkesz|rabbi|alapitvany|konyvtar|zenede|kepzomuv|hirlapiro|iro\b|festomuvesz|szobrasz'),
    ('Személyi szolgáltatás', r'fodrasz|borbely|mosod|vegytisztit|fenykep|temetkez|kemenysepr|takarit|cseled|elhelyez|furdo|uszoda'),
    ('Mérnöki, műszaki és üzleti szolgáltatás', r'mernok|muszaki|ugynok|bizomany|kepviselo|kepviselet|hirdet|konyvelo|szabadalom|iroda\b|vallalkoz|ingatlan|czimiroda|cimiroda'),
    ('Kereskedelem (vegyes, nagy-, bizományi)', r'keresk|uzlet|aruhaz|raktar|kivitel'),
]
SZOTAR = [(A[a], re.compile(r'(?:' + p + r')')) for a, p in SZOTAR]
LAKAS = re.compile(r'\blakás|magánlakás|nyaraló|nyári lakás|villája', re.I)
SZEMELY = re.compile(r"^(?:(?:özv|dr|ifj|id)\.?\s+)?[A-ZÁÉÍÓÖŐÚÜŰ][\w'\-]+(?:\s+[A-Z]\.)*\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+\b(?:\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+\b)?")

def besorol(nev):
    if LAKAS.search(nev) and not re.search(r'üzlet|gyár|iroda|raktár', nev): return A['Magánszemélyek és egyéb'], 'lakás'
    f = fold(SZEMELY.sub('', nev, count=1)) if SZEMELY.match(nev) else fold(nev)   # személynévnél a foglalkozás a név után áll
    best = None
    for a, rx in SZOTAR:
        m = rx.search(f)
        if m and (best is None or (best[0] == A['Kereskedelem (vegyes, nagy-, bizományi)'])):
            if best is None or m.start() < 999: best = (a, m.group(0), m.start())
            if a != A['Kereskedelem (vegyes, nagy-, bizományi)']: break
    return (best[0], best[1]) if best else (-1, '')

T = json.load(open('/home/claude/w06/tetelek_1906_geo.json'))
st = collections.Counter()
for t in T:
    t['agazat'], t['agazat_kulcsszo'] = besorol(t['teljes_nev'])
    t['agazat_forras'] = 'kulcsszo' if t['agazat'] >= 0 else ''
    st['besorolt' if t['agazat'] >= 0 else 'besorolatlan'] += 1
json.dump(T, open('/home/claude/w06/tetelek_1906_geo.json', 'w'), ensure_ascii=False)
print(dict(st))
print(collections.Counter(AG[t['agazat']] for t in T if t['agazat'] >= 0).most_common())
