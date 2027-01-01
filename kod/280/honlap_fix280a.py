# 280a – Ipartopográfia és Ipar → Változások: egységes szerkezet (négy próba saját alcímmel, kettőzött címek
# összevonva, félkövér álcímekből alcím, szürke szöveg csak megjegyzéssorban, ábraszám mindig az alcímen,
# táblázatszám) és közérthető szakszavak (elöl a leírás, a szakszó zárójelben), négy nyelven.
# Futtatás: python3 honlap_fix280a.py <lapok mappája>   (index.html, en/, de/, fr/ helyben módosul)
import sys, re, json, os
D = sys.argv[1]
NAPLO = []

def R(s, old, new, n=1, nev=''):
    c = s.count(old)
    if n is not None and c != n:
        raise SystemExit(f'HIBA [{nev}] várt {n}, talált {c}: {old[:90]!r}')
    if c == 0:
        raise SystemExit(f'HIBA [{nev}] nincs meg: {old[:90]!r}')
    NAPLO.append((nev, c, old[:70]))
    return s.replace(old, new)

# ---- címsorok: régi → új (nyelvenként) ----
H = {
 'hu': dict(
  t1=('Mennyire valódiak a típusok?', 'Első próba: megmaradnak-e a típusok, ha az adatokat újramintavételezzük?'),
  t2=('Egy adat, két ábrázolás: az 1929-es övezettípusok kritikája', 'Második próba: egy adat, két ábrázolás – típusok vagy folytonos tengelyek?'),
  t2b='Egy adat, két ábrázolás',
  t3b='Harmadik próba: rács nélküli, sűrűségalapú klaszterezés (DBSCAN).', t3='Harmadik próba: rács nélküli, sűrűségalapú csoportosítás (DBSCAN, HDBSCAN)',
  t3h='Rács nélküli sűrűségalapú klaszterezés',
  t4=('Negyedik próba: forró pontok (Getis–Ord Gi*)', 'Negyedik próba: a véletlennél erősebb helyi sűrűsödések (forró pontok, Getis–Ord Gi*)'),
  t5b='Módszertani tanulság.', t5='Módszertani tanulság',
  d13=('Övezettípusok dendrogramja', 'Az övezettípusok összevonási fája (dendrogram)'),
  k33=('Kisvállalkozás-konstellációk hat nagyüzem körül', 'Kisvállalkozások hat nagyüzem környezetében'),
  c40=('Tíz idősík együtt (1906–1950): tengelyek, típusok, határok, csomópontok', 'Fő eredmények a tíz idősíkon'),
  c51=('Kiegészítő réteg: cégtelefonkönyv 1941', 'Cégtelefonkönyv, 1941'),
  c52=('Kiegészítés: a peremvárosok iparosai és kereskedői, 1931', 'A peremvárosok iparosai és kereskedői, 1931'),
  c61=('Városrészek felemelkedése és lecsúszása, 1906–1950', 'Városrészek rangsora az egészségügyi, jogi, pénzügyi és mérnöki foglalkozású előfizetők aránya szerint, 1906–1950'),
  muted='<p class="muted">A hat típus nagy rajzolata',
  tab=('<p class="muted">A legnagyobb városi arányváltozások (ágazat, ${A} → ${B}):</p>', '<p class="tabcim280" data-edtab="1. táblázat.">Az ágazatok városi részesedésének legnagyobb változásai: az ágazat tételeinek aránya a város összes tételéből, ${A} → ${B}</p>'),
 ),
 'en': dict(
  t1=('How real are the types?', 'First test: do the types survive when the data are resampled?'),
  t2=('One dataset, two representations: a critique of the 1929 zone types', 'Second test: one dataset, two representations – types or continuous axes?'),
  t2b='One dataset, two representations',
  t3b='Third test: grid-free, density-based clustering (DBSCAN).', t3='Third test: grid-free, density-based grouping (DBSCAN, HDBSCAN)',
  t3h='Grid-free density-based clustering',
  t4=('Fourth test: hot spots (Getis–Ord Gi*)', 'Fourth test: local concentrations stronger than chance (hot spots, Getis–Ord Gi*)'),
  t5b='Methodological lesson.', t5='Methodological lesson',
  d13=('Dendrogram of zone types', 'The merging tree of the zone types (dendrogram)'),
  k33=('Small-business constellations around six large plants', 'Small businesses in the surroundings of six large plants'),
  cap33=('Small-business constellations around six large works: ', 'Small businesses in the surroundings of six large plants: '),
  c40=('Ten time layers together (1906–1950): axes, types, boundaries, hubs', 'Main findings across the ten time layers'),
  c51=('Supplementary layer: firm telephone directory 1941', 'Firm telephone directory, 1941'),
  c52=('Supplement: craftsmen and traders of the suburbs, 1931', 'Craftsmen and traders of the suburbs, 1931'),
  c61=('The rise and decline of neighbourhoods, 1906–1950', 'Ranking of neighbourhoods by the share of subscribers in health, law, finance and engineering, 1906–1950'),
  muted='<p class="muted">The broad pattern of the six types',
  tab=('<p class="muted">The largest city-wide changes in shares (sector, ${A} → ${B}):</p>', '<p class="tabcim280" data-edtab="Table 1.">The largest changes in the city-wide shares of the sectors: the sector’s entries as a share of all entries in the city, ${A} → ${B}</p>'),
 ),
 'de': dict(
  t1=('Wie real sind die Typen?', 'Erster Test: Bleiben die Typen erhalten, wenn die Daten neu gezogen werden?'),
  t2=('Ein Datensatz, zwei Darstellungen: Kritik der Zonentypen von 1929', 'Zweiter Test: ein Datensatz, zwei Darstellungen – Typen oder stetige Achsen?'),
  t2b='Ein Datensatz, zwei Darstellungen',
  t3b='Dritter Test: rasterfreies, dichtebasiertes Clustering (DBSCAN).', t3='Dritter Test: rasterfreie, dichtebasierte Gruppierung (DBSCAN, HDBSCAN)',
  t3h='Rasterfreies dichtebasiertes Clustering',
  t4=('Vierter Test: Brennpunkte (Getis–Ord Gi*)', 'Vierter Test: lokale Verdichtungen, stärker als der Zufall (Brennpunkte, Getis–Ord Gi*)'),
  t5b='Methodische Lehre.', t5='Methodische Lehre',
  d13=('Dendrogramm der Zonentypen', 'Der Vereinigungsbaum der Zonentypen (Dendrogramm)'),
  k33=('Kleinbetriebs-Konstellationen um sechs Großbetriebe', 'Kleinbetriebe im Umfeld von sechs Großbetrieben'),
  c40=('Zehn Zeitschichten zusammen (1906–1950): Achsen, Typen, Grenzen, Knoten', 'Wichtigste Ergebnisse über die zehn Zeitschichten'),
  c51=('Ergänzende Ebene: Firmentelefonbuch 1941', 'Firmentelefonbuch, 1941'),
  c52=('Ergänzung: Handwerker und Händler der Vororte, 1931', 'Handwerker und Händler der Vororte, 1931'),
  c61=('Aufstieg und Abstieg der Stadtviertel, 1906–1950', 'Rangfolge der Stadtviertel nach dem Anteil der Teilnehmer aus Gesundheitswesen, Recht, Finanzen und Ingenieurwesen, 1906–1950'),
  muted='<p class="muted">Das Grobmuster der sechs Typen',
  tab=('<p class="muted">Die größten Anteilsveränderungen in der Gesamtstadt (Branche, ${A} → ${B}):</p>', '<p class="tabcim280" data-edtab="Tabelle 1.">Die größten Veränderungen der gesamtstädtischen Branchenanteile: Einträge der Branche als Anteil an allen Einträgen der Stadt, ${A} → ${B}</p>'),
 ),
 'fr': dict(
  t1=('Les types sont-ils réels ?', 'Premier test : les types se maintiennent-ils quand on rééchantillonne les données ?'),
  t2=('Une donnée, deux représentations : critique des types de zones de 1929', 'Deuxième test : une donnée, deux représentations – types ou axes continus ?'),
  t2b='Une donnée, deux représentations',
  t3b='Troisième test : classification par densité, sans grille (DBSCAN).', t3='Troisième test : regroupement par densité, sans grille (DBSCAN, HDBSCAN)',
  t3h='Classification par densité sans grille',
  t4=('Quatrième test : points chauds (Getis–Ord Gi*)', 'Quatrième test : concentrations locales plus fortes que le hasard (points chauds, Getis–Ord Gi*)'),
  t5b='Leçon méthodologique.', t5='Leçon méthodologique',
  d13=('Dendrogramme des types de zones', 'L’arbre de regroupement des types de zones (dendrogramme)'),
  k33=('Constellations de petites entreprises autour de six grandes usines', 'Petites entreprises dans l’environnement de six grandes usines'),
  cap33=('Constellations de petites entreprises autour de six grandes usines : ', 'Petites entreprises dans l’environnement de six grandes usines : '),
  c40=('Dix couches temporelles ensemble (1906–1950) : axes, types, limites, nœuds', 'Principaux résultats sur les dix couches temporelles'),
  c51=('Couche complémentaire : annuaire des entreprises 1941', 'Annuaire des entreprises, 1941'),
  c52=('Complément : artisans et commerçants des banlieues, 1931', 'Artisans et commerçants des banlieues, 1931'),
  c61=('Ascension et déclin des quartiers, 1906–1950', 'Classement des quartiers selon la part des abonnés de la santé, du droit, de la finance et de l’ingénierie, 1906–1950'),
  muted='<p class="muted">Le dessin général des six types',
  tab=('<p class="muted">Les plus fortes variations de parts à l’échelle de la ville (secteur, ${A} → ${B}):</p>', '<p class="tabcim280" data-edtab="Tableau 1.">Les plus fortes variations des parts sectorielles à l’échelle de la ville : entrées du secteur en part de toutes les entrées de la ville, ${A} → ${B}</p>'),
 ),
}

def szerkezet(s, h, L):
    k = lambda t: f'["{t}", '
    # 1. próba
    s = R(s, f'<h4>{h["t1"][0]}</h4>', f'<h4>{h["t1"][1]}</h4>', 1, L + ' t1 h4')
    s = R(s, k(h['t1'][0]) + '["2.1"]]', k(h['t1'][1]) + '["2.1"]]', 1, L + ' t1 K276')
    # 2. próba: a két cím egy szakasz, az ábra a próba alá kerül
    s = R(s, f'<h4>{h["t2"][0]}</h4>', f'<h4>{h["t2"][1]}</h4>', 1, L + ' t2 h4')
    s = R(s, f'<h4>{h["t2b"]}</h4>', '', 1, L + ' t2b h4 ki')
    s = R(s, k(h['t2'][0]) + '[]], ' + k(h['t2b']) + '["2.2"]]', k(h['t2'][1]) + '["2.2"]]', 1, L + ' t2 K276')
    # 3. próba: a félkövér bekezdésfejből alcím, a külön ábracím az alá
    s = R(s, f'<p><b>{h["t3b"]}</b> ', f'<h4>{h["t3"]}</h4>\n   <p>', 1, L + ' t3 p->h4')
    s = R(s, f'<h4>{h["t3h"]}</h4>', '', 1, L + ' t3h h4 ki')
    # 4. próba és a módszertani tanulság
    s = R(s, f'<h4>{h["t4"][0]}</h4>', f'<h4>{h["t4"][1]}</h4>', 1, L + ' t4 h4')
    s = R(s, f'<p><b>{h["t5b"]}</b> ', f'<h4>{h["t5"]}</h4>\n   <p>', 1, L + ' t5 p->h4')
    s = R(s, k(h['t3h']) + '["2.3"]], ' + k(h['t4'][0]) + '[]]', k(h['t3']) + '["2.3"]], ' + k(h['t4'][1]) + '[]], ' + k(h['t5']) + '[]]', 1, L + ' t3-5 K276')
    # érdemi bekezdés nem szürke
    s = R(s, h['muted'], h['muted'].replace('<p class="muted">', '<p>'), 1, L + ' muted')
    # további címek
    s = R(s, f'<h4>{h["d13"][0]}</h4>', f'<h4>{h["d13"][1]}</h4>', 1, L + ' d13 h4')
    s = R(s, k(h['d13'][0]) + '["1.3"]]', k(h['d13'][1]) + '["1.3"]]', 1, L + ' d13 K276')
    s = R(s, f'<h4>{h["k33"][0]}</h4>', f'<h4>{h["k33"][1]}</h4>', 1, L + ' k33 h4')
    s = R(s, k(h['k33'][0]) + '["3.3"]]', k(h['k33'][1]) + '["3.3"]]', 1, L + ' k33 K276')
    c33 = h.get('cap33', (h['k33'][0] + ': ', h['k33'][1] + ': '))
    s = R(s, '>' + c33[0], '>' + c33[1], 1, L + ' k33 képaláírás')
    s = R(s, f'<h4>{h["c40"][0]}</h4>', f'<h4>{h["c40"][1]}</h4>', 1, L + ' c40 h4')
    s = R(s, k(h['c40'][0]) + '[]]', k(h['c40'][1]) + '[]]', 1, L + ' c40 K276')
    s = R(s, f"utan:'{h['c40'][0]}'", f"utan:'{h['c40'][1]}'", 1, L + ' c40 K273')
    for kk in ('c51', 'c52'):
        s = R(s, f'<h4>{h[kk][0]}</h4>', f'<h4>{h[kk][1]}</h4>', 1, L + ' ' + kk + ' h4')
        s = R(s, k(h[kk][0]) + '[]]', k(h[kk][1]) + '[]]', 1, L + ' ' + kk + ' K276')
    s = R(s, f"cim:'{h['c61'][0]}'", f"cim:'{h['c61'][1]}'", 1, L + ' c61 K273')
    s = R(s, k(h['c61'][0]) + '["6.1"]]', k(h['c61'][1]) + '["6.1"]]', 1, L + ' c61 K276')
    if h['c61'][0] in s: s = R(s, h['c61'][0], h['c61'][1], None, L + ' c61 hivatkozás')
    # Változások: a táblázat számot és címet kap
    s = R(s, h['tab'][0], h['tab'][1], 1, L + ' táblázat')
    # 3.3 alt szöveg
    s2 = re.sub(r'(054_abra2_konstellaciok\.png\\\\?" alt=\\\\?")[^"\\]*', lambda m: m.group(1) + h['k33'][1], s, count=1)
    if s2 == s: raise SystemExit('HIBA 3.3 alt')
    return s2

# ---- szakszavak: (régi, új, darab) nyelvenként ----
J = {
 'hu': [
  ("download>a ${IVAGG==='utca'?'utcák':IVAGG+' m-es cellák'} évenkénti", "download>${IVAGG==='utca'?'az utcák':'az '+IVAGG+' m-es cellák'} évenkénti", 1),
  ('Figyelem:</b> a független ellenőrzés szerint a szaknévsori rovatbesorolás kb. 22%-a hibás (rovathatár-csúszás); az arányok és típusok javítás alatt állnak.',
   'Figyelem:</b> a független ellenőrzés szerint a szaknévsori tételek kb. 22%-a hibás ágazatba került: a gépi szövegfelismerés egyes rovatcímek határát elcsúsztatta, így a tételek a szomszédos rovathoz kerültek (rovathatár-csúszás), vagy a besorolás a rovatnév szótöve alapján rossz ágazatot választott; az arányok és típusok javítás alatt állnak.', 1),
  ('soronként standardizálva, Ward-módszerrel csoportosítva', 'soronként közös skálára hozva (átlag 0, szórás 1; standardizálás), a legkisebb szóródásnövekedés elvével összevonva (Ward-módszer)', 1),
  ('Mennyire valódiak a típusok? Hierarchikus osztályozás (Ward-módszer) és újramintavételezéses próba:', 'Mennyire valódiak a típusok? Lépésenként összevonó osztályozás (hierarchikus osztályozás, Ward-módszer) és újramintavételezéses próba:', 1),
  ('A dendrogram függőleges tengelye a Ward-távolság (az összevonás költsége)', 'Az összevonási fa (dendrogram) függőleges tengelye azt mutatja, mennyivel nő a csoportokon belüli szóródás az összevonáskor (Ward-távolság)', 1),
  ('A bootstrap-Jaccard-index azt méri', 'A visszatérési arány (bootstrap-Jaccard-index) azt méri', 2),
  ('(Jaccard-index 0,62)', '(az újramintavételezések után visszatérő tagok aránya, Jaccard-index: 0,62)', 1),
  ('(korrigált Rand-index 0,65)', '(a két besorolás egyezése a véletlen egyezéshez mérve, korrigált Rand-index: 0,65)', 1),
  ('EOV-vetület.', 'Térképvetület: Egységes Országos Vetület (EOV).', 1),
  ('A Gi*-próba ezt kérdezi:', 'A forrópont-próba (Getis–Ord-féle Gi*) ezt kérdezi:', 1),
  ('A szokásos, normális eloszlást feltételező Gi*-próba', 'A forrópont-próba szokásos, haranggörbe alakú (normális) eloszlást feltételező változata', 1),
  ('mint a permutációs próba, mert az ágazati arányok eloszlása erősen ferde.', 'mint a véletlen összekeveréses (permutációs) próba, mert az ágazati arányok eloszlása erősen ferde: sok kis és kevés nagyon nagy érték van benne.', 1),
  ('a sötétvörös cellák p-értéke legfeljebb 0,001.', 'a sötétvörös cellákban legfeljebb 0,001 annak a valószínűsége, hogy a sűrűsödés a véletlen műve (p-érték).', 1),
  ('A szín a z-érték: a kisvállalkozások gyakorisága', 'A szín az eltérés erőssége szórásegységben (z-érték): a kisvállalkozások gyakorisága', 2),
  ('A panelcímben az LQ (telephelyi hányados) azt mutatja, hányszor', 'A panelcímben álló szám azt mutatja, hányszor', 1),
  ('mint a városban. Ki', 'mint a városban (telephelyi hányados). Ki', 1),
  ('A főkomponens-pontszám azt mutatja', 'A tengelyen elfoglalt hely (főkomponens-pontszám) azt mutatja', 1),
  ('a színhatárok az abszolút értékek 25., 50. és 80. percentilisénél vannak', 'a színhatárok ott vannak, ahol alattuk marad a pontszámok abszolút értékének negyede, fele, illetve négyötöde (25., 50. és 80. percentilis)', 1),
  ('az intervallumok 500 m-es cellákra blokkolt bootstrapból származnak', 'a 95%-os bizonytalansági sávokat úgy számoltuk, hogy a tételeket 500 m-es cellánként együtt újramintavételeztük (blokkolt bootstrap)', 1),
  ('vonal: 95%-os bootstrap-intervallum', 'vonal: 95%-os bizonytalansági sáv újramintavételezésből (bootstrap-intervallum)', 1),
  ('a 95%-os, 500 m-es cellákra blokkolt bootstrap-intervallum nem tartalmazza az 1-et', 'a 95%-os bizonytalansági sáv (500 m-es cellánként újramintavételezve) nem tartalmazza az 1-et', 1),
  ('<b>Forró pontok</b> (Getis–Ord Gi*, ugyanaz az eljárás, mint fent)', '<b>Forró pontok</b> (ugyanaz a forrópont-próba, mint fent)', 1),
  ('Mit árulnak el maguk az előfizetők a városrészek rangjáról? A cellákat az egészségügyi, jogi, pénzügyi és mérnöki–üzleti foglalkozású előfizetők aránya szerint ötödökbe soroltuk hat kötetben, és követtük, merre mozdultak két kötet között.',
   'Hogyan változott a városrészek sorrendje aszerint, hogy előfizetőik között mekkora az egészségügyi, jogi, pénzügyi és mérnöki–üzleti foglalkozásúak aránya? A cellákat e szerint az arány szerint ötödökbe soroltuk hat kötetben, és követtük, melyik ötödből melyikbe kerültek két kötet között.', 1),
  ('Változott-e a városrészek társadalmi rangja 1906 és 1950 között,', 'Változott-e 1906 és 1950 között a városrészek sorrendje az egészségügyi, jogi, pénzügyi és mérnöki foglalkozású előfizetők aránya szerint,', 1),
  ('<b>A cellák státuszrangjának mozgása korszakonként, 1906–1950</b>', '<b>A cellák elmozdulása az ötödök között korszakonként, 1906–1950</b>', 1),
  ('a rangot (ötödöket) a két kötetben egyaránt rangot kapó cellák között számoltuk', 'az ötödöket azok között a cellák között képeztük, amelyek mindkét kötetben elérték ezt a küszöböt', 1),
  ('A rang a telefon-előfizetők összetételét méri, nem a teljes lakosságét; a korai kötetekben kevés cella kap rangot,', 'Az ötödbe sorolás a telefon-előfizetők összetételét méri, nem a teljes lakosságét; a korai kötetekben kevés cella éri el a küszöböt,', 1),
  ('Az előfizetők sűrűsége szerinti rangban a felső ötöd 91%-a megmaradt.', 'Ha a cellákat az előfizetők sűrűsége szerint soroljuk ötödökbe, a felső ötöd 91%-a a helyén maradt.', 1),
  ('a két év ágazati összetételének Hellinger-távolsága (0 = azonos, 1 = semmi közös)', 'mennyire tér el a két év ágazati összetétele, 0 (azonos) és 1 (semmi közös) között (Hellinger-távolság)', 1),
 ],
 'en': [
  ("download>a ${IVAGG==='utca'?'streets':IVAGG+' m cells'} – sector entry counts by year", "download>sector entry counts by year for the ${IVAGG==='utca'?'streets':IVAGG+' m cells'}", 1),
  ('colour breaks are at the 25th, 50th and 80th percentiles of absolute values', 'colour breaks lie where a quarter, a half and four fifths of the absolute scores remain below (25th, 50th and 80th percentiles)', 1),
  ('<b>Figyelem:</b> according to the independent check, about 22% of the classified-directory heading assignments are wrong (heading-boundary shift); shares and types are being corrected.',
   '<b>Warning:</b> according to the independent check, about 22% of the classified-directory entries received a wrong sector: optical character recognition shifted the boundary of some headings, so that entries fell under the neighbouring heading (heading-boundary shift), or the classification chose a wrong sector from the stem of the heading name; shares and types are being corrected.', 1),
  ('standardised by row and grouped with Ward’s method', 'brought to a common scale by row (mean 0, standard deviation 1; standardisation) and merged by the rule of the smallest increase in within-group spread (Ward’s method)', 1),
  ('How real are the types? Hierarchical classification (Ward’s method) and resampling test:', 'How real are the types? Step-by-step merging classification (hierarchical classification, Ward’s method) and resampling test:', 1),
  ('The dendrogram’s vertical axis is the Ward distance (cost of merging)', 'The vertical axis of the merging tree (dendrogram) shows how much the within-group spread grows at each merge (Ward distance)', 1),
  ('The bootstrap Jaccard index measures', 'The return rate (bootstrap Jaccard index) measures', 2),
  ('(Jaccard index 0.62)', '(share of members that return after resampling, Jaccard index: 0.62)', 1),
  ('(adjusted Rand index 0.65)', '(agreement of the two classifications relative to chance agreement, adjusted Rand index: 0.65)', 1),
  ('EOV projection.', 'Map projection: Hungarian National Grid (EOV).', 1),
  ('The Gi* test asks:', 'The hot-spot test (Getis–Ord Gi*) asks:', 1),
  ('The usual Gi* test, which assumes a normal distribution,', 'The usual version of the hot-spot test, which assumes a bell-shaped (normal) distribution,', 1),
  ('as many as the permutation test, because the sector shares are strongly skewed.', 'as many as the random-shuffling (permutation) test, because the sector shares are strongly skewed: many small and a few very large values.', 1),
  ('dark red cells have p ≤ 0.001.', 'in dark red cells the probability that the concentration arose by chance is at most 0.001 (p-value).', 1),
  ('In the panel title the LQ (location quotient) shows how many times', 'The number in the panel title shows how many times', 1),
  ('than in the city. Selection', 'than in the city (location quotient). Selection', 1),
  ('The principal-component score shows', 'The position on the axis (principal-component score) shows', 1),
  ('(dot: estimate; line: 95% bootstrap interval)', '(dot: estimate; line: 95% uncertainty band from resampling, bootstrap interval)', 1),
  ('intervals come from a bootstrap blocked by 500 m cells', 'the 95% uncertainty bands were computed by resampling the entries together within 500 m cells (blocked bootstrap)', 1),
  ('Bold: the 95% bootstrap interval, blocked by 500 m cells, excludes 1', 'Bold: the 95% uncertainty band (resampled within 500 m cells) excludes 1', 1),
  ('<b>Hot spots</b> (Getis–Ord Gi*, same procedure as above)', '<b>Hot spots</b> (the same hot-spot test as above)', 1),
  ('What do the subscribers themselves reveal about the rank of neighbourhoods?', 'How did the order of neighbourhoods change by the share of health, legal, financial and engineering or business occupations among their subscribers?', 1),
  ('Did the social standing of Budapest’s neighbourhoods change between 1906 and 1950,', 'Did the order of Budapest’s neighbourhoods by the share of subscribers in health, law, finance and engineering change between 1906 and 1950,', 1),
  ('<b>Change in the status rank of cells by period, 1906–1950</b>', '<b>Movement of cells between the quintiles by period, 1906–1950</b>', 1),
  ('ranks (quintiles) were computed among the cells ranked in both volumes', 'the quintiles were formed among the cells that reached this threshold in both volumes', 1),
  ('The rank measures the composition of telephone subscribers, not of the whole population; in the early volumes few cells are ranked,', 'The quintile assignment measures the composition of telephone subscribers, not of the whole population; in the early volumes few cells reach the threshold,', 1),
  ('In the ranking by subscriber density, 91% of the top quintile stayed in place.', 'When the cells are sorted into quintiles by subscriber density, 91% of the top quintile stayed in place.', 1),
  ('the Hellinger distance between the sector compositions of the two years (0 = identical, 1 = nothing in common)', 'how far the sector compositions of the two years differ, from 0 (identical) to 1 (nothing in common) (Hellinger distance)', 1),
  ('`<h4>Leggyakoribb rovatok</h4>`', '`<h4>Most frequent headings</h4>`', 1),
 ],
 'de': [
  ("download>a ${IVAGG==='utca'?'Straßen':IVAGG+' m-Zellen'} – Eintragszahlen nach Branche und Jahr", "download>Eintragszahlen nach Branche und Jahr für die ${IVAGG==='utca'?'Straßen':IVAGG+'-m-Zellen'}", 1),
  ('EOV-Projektion.', 'Kartenprojektion: Ungarisches Landeskoordinatensystem (EOV).', 1),
  ('Der Hauptkomponentenwert zeigt', 'Die Lage auf der Achse (Hauptkomponentenwert) zeigt', 1),
  ('die Farbgrenzen liegen beim 25., 50. und 80. Perzentil der Absolutwerte', 'die Farbgrenzen liegen dort, wo ein Viertel, die Hälfte bzw. vier Fünftel der Absolutwerte darunter bleiben (25., 50. und 80. Perzentil)', 1),
  ('die Intervalle stammen aus einem nach 500-m-Zellen blockierten Bootstrap', 'die 95-%-Unsicherheitsbänder wurden berechnet, indem die Einträge innerhalb von 500-m-Zellen gemeinsam neu gezogen wurden (blockierter Bootstrap)', 1),
  ('Der Gi*-Test fragt:', 'Der Brennpunkt-Test (Getis–Ord Gi*) fragt:', 1),
  ('Der übliche Gi*-Test, der eine Normalverteilung annimmt,', 'Die übliche Fassung des Brennpunkt-Tests, die eine glockenförmige (Normal-)Verteilung annimmt,', 1),
  ('<b>Brennpunkte</b> (Getis–Ord Gi*, gleiches Verfahren wie oben)', '<b>Brennpunkte</b> (derselbe Brennpunkt-Test wie oben)', 1),
  ('Was verraten die Teilnehmer selbst über den Rang der Stadtviertel?', 'Wie veränderte sich die Reihenfolge der Stadtviertel nach dem Anteil der Berufe aus Gesundheitswesen, Recht, Finanzen und Ingenieur- oder Unternehmensdiensten unter ihren Teilnehmern?', 1),
  ('die Ränge (Quintile) wurden unter den in beiden Bänden eingestuften Zellen berechnet', 'die Quintile wurden unter den Zellen gebildet, die in beiden Bänden diese Schwelle erreichten', 1),
  ('<b>Figyelem:</b> nach der unabhängigen Prüfung sind etwa 22 % der Rubrikzuordnungen des Branchenverzeichnisses fehlerhaft (Verschiebung der Rubrikgrenzen);',
   '<b>Achtung:</b> nach der unabhängigen Prüfung erhielten etwa 22 % der Einträge des Branchenverzeichnisses eine falsche Branche: die maschinelle Texterkennung verschob bei einigen Rubriken die Grenze, sodass Einträge unter die benachbarte Rubrik gerieten (Verschiebung der Rubrikgrenzen), oder die Zuordnung wählte nach dem Wortstamm des Rubriknamens eine falsche Branche;', 1),
  ('zeilenweise standardisiert', 'zeilenweise auf eine gemeinsame Skala gebracht (Mittelwert 0, Standardabweichung 1; Standardisierung)', 1),
  ('Wie real sind die Typen? Hierarchische Klassifikation (Ward-Verfahren) und Resampling-Test:', 'Wie real sind die Typen? Schrittweise vereinigende Klassifikation (hierarchische Klassifikation, Ward-Verfahren) und Resampling-Test:', 1),
  ('Die senkrechte Achse des Dendrogramms ist die Ward-Distanz (Kosten der Vereinigung)', 'Die senkrechte Achse des Vereinigungsbaums (Dendrogramm) zeigt, wie stark die Streuung innerhalb der Gruppen bei jeder Vereinigung wächst (Ward-Distanz)', 1),
  ('Der Bootstrap-Jaccard-Index misst', 'Die Wiederkehrrate (Bootstrap-Jaccard-Index) misst', 2),
  ('(Jaccard-Index 0,62)', '(Anteil der Mitglieder, die nach dem Neuziehen wiederkehren, Jaccard-Index: 0,62)', 1),
  ('(bereinigter Rand-Index 0,65)', '(Übereinstimmung der beiden Einteilungen gemessen an der zufälligen Übereinstimmung, bereinigter Rand-Index: 0,65)', 1),
  ('Im Paneltitel zeigt der LQ (Standortquotient), wievielmal', 'Die Zahl im Paneltitel zeigt, wievielmal', 1),
  ('als in der Stadt. Auswahl', 'als in der Stadt (Standortquotient). Auswahl', 1),
  ('Die Farbe ist der z-Wert: Häufigkeit der Kleinbetriebe', 'Die Farbe ist die Stärke der Abweichung in Standardabweichungen (z-Wert): Häufigkeit der Kleinbetriebe', 2),
  ('(Punkt: Schätzung; Linie: 95-%-Bootstrap-Intervall)', '(Punkt: Schätzung; Linie: 95-%-Unsicherheitsband aus Neuziehen, Bootstrap-Intervall)', 1),
  ('Permutationstest, weil die Branchenanteile stark schief verteilt sind.', 'Test mit zufälligem Vermischen (Permutationstest), weil die Branchenanteile stark schief verteilt sind: viele kleine und wenige sehr große Werte.', 1),
  ('dunkelrote Zellen haben p ≤ 0,001.', 'in dunkelroten Zellen ist die Wahrscheinlichkeit, dass die Verdichtung zufällig entstand, höchstens 0,001 (p-Wert).', 1),
  ('Hat sich der soziale Rang der Budapester Viertel zwischen 1906 und 1950 verändert,', 'Hat sich die Reihenfolge der Budapester Viertel nach dem Anteil der Teilnehmer aus Gesundheitswesen, Recht, Finanzen und Ingenieurwesen zwischen 1906 und 1950 verändert,', 1),
  ('<b>Veränderung des Statusrangs der Zellen nach Zeitraum, 1906–1950</b>', '<b>Bewegung der Zellen zwischen den Quintilen nach Zeitraum, 1906–1950</b>', 1),
  ('Der Rang misst die Zusammensetzung der Telefonteilnehmer, nicht der gesamten Bevölkerung; in den frühen Bänden werden nur wenige Zellen eingestuft,', 'Die Einstufung in Quintile misst die Zusammensetzung der Telefonteilnehmer, nicht der gesamten Bevölkerung; in den frühen Bänden erreichen nur wenige Zellen die Schwelle,', 1),
  ('In der Rangfolge nach Teilnehmerdichte blieben 91 % des obersten Quintils an ihrem Platz.', 'Werden die Zellen nach der Teilnehmerdichte in Quintile eingeteilt, blieben 91 % des obersten Quintils an ihrem Platz.', 1),
  ('die Hellinger-Distanz zwischen den Branchenzusammensetzungen der beiden Jahre (0 = identisch, 1 = nichts gemeinsam', 'wie stark die Branchenzusammensetzungen der beiden Jahre voneinander abweichen, von 0 (identisch) bis 1 (nichts gemeinsam; Hellinger-Distanz', 1),
  ('`<h4>Leggyakoribb rovatok</h4>`', '`<h4>Häufigste Rubriken</h4>`', 1),
 ],
 'fr': [
  ("download>a ${IVAGG==='utca'?'rues':IVAGG+' m – cellules'} – effectifs sectoriels par année", "download>effectifs sectoriels par année des ${IVAGG==='utca'?'rues':'cellules de '+IVAGG+' m'}", 1),
  ('Projection EOV.', 'Projection cartographique : système national hongrois (EOV).', 1),
  ('Le score en composante principale indique', 'La position sur l’axe (score en composante principale) indique', 1),
  ('les seuils de couleur sont aux 25e, 50e et 80e centiles des valeurs absolues', 'les seuils de couleur se situent là où un quart, la moitié et les quatre cinquièmes des valeurs absolues restent en dessous (25e, 50e et 80e centiles)', 1),
  ('les intervalles proviennent d’un bootstrap par blocs de cellules de 500 m', 'les bandes d’incertitude à 95 % ont été calculées en rééchantillonnant les entrées ensemble par cellules de 500 m (bootstrap par blocs)', 1),
  ('Gras : l’intervalle bootstrap à 95 %, bloqué par cellules de 500 m, exclut 1', 'Gras : la bande d’incertitude à 95 % (rééchantillonnée par cellules de 500 m) exclut 1', 1),
  ('Le test Gi* usuel, qui suppose une distribution normale,', 'La version usuelle du test des points chauds, qui suppose une distribution en cloche (normale),', 1),
  ('fois plus que le test par permutation, car les parts sectorielles ont une distribution très asymétrique.', 'fois plus que le test par mélange aléatoire (permutation), car les parts sectorielles ont une distribution très asymétrique : beaucoup de petites et quelques très grandes valeurs.', 1),
  ('les cellules rouge foncé ont p ≤ 0,001.', 'dans les cellules rouge foncé, la probabilité que la concentration soit due au hasard est d’au plus 0,001 (valeur p).', 1),
  ('<b>Points chauds</b> (Getis–Ord Gi*, même procédure que ci-dessus)', '<b>Points chauds</b> (le même test des points chauds que ci-dessus)', 1),
  ('Que disent les abonnés eux-mêmes du rang des quartiers ?', 'Comment l’ordre des quartiers a-t-il changé selon la part des professions de la santé, du droit, de la finance et de l’ingénierie ou des services aux entreprises parmi leurs abonnés ?', 1),
  ('les rangs (quintiles) ont été calculés parmi les cellules classées dans les deux volumes', 'les quintiles ont été formés parmi les cellules qui atteignaient ce seuil dans les deux volumes', 1),
  ('L’indice de Jaccard par bootstrap mesure', 'Le taux de retour (indice de Jaccard par bootstrap) mesure', None),
  ('<b>Figyelem:</b> selon le contrôle indépendant, environ 22 % des affectations de rubriques de l’annuaire professionnel sont erronées (décalage de limites de rubrique) ;',
   '<b>Attention :</b> selon le contrôle indépendant, environ 22 % des entrées de l’annuaire professionnel ont reçu un mauvais secteur : la reconnaissance optique des caractères a décalé la limite de certaines rubriques, de sorte que des entrées sont passées sous la rubrique voisine (décalage de limites de rubrique), ou le classement a choisi un mauvais secteur d’après la racine du nom de la rubrique ;', 1),
  ('standardisé par ligne et regroupé par la méthode de Ward', 'ramené par ligne à une échelle commune (moyenne 0, écart-type 1 ; standardisation) et regroupé selon le principe du plus faible accroissement de la dispersion interne (méthode de Ward)', 1),
  ('Les types sont-ils réels ? Classification hiérarchique (méthode de Ward) et test de rééchantillonnage :', 'Les types sont-ils réels ? Classification par regroupements successifs (classification hiérarchique, méthode de Ward) et test de rééchantillonnage :', 1),
  ('L’axe vertical du dendrogramme est la distance de Ward (coût de fusion)', 'L’axe vertical de l’arbre de regroupement (dendrogramme) indique de combien la dispersion interne des groupes augmente à chaque fusion (distance de Ward)', 1),
  ('(indice de Jaccard 0,62)', '(part des membres qui reviennent après rééchantillonnage, indice de Jaccard : 0,62)', 1),
  ('(indice de Rand ajusté 0,65)', '(accord des deux classements rapporté à l’accord dû au hasard, indice de Rand ajusté : 0,65)', 1),
  ('Dans le titre du panneau, le QL (quotient de localisation) indique combien de fois', 'Le nombre dans le titre du panneau indique combien de fois', 1),
  ('que dans la ville. ', 'que dans la ville (quotient de localisation). ', 1),
  ('La couleur est le score z : fréquence des petites entreprises', 'La couleur est l’intensité de l’écart en écarts-types (score z) : fréquence des petites entreprises', 2),
  ('(point : estimation ; trait : intervalle bootstrap à 95 %)', '(point : estimation ; trait : bande d’incertitude à 95 % par rééchantillonnage, intervalle bootstrap)', 1),
  ('Le test Gi* pose la question :', 'Le test des points chauds (Gi* de Getis–Ord) pose la question :', 1),
  ('Le rang social des quartiers de Budapest a-t-il changé entre 1906 et 1950,', 'L’ordre des quartiers de Budapest selon la part des abonnés de la santé, du droit, de la finance et de l’ingénierie a-t-il changé entre 1906 et 1950,', 1),
  ('<b>Évolution du rang de statut des cellules par période, 1906–1950</b>', '<b>Déplacement des cellules entre les quintiles par période, 1906–1950</b>', 1),
  ('Le rang mesure la composition des abonnés au téléphone, non celle de toute la population ; dans les premiers volumes, peu de cellules sont classées,', 'Le classement en quintiles mesure la composition des abonnés au téléphone, non celle de toute la population ; dans les premiers volumes, peu de cellules atteignent le seuil,', 1),
  ('Dans le classement selon la densité d’abonnés, 91 % du quintile supérieur sont restés en place.', 'Si l’on classe les cellules en quintiles selon la densité d’abonnés, 91 % du quintile supérieur sont restés en place.', 1),
  ('distance de Hellinger entre les compositions sectorielles des deux années (0 = identiques, 1 = rien en commun)', 'écart entre les compositions sectorielles des deux années, de 0 (identiques) à 1 (rien en commun) (distance de Hellinger)', 1),
  ('`<h4>Leggyakoribb rovatok</h4>`', '`<h4>Rubriques les plus fréquentes</h4>`', 1),
 ],
}

# ---- ábraszám mindig az alcímen (Ipar fülek), táblázatcím-stílus ----
JS_OLD = "const host=(ims.length===1&&pv===sec.h)?sec.h:"
JS_NEW = "const host=(ims.length===1&&(pv===sec.h||VIEW==='ipartopografia'))?sec.h:"
CSS_OLD = "#res [data-edabra]::before{content:attr(data-edabra) \"\\00a0\";font-weight:700}"
CSS_NEW = CSS_OLD + "\n#res [data-edtab]::before{content:attr(data-edtab) \"\\00a0\";font-weight:700}\n#res p.tabcim280{margin:10px 0 4px}"

for L, f in [('hu', 'index.html'), ('en', 'en/index.html'), ('de', 'de/index.html'), ('fr', 'fr/index.html')]:
    p = os.path.join(D, f); s = open(p, encoding='utf-8').read(); n0 = len(s)
    s = szerkezet(s, H[L], L)
    for old, new, n in J[L]:
        s = R(s, old, new, n, L + ' szakszó')
    # 1.2 képaláírás: a rövidítés helyett a kiírt szakszó (csak ebben a képaláírásban)
    i = s.index('037_abra2_telephelyi_hanyados.png'); a = s.index('<p class="abraal">', i); b = s.index('</p>', a)
    cap = s[a:b]; cap2 = cap.replace(' (LQ)', '').replace(' (QL)', '')
    if cap2 == cap: raise SystemExit('HIBA 1.2 LQ ' + L)
    s = s[:a] + cap2 + s[b:]; NAPLO.append((L + ' 1.2 LQ', 1, 'képaláírás'))
    s = R(s, JS_OLD, JS_NEW, 1, L + ' ábraszám-hely')
    s = R(s, CSS_OLD, CSS_NEW, 1, L + ' css')
    m = re.search(r'const K276=(\{.*?\});\n', s); json.loads(m.group(1))   # érvényes-e még
    open(p, 'w', encoding='utf-8').write(s)
    print(L, 'kész', n0, '->', len(s))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fix280a_naplo.txt'), 'w', encoding='utf-8').write('\n'.join(f'{a}\t{b}\t{c}' for a, b, c in NAPLO))
print('cserék:', len(NAPLO))
