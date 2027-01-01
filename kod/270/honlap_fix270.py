# 270 – Háztulajdon: a meglévő megállapítások alá a forrópont-próba (Getis–Ord Gi*) ábrája, ahol az erős mintázat igazolja őket:
#   1933 „Bérjövedelem” → bérjövedelem forró/hideg pontjai; 1933 „Budai második otthonok” → családi ház és villa forró pontjai;
#   1942 „Korszerűsítés” → lift, központi fűtés, emeletszám forró/hideg pontjai (három panel).
# Az ábrák beágyazott PNG-k (a 256-os ábrák mintájára, nagyítható); a feliratok nyelvenként.
# Használat: honlap_fix270.py be.html ki.html hu|en|de|fr <ábramappa>
import sys, base64
be, ki, lang, ABR = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].rstrip('/')
h = open(be, encoding='utf-8').read()
B64 = {k: base64.b64encode(open(f'{ABR}/fp_{k}.png', 'rb').read()).decode() for k in ('ber33', 'villa33', 'korsz42')}

T = {
 'hu': {
  'li': {'ber33': '<li><b>Bérjövedelem</b>:', 'villa33': '<li><b>Budai második otthonok.</b>', 'korsz42': '<li><b>Korszerűsítés:</b>'},
  'alt': {'ber33': 'Forró pontok: bérjövedelem, 1933', 'villa33': 'Forró pontok: családi házak és villák, 1933', 'korsz42': 'Forró pontok, 1942: lift, központi fűtés, emeletszám'},
  'cap': {
   'ber33': 'Forró pontok: bérjövedelem, 1933. Vörös: a cella és nyolc szomszédja együtt magasabb medián bérjövedelmet mutat, mint ami véletlenül várható (sötétvörös: p ≤ 0,001); kék keretes: alacsonyabbat; szürke: nem tér el a véletlentől. Az 1 255 cellából 101 forró, ebből 99 a belső pesti kerületekben (IV–IX.), és 105 hideg, ebből 69 Zuglóban.',
   'villa33': 'Forró pontok: a családi házak és villák aránya, 1933. Vörös: a cella és nyolc szomszédja együtt nagyobb arányt mutat, mint ami véletlenül várható (sötétvörös: p ≤ 0,001); szürke: nem tér el a véletlentől. A 113 forró cellából 108 Budán, az akkori I. és II. kerületben van, 5 Zuglóban; hideg cella nincs.',
   'korsz42': 'Forró pontok, 1942: (a) lift, (b) központi fűtés, (c) emeletszám. Vörös: a cella és nyolc szomszédja együtt magasabb értéket mutat, mint ami véletlenül várható (sötétvörös: p ≤ 0,001); kék keretes: alacsonyabbat; szürke: nem tér el a véletlentől. A lift 54 forró cellájából 52, a központi fűtés 35-éből 33 a Lipótvárosban és a Belvárosban van; az emeletszám 97 forró cellája a belső pesti kerületekben (IV–IX.) sorakozik, 68 hideg cellájának zöme Óbudán, Kőbányán és a II. kerületben van.'},
  'mod': 'Getis–Ord Gi*-próba 200 m-es cellákon (legalább 5 ingatlan): a cella és nyolc szomszédja, 99 999 véletlen keveréssel; a hamis felfedezések aránya legfeljebb 5%. Forrás: ingatlan-címtár {ev}; saját feldolgozás.'},
 'en': {
  'li': {'ber33': '<li><b>Rental income</b>:', 'villa33': '<li><b>Second homes in Buda.</b>', 'korsz42': '<li><b>Modernisation:</b>'},
  'alt': {'ber33': 'Hot spots: rental income, 1933', 'villa33': 'Hot spots: family houses and villas, 1933', 'korsz42': 'Hot spots, 1942: lift, central heating, number of storeys'},
  'cap': {
   'ber33': 'Hot spots: rental income, 1933. Red: the cell and its eight neighbours together show a higher median rental income than expected by chance (dark red: p ≤ 0.001); blue outline: lower; grey: no departure from chance. Of the 1,255 cells, 101 are hot, 99 of them in the inner Pest districts (IV–IX), and 105 cold, 69 of them in Zugló.',
   'villa33': 'Hot spots: share of family houses and villas, 1933. Red: the cell and its eight neighbours together show a higher share than expected by chance (dark red: p ≤ 0.001); grey: no departure from chance. Of the 113 hot cells, 108 are in Buda, in the then districts I and II, and 5 in Zugló; there are no cold cells.',
   'korsz42': 'Hot spots, 1942: (a) lift, (b) central heating, (c) number of storeys. Red: the cell and its eight neighbours together show a higher value than expected by chance (dark red: p ≤ 0.001); blue outline: lower; grey: no departure from chance. Of the 54 hot cells for lifts, 52, and of the 35 for central heating, 33 lie in Lipótváros and the Belváros (inner city); the 97 hot cells for storeys line the inner Pest districts (IV–IX), while most of the 68 cold cells are in Óbuda, Kőbánya and district II.'},
  'mod': 'Getis–Ord Gi* test on 200 m cells (at least 5 properties): each cell with its eight neighbours, 99,999 random permutations; false discovery rate at most 5%. Source: property directory {ev}; own processing.'},
 'de': {
  'li': {'ber33': '<li><b>Mieteinnahmen</b>:', 'villa33': '<li><b>Zweitwohnsitze in Buda.</b>', 'korsz42': '<li><b>Modernisierung:</b>'},
  'alt': {'ber33': 'Hotspots: Mieteinnahmen, 1933', 'villa33': 'Hotspots: Einfamilienhäuser und Villen, 1933', 'korsz42': 'Hotspots, 1942: Aufzug, Zentralheizung, Geschosszahl'},
  'cap': {
   'ber33': 'Hotspots: Mieteinnahmen, 1933. Rot: Die Zelle und ihre acht Nachbarn zeigen zusammen einen höheren Median der Mieteinnahmen, als zufällig zu erwarten wäre (dunkelrot: p ≤ 0,001); blau umrandet: einen niedrigeren; grau: keine Abweichung vom Zufall. Von den 1.255 Zellen sind 101 Hotspots, davon 99 in den inneren Pester Bezirken (IV–IX), und 105 Coldspots, davon 69 in Zugló.',
   'villa33': 'Hotspots: Anteil der Einfamilienhäuser und Villen, 1933. Rot: Die Zelle und ihre acht Nachbarn zeigen zusammen einen höheren Anteil, als zufällig zu erwarten wäre (dunkelrot: p ≤ 0,001); grau: keine Abweichung vom Zufall. Von den 113 Hotspots liegen 108 in Buda, im damaligen I. und II. Bezirk, und 5 in Zugló; Coldspots gibt es keine.',
   'korsz42': 'Hotspots, 1942: (a) Aufzug, (b) Zentralheizung, (c) Geschosszahl. Rot: Die Zelle und ihre acht Nachbarn zeigen zusammen einen höheren Wert, als zufällig zu erwarten wäre (dunkelrot: p ≤ 0,001); blau umrandet: einen niedrigeren; grau: keine Abweichung vom Zufall. Von den 54 Aufzug-Hotspots liegen 52, von den 35 der Zentralheizung 33 in der Lipótváros und der Belváros (Innenstadt); die 97 Hotspots der Geschosszahl reihen sich in den inneren Pester Bezirken (IV–IX), die meisten der 68 Coldspots liegen in Óbuda, Kőbánya und im II. Bezirk.'},
  'mod': 'Getis–Ord-Gi*-Test auf 200-m-Zellen (mindestens 5 Immobilien): jede Zelle mit ihren acht Nachbarn, 99.999 Zufallspermutationen; Falscherkennungsrate höchstens 5 %. Quelle: Immobilienverzeichnis {ev}; eigene Bearbeitung.'},
 'fr': {
  'li': {'ber33': '<li><b>Revenu locatif</b> :', 'villa33': '<li><b>Résidences secondaires à Buda.</b>', 'korsz42': '<li><b>Modernisation :</b>'},
  'alt': {'ber33': 'Points chauds : revenu locatif, 1933', 'villa33': 'Points chauds : maisons individuelles et villas, 1933', 'korsz42': 'Points chauds, 1942 : ascenseur, chauffage central, nombre d’étages'},
  'cap': {
   'ber33': 'Points chauds : revenu locatif, 1933. Rouge : la cellule et ses huit voisines présentent ensemble un revenu locatif médian plus élevé que ce que le hasard laisserait attendre (rouge foncé : p ≤ 0,001) ; contour bleu : plus faible ; gris : pas d’écart au hasard. Sur 1 255 cellules, 101 sont des points chauds, dont 99 dans les arrondissements centraux de Pest (IV–IX), et 105 des points froids, dont 69 à Zugló.',
   'villa33': 'Points chauds : part des maisons individuelles et villas, 1933. Rouge : la cellule et ses huit voisines présentent ensemble une part plus élevée que ce que le hasard laisserait attendre (rouge foncé : p ≤ 0,001) ; gris : pas d’écart au hasard. Sur les 113 points chauds, 108 se trouvent à Buda, dans les Ier et IIe arrondissements de l’époque, et 5 à Zugló ; il n’y a pas de point froid.',
   'korsz42': 'Points chauds, 1942 : (a) ascenseur, (b) chauffage central, (c) nombre d’étages. Rouge : la cellule et ses huit voisines présentent ensemble une valeur plus élevée que ce que le hasard laisserait attendre (rouge foncé : p ≤ 0,001) ; contour bleu : plus faible ; gris : pas d’écart au hasard. Sur les 54 points chauds de l’ascenseur, 52, et sur les 35 du chauffage central, 33 se trouvent à Lipótváros et dans le Belváros (centre-ville) ; les 97 points chauds du nombre d’étages s’alignent dans les arrondissements centraux de Pest (IV–IX), la plupart des 68 points froids sont à Óbuda, à Kőbánya et dans le IIe arrondissement.'},
  'mod': 'Test Gi* de Getis–Ord sur des cellules de 200 m (au moins 5 immeubles) : chaque cellule avec ses huit voisines, 99 999 permutations aléatoires ; taux de fausses découvertes au plus 5 %. Source : répertoire immobilier {ev} ; traitement propre.'},
}[lang]
EV = {'ber33': '1933', 'villa33': '1933', 'korsz42': '1942'}
for s in list(T['cap'].values()) + [T['mod']]:
    assert '`' not in s and '${' not in s

def tartomany(fn):
    i = h.find(fn); assert i > 0, fn
    j = min(x for x in (h.find('\nasync function ', i + 10), h.find('\nfunction ', i + 10)) if x > 0)
    return i, j

def beszur(k, fn):
    global h
    i, j = tartomany(fn); reg = h[i:j]
    a = T['li'][k]; assert reg.count(a) == 1, (k, reg.count(a))
    p = reg.find(a); e = reg.find('</li>', p); assert e > p
    abra = (f'<img data-k270="1" src="data:image/png;base64,{B64[k]}" alt="{T["alt"][k]}" '
            f'style="width:100%;border:1px solid #ddd;margin:6px 0 2px;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)">'
            f'<p class="abraal" data-k270="1">{T["cap"][k]} {T["mod"].format(ev=EV[k])}</p>')
    reg = reg[:e] + abra + reg[e:]
    h = h[:i] + reg + h[j:]

beszur('ber33', 'async function viewHaz(')
beszur('villa33', 'async function viewHaz(')
beszur('korsz42', 'async function viewHaz42')
assert h.count('data-k270="1"') == 6
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, len(h))
