# B016 – A politikai ügyek foglalkozási összevetése (táblázat) és értelmező megjegyzések a Bűnös város jobb paneljén.
# 4 nyelv, nyilvános + belső; a B014 politikai-foglalkozás ábrája után, a „Korlátok” előtt.
import sys, os, json
ROOT, RJ = sys.argv[1], sys.argv[2]
R = json.load(open(RJ))['sorok']
ROWS = ['1919–1920', '1921–1932', '1933–1944', '1945–1949 népbíróság', '1945–1949 államrend (1946:VII.)', '1950–1956']
COLS = [['ipari munkás, iparos segéd'], ['napszámos, segédmunkás, fuvaros'], ['mezőgazdaság'], ['hivatalnok, tisztviselő'],
        ['kereskedő, kisárus, önálló iparos'], ['tanító, tanár', 'újságíró, író, művész', 'jogász, orvos, mérnök, pap'], ['katona, rendőr']]
HI = {(1, 5), (2, 0), (3, 3), (3, 4), (3, 6), (4, 2), (5, 1), (5, 2)}   # kiemelt cellák (sor, oszlop)
T = {
 'hu': dict(h='Foglalkozás szerint: összevetés és értelmezés', cap='A foglalkozással ismert vádlottak %-a',
            cols=['Ipari munkás', 'Nap-számos', 'Föld-műves', 'Hiva-talnok', 'Keres-kedő', 'Értel-miségi', 'Katona, rendőr'],
            rows=['1919–20', '1921–32', '1933–44', '1945–49, népbíróság', '1945–49, 1946:VII. tc.', '1950–56'],
            li=['<b>1919–20:</b> a Tanácsköztársaság vádlottjai között a munkások aránya ugyanakkora, mint az egyéb büntetőügyek vádlottjai között (44% és 42%, a napszámosokkal együtt). A felelősségre vonás a dolgozó város széles keresztmetszetét érte, nem egyetlen réteget.',
                '<b>1921–32:</b> az izgatási és sajtóperekben sok az értelmiségi (24%: tanítók, újságírók, ügyvédek).',
                '<b>1933–44:</b> az illegális mozgalom perei szinte csak munkásokat érintettek (61% munkás és napszámos).',
                '<b>1945–49:</b> a népbíróság elé főleg hivatalnokok, kereskedők, katonák és rendőrök – a régi rend középrétegei – kerültek; az államrend elleni (1946:VII. tc.) ügyek inkább földműveseket és házmestereket értek.',
                '<b>1950–56:</b> ismét az alsóbb rétegek vannak túlsúlyban: munkások, napszámosok és földművesek.'],
            mh='Fenntartások',
            mli=['1957 után a rekordokban csak a vádlottak 3%-ánál szerepel foglalkozás, ezért az 1956 utáni megtorlás foglalkozási képe ebből a forrásból nem rajzolható meg.',
                 'A foglalkozás 1933-tól egyre kevesebb vádlottnál ismert: 1933–44-ben 31%, 1945 után 21–23%.',
                 'Az összevetés az egyéb büntetőügyek vádlottjaihoz történt; hogy egy réteg a budapesti népességhez képest felül- vagy alulreprezentált volt-e, ahhoz a népszámlálások foglalkozási adatai kellenének.',
                 'A „politikai ügy” kulcsszavas besorolás; az 1945–49-es népbírósági vádlottak külön sorban szerepelnek. Egy személy több ügyben is előfordulhat.'],
            pref=''),
 'en': dict(h='By occupation: comparison and interpretation', cap='% of defendants with known occupation',
            cols=['Industrial worker', 'Day labourer', 'Farmer', 'Clerk', 'Merchant', 'Profes-sional', 'Soldier, police'],
            rows=['1919–20', '1921–32', '1933–44', '1945–49, people’s courts', '1945–49, Act VII/1946', '1950–56'],
            li=['<b>1919–20:</b> among those tried for the 1919 Soviet Republic, workers are as common as among defendants in other criminal cases (44% vs 42%, incl. day labourers). Retribution struck a broad cross-section of the working city, not a single stratum.',
                '<b>1921–32:</b> incitement and press trials include many professionals (24%: teachers, journalists, lawyers).',
                '<b>1933–44:</b> trials of the illegal movement concerned almost only workers (61% workers and day labourers).',
                '<b>1945–49:</b> people’s courts mainly tried clerks, merchants, soldiers and policemen – the middle strata of the old order; cases against the democratic order (Act VII/1946) more often hit farmers and caretakers.',
                '<b>1950–56:</b> the lower strata predominate again: workers, day labourers and farmers.'],
            mh='Caveats',
            mli=['After 1957 occupation is recorded for only 3% of defendants, so the occupational profile of the post-1956 reprisals cannot be drawn from this source.',
                 'From 1933 occupation is known for ever fewer defendants: 31% in 1933–44, 21–23% after 1945.',
                 'The comparison is with defendants in other criminal cases; whether a stratum was over- or under-represented relative to Budapest’s population would require census occupation data.',
                 '“Political case” is a keyword classification; people’s-court defendants of 1945–49 are shown in separate rows. One person may appear in several cases.'],
            pref='../'),
 'de': dict(h='Nach Beruf: Vergleich und Deutung', cap='% der Angeklagten mit bekanntem Beruf',
            cols=['Indus-trie-arbeiter', 'Tage-löhner', 'Land-wirt', 'Beamter, Ange-stellter', 'Kauf-mann', 'Akade-miker', 'Soldat, Polizei'],
            rows=['1919–20', '1921–32', '1933–44', '1945–49, Volksgerichte', '1945–49, Gesetz VII/1946', '1950–56'],
            li=['<b>1919–20:</b> Unter den wegen der Räterepublik Angeklagten ist der Arbeiteranteil so hoch wie bei den Angeklagten anderer Strafsachen (44 % gegenüber 42 %, mit Tagelöhnern). Die Abrechnung traf einen breiten Querschnitt der arbeitenden Stadt, nicht eine einzelne Schicht.',
                '<b>1921–32:</b> In Aufwiegelungs- und Presseprozessen viele Akademiker (24 %: Lehrer, Journalisten, Anwälte).',
                '<b>1933–44:</b> Die Prozesse der illegalen Bewegung betrafen fast nur Arbeiter (61 % Arbeiter und Tagelöhner).',
                '<b>1945–49:</b> Vor den Volksgerichten standen vor allem Beamte, Kaufleute, Soldaten und Polizisten – die Mittelschichten der alten Ordnung; Verfahren gegen die demokratische Ordnung (Gesetz VII/1946) trafen eher Bauern und Hausmeister.',
                '<b>1950–56:</b> Wieder überwiegen die unteren Schichten: Arbeiter, Tagelöhner und Bauern.'],
            mh='Vorbehalte',
            mli=['Nach 1957 ist der Beruf nur bei 3 % der Angeklagten vermerkt; das Berufsprofil der Vergeltung nach 1956 lässt sich aus dieser Quelle nicht zeichnen.',
                 'Ab 1933 ist der Beruf bei immer weniger Angeklagten bekannt: 1933–44 bei 31 %, nach 1945 bei 21–23 %.',
                 'Verglichen wird mit Angeklagten anderer Strafsachen; ob eine Schicht gegenüber der Bevölkerung Budapests über- oder unterrepräsentiert war, erforderte die Berufsdaten der Volkszählungen.',
                 '„Politisches Verfahren“ beruht auf Schlüsselwörtern; Volksgerichtsangeklagte 1945–49 stehen in eigenen Zeilen. Eine Person kann in mehreren Verfahren vorkommen.'],
            pref='../'),
 'fr': dict(h='Par profession : comparaison et interprétation', cap='% des accusés à profession connue',
            cols=['Ouvrier', 'Jour-nalier', 'Agri-culteur', 'Em-ployé', 'Com-merçant', 'Intel-lectuel', 'Militaire, police'],
            rows=['1919–20', '1921–32', '1933–44', '1945–49, tribunaux populaires', '1945–49, loi VII/1946', '1950–56'],
            li=['<b>1919–20 :</b> parmi les accusés liés à la République des conseils, la part des ouvriers est la même que parmi les accusés des autres affaires pénales (44 % contre 42 %, journaliers compris). La répression a touché une large coupe de la ville laborieuse, non une seule couche.',
                '<b>1921–32 :</b> beaucoup d’intellectuels dans les procès d’incitation et de presse (24 % : instituteurs, journalistes, avocats).',
                '<b>1933–44 :</b> les procès du mouvement illégal ne concernent presque que des ouvriers (61 % d’ouvriers et de journaliers).',
                '<b>1945–49 :</b> les tribunaux populaires jugent surtout employés, commerçants, militaires et policiers – les couches moyennes de l’ancien régime ; les affaires contre l’ordre démocratique (loi VII/1946) touchent plutôt paysans et concierges.',
                '<b>1950–56 :</b> les couches populaires dominent de nouveau : ouvriers, journaliers, paysans.'],
            mh='Réserves',
            mli=['Après 1957, la profession n’est notée que pour 3 % des accusés : le profil professionnel de la répression d’après 1956 ne peut être établi à partir de cette source.',
                 'Dès 1933, la profession est connue pour de moins en moins d’accusés : 31 % en 1933–44, 21–23 % après 1945.',
                 'La comparaison porte sur les accusés des autres affaires pénales ; savoir si une couche était sur- ou sous-représentée par rapport à la population de Budapest exigerait les données professionnelles des recensements.',
                 '« Affaire politique » repose sur des mots-clés ; les accusés des tribunaux populaires de 1945–49 figurent sur des lignes distinctes. Une même personne peut apparaître dans plusieurs affaires.'],
            pref='../'),
}
def g(row, keys): return sum(R[row]['megoszlas'].get(k, 0) for k in keys)
def blk(lang):
    t = T[lang]; dec = (lambda v: f'{v:.0f}')
    th = ''.join(f'<th style="text-align:right;padding:3px 3px;font-weight:600">{c.replace("-", "&shy;")}</th>' for c in t['cols'])
    trs = ''
    for i, r in enumerate(ROWS):
        tds = ''.join(f'<td style="text-align:right;padding:3px 3px{";font-weight:700;background:#f6e3d7" if (i, j) in HI else ""}">{dec(g(r, k))}</td>' for j, k in enumerate(COLS))
        trs += f'<tr><td style="padding:3px 3px">{t["rows"][i]}</td>{tds}</tr>'
    tab = (f'<table class="ev" style="font-size:11px;table-layout:fixed"><caption style="caption-side:bottom;font-size:10.5px;color:#777;text-align:left;padding-top:3px">{t["cap"]}</caption>'
           f'<colgroup><col style="width:24%">' + '<col>' * 7 + f'</colgroup><tr><th></th>{th}</tr>{trs}</table>')
    li = ''.join(f'<li>{x}</li>' for x in t['li']); mli = ''.join(f'<li>{x}</li>' for x in t['mli'])
    return f"<h4>{t['h']}</h4>{tab}<ul>{li}</ul><p style=\"margin-bottom:2px\"><b>{t['mh']}</b></p><ul style=\"font-size:12px\">{mli}</ul>"
ANCHOR = "`<h4>${BVT.korl_h}</h4>"
def patch(path, lang):
    s = open(path, encoding='utf-8').read()
    if 'B016-tabla' in s: print('már javítva', path); return
    if s.count(ANCHOR) != 1: sys.exit(f'HIBA {path}: horgony {s.count(ANCHOR)}x')
    b = blk(lang).replace('`', "'").replace('${', '$ {')
    s = s.replace(ANCHOR, '`<!--B016-tabla-->' + b + '`+\n    ' + ANCHOR); open(path, 'w', encoding='utf-8').write(s); print('ok', path)
for root in ('hallo-budapest', 'hallo-budapest_belso'):
    for lang in ('hu', 'en', 'de', 'fr'):
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        if os.path.exists(p): patch(p, lang)
