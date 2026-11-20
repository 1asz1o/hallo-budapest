import re,json,collections,sys
R=[
('Pénzügy, bank, biztosítás', r'bank|takarékp|tőzsd|tözsd|biztosít|hitel|pénzváltó|értékpap|zálog|pénztár'),
('Jog, közigazgatás, hatóság', r'ügyvéd|közjegyz|bíróság|biróság|hivatal|minisztér|konzul|követség|rendőr|vám|adóügy|szabadalm|törvényszék|hatóság|főváros|magyar királyi|m\. kir'),
('Egészségügy', r'orvos|művégtag|művégtas|kórház|klinik|gyógy|szanatór|fogász|fogorv|patik|gyógyszer|ápol|szülésznő|betegs|fertőtlen|röntgen|bakteriol|labor|kötszer|egészségügy|elmegyógy|drogéri|műszem|állatorv|állategészs|fürdő'),
('Mérnöki, műszaki és üzleti szolgáltatás', r'mérnök|műszak|organisat|küldönc|épitész|építész|szakért|könyvvizsg|iroda|ügynök|képvisel|bizomány|forditó|fordító|tolmács|hirdet|reklám|nyomoz|tudakoz|közvetít|közvetit|ellenőrz|revizor'),
('Építőipar, építőanyag', r'épít|épit|cement|beton|tégla|mész|cserép|kő|kövez|aszfalt|burkol|vakol|szigetel|üveg|ács|kőműves|parketta|bádogos|vízvezeték|vizvezeték|csatorn|állvány|festő|mázoló|tető|gipsz|eternit|kályh|csempe|márvány|homok|kavics|mozaik'),
('Gép-, vas- és fémipar', r'gép|szerelő|harang|tömítő|fogaskerék|csapágy|gözfüt|gőzfűt|hűtő|tükör|portál|vas|fém|acél|réz|alumin|bádog|öntöd|kovács|lakatos|csavar|drót|mérleg|szivatty|kazán|daru|felvonó|motor|turbin|hegeszt|esztergály|szerszám|cső|armatur|páncél|sodrony|lánc|rugó|kés|ólom|cink|horgan|bronz|ón\b|érc|galvan|mechanik|műszer|mérő'),
('Elektromos ipar, rádió, telefon', r'elektr|villam|rádió|radio|telefon|távir|izzó|akkumul|elem|világít|vilagit|csillár|lámpa'),
('Közlekedés, jármű, szállítás', r'auto|autó|közlekedés|kocsi|kerékpár|motorkerékp|szállít|szállit|fuvar|költöztet|hajó|repül|vasút|vasut|garázs|taxi|bérautó|gumi|abroncs|karosszér|nyereg|szekér|kárpitos|utazás|idegenforg|menetjegy|raktároz|beraktáz'),
('Vegyipar, olaj, festék', r'vegy|olaj|benzin|festék|lakk|szappan|gyerty|illatszer|kozmetik|enyv|gáz|sav|kátrány|műanyag|celluloid|galalith|robban|lőpor|gyufa|tinta|ragasz|kenőcs|fehérítő|fehérit|parfüm|esszencia|essencia|aether|gyanta|műtrágya|trágya|kén|sósav|keményít'),
('Textil, ruházat, divat', r'textil|kartonnyom|szőrme|szörme|kelengy|paszomány|szőnyeg|függöny|ponyv|nadrágtart|szövő|fonó|fonal|pamut|gyapj|selyem|len\b|vászon|kötött|kötő|harisny|szab[óo]|ruh|divat|fehérnem|kalap|sapka|kesztyű|nyakkend|gallér|ing|himz|csipke|paplan|ágynem|posztó|zsinór|gomb|pertli|szalag|esernyő|ernyő|fűző|füző|szűcs|szücs|szőrme|bélés|konfekció|varr'),
('Bőr- és cipőipar', r'bőr|cipő|csizm|talp|szíj|bőrönd|táska|kesztyű'),
('Fa- és bútoripar', r'\bfa|fa[a-zé]|asztalos|bútor|butor|kárpit|esztergá|kosár|hord[óo]|kádár|láda|parafa|fűrész|fürész|deszka|keret|tölgy|fenyő|gyalu'),
('Papír, nyomda, sajtó, könyv', r'papír|sokszoros|pecsét|vésnök|transparens|tapét|papir|nyomd|könyv|hírlap|hirlap|újság|ujság|lap[ok]|folyóirat|kiadó|kliché|cinkogr|fotocink|litogr|grafik|betű|betü|bélyegz|boríték|boriték|doboz|naptár|évkönyv|kartonnág|térkép|irószer|írószer'),
('Élelmiszeripar és -kereskedelem', r'élelm|szalonna|hus\b|husf|szikv|füszer|fűszer|csemege|gyarmat|liszt|malom|malm|pék|kenyér|sütő|cukr|csokolád|kávé|tea\b|tej|vaj|sajt|tojás|baromfi|hús|mészár|hentes|szalámi|kolbász|konzerv|gyümölcs|zöldség|főzelék|bor|sör|pálinka|szesz|likőr|ecet|élesztő|ásványvíz|szikvíz|szódavíz|gabona|termény|burgonya|paprika|méz|dohány|szivar|cigaret|hal\b|halak|jég|tészta|makaróni|ostya|keksz|dió|mák|cukor|keményít|malát|panir|gyógyszertár'),
('Vendéglátás, szálloda, szórakozás', r'vendégl|vendégiő|étterem|éttermek|kávéház|kávémér|szálloda|szálló|panzió|penzió|söröző|bormérés|kifőzd|cukrász|mozi|szinház|színház|mulató|orfeum|kabaré|bár\b|tánc|bookmaker|billiárd|kártya|sport|artista|zene|hangszer|film|fénykép|beszélőgép|lemez'),
('Személyi szolgáltatás', r'fodrász|poloska|molyirt|üdülő|borbély|tisztít|tisztit|mosod|vasal|kelmefest|kozmetik|manikűr|pedikűr|fürdő|temetk|koporsó|sírk|virág|kertész|óra|ékszer|arany|ezüst|optik|látszerész|takarít|takarit|féregirt|kéményseprő|kulcs|esernyőjav'),
('Oktatás, kultúra, egyház, egyesület', r'iskol|szeminár|muzeum|szinész|színész|szobrász|iparművész|ipartestület|tanfolyam|tanár|oktat|intézet|egyesület|egylet|társulat|szövetség|kamar|egyház|hitközs|templom|zárda|múzeum|könyvtár|kölcsönkönyvt|akadém|egyetem|árvaház|menház|alapítvány|klub|kör\b|szövetkezet'),
('Mezőgazdaság, bánya, energia, nyersanyag', r'mezőgazd|közmű|közlőmű|szőll|szöll|konkoly|gazdas|bérgazd|vetőmag|magv|magterm|állat|ló\b|lovak|takarmány|széna|szalma|erdő|bány|szén|koksz|tűzif|tüzif|olajf|gyapjú|bél\b|bélke|bélnagy|toll|sertés|vágóhíd|kender|antracit|brikett|tőzeg'),
('Kereskedelem (vegyes, nagy-, bizományi)', r'kereskedő|háztartási|játék|lakásberend|kereskedés|nagykeresk|raktár|áruház|bazár|vegyes|üzlet|kiviteli|behozatal|export|import|ügynökség|vásár|mintavásár|árverés|aukció|kölcsönz|zsibárus|ócska|használt|antikvár'),
('Magánszemélyek és egyéb', r'magánzó|magánzók'),
]
CR=[(n,re.compile(p,re.I)) for n,p in R]
def sector(rovat):
    main=rovat.split(' – ')[0]; full=rovat
    for t in (full, main):
        for n,c in CR:
            if c.search(t): return n
    return 'Besorolatlan'
if __name__=='__main__':
    L=json.load(open('szak_link.json'))
    c=collections.Counter(sector(x['rovat']) for x in L); print(c.most_common())
    u=collections.Counter(x['rovat'] for x in L if sector(x['rovat'])=='Besorolatlan'); print(u.most_common(60))
