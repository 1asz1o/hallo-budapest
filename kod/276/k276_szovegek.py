# -*- coding: utf-8 -*-
"""276 – új közérthető szövegek: fülbevezetők (Kérdés / Forrás / Módszer / Eredmény / Kapcsolódó fülek)
és fejezetvezetők, négy nyelven. Új szám nincs: minden állítás a lap meglévő szakaszaiból való
(a forrásokat a 276_parbeszed.md sorolja fel szakaszonként)."""

CIMKE = {
    'hu': dict(cim='Röviden', q='Kérdés.', f='Forrás.', m='Módszer.', e='Eredmény.', k='Kapcsolódó fülek:',
               fo='Ebben az idősíkban'),
    'en': dict(cim='In brief', q='Question.', f='Sources.', m='Method.', e='Result.', k='Related tabs:',
               fo='In this time layer'),
    'de': dict(cim='Kurz gefasst', q='Frage.', f='Quellen.', m='Methode.', e='Ergebnis.', k='Verwandte Reiter:',
               fo='In dieser Zeitschicht'),
    'fr': dict(cim='En bref', q='Question.', f='Sources.', m='Méthode.', e='Résultat.', k='Onglets liés :',
               fo='Dans cette couche temporelle'),
}

# fülnevek a hivatkozásokhoz
FUL = {
    'hu': dict(haz='Háztulajdon', iv='Ingatlantulajdon → Változások', cegh='Céghálók', ipar='Ipartopográfia',
               cv='Cégek → Változások', bun='Vádlottak térképe', varos='Térkép és kereső'),
    'en': dict(haz='House ownership', iv='Property ownership → Changes', cegh='Company networks',
               ipar='Industrial topography', cv='Firms → Changes', bun='Map of defendants', varos='Map and search'),
    'de': dict(haz='Hausbesitz', iv='Immobilienbesitz → Veränderungen', cegh='Firmennetzwerke',
               ipar='Industrietopographie', cv='Firmen → Veränderungen', bun='Karte der Angeklagten',
               varos='Karte und Suche'),
    'fr': dict(haz='Propriété immobilière', iv='Propriété immobilière → Évolutions', cegh='Réseaux d’entreprises',
               ipar='Topographie industrielle', cv='Entreprises → Évolutions', bun='Carte des accusés',
               varos='Carte et recherche'),
}


def a(h, t):
    return f'<a href="#{h}">{t}</a>'


def BEV(l):
    F = FUL[l]
    return {
        # ---------------- Háztulajdon ----------------
        'haztulajdon': {
            'hu': dict(
                q='Kik birtokolták Budapest házait 1926 és 1942 között, mennyit hoztak a házak, és kik laktak bennük?',
                f='Öt ház- és tulajdonosjegyzék (1926, 1931, 1933, 1938, 1942); a legrészletesebb az 1933-as címtár (tulajdonos, emeletszám, bérjövedelem). A lakókat a telefonkönyvek személyes előfizetői képviselik.',
                m='Minden ház a saját címe szerint kerül a térképre, a térkép pedig cellákba vagy utcákba összesít (legalább 5 ingatlan), így egyes tulajdonos nem azonosítható. Hogy egy minta több-e a véletlennél, azt sokszor véletlenszerűen összekevert adatokkal való összevetés dönti el.',
                e='A házvagyon szétaprózott volt: a házak többsége magánszemélyeké, gyakran több tulajdonosé, és néhány ingatlancég sem uralta. A lakók összetételét a ház ára rétegezte, nem a tulajdonosa; a belső pesti kerületek lakói a külső kerületekben is birtokoltak házat.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (ugyanazok a házak időben) · {a("cegek", F["cegh"])} (a cégek házai) · {a("varos", F["varos"])} (a telefonkönyvek)'),
            'en': dict(
                q='Who owned the houses of Budapest between 1926 and 1942, what did the houses yield, and who lived in them?',
                f='Five house and owner registers (1926, 1931, 1933, 1938, 1942); the most detailed is the 1933 directory (owner, number of storeys, rental income). Residents are represented by the personal subscribers of the telephone directories.',
                m='Each house is mapped at its own address, and the map aggregates into cells or streets (at least 5 properties), so no individual owner can be identified. Whether a pattern is more than chance is decided by comparing it with many randomly shuffled versions of the data.',
                e='House property was fragmented: most houses belonged to private persons, often to several owners, and no handful of property companies dominated. The make-up of the residents was stratified by the price of the house, not by its owner; residents of the inner Pest districts also owned houses in the outer districts.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (the same houses over time) · {a("cegek", F["cegh"])} (the houses of firms) · {a("varos", F["varos"])} (the telephone directories)'),
            'de': dict(
                q='Wem gehörten die Häuser Budapests zwischen 1926 und 1942, was warfen sie ab, und wer wohnte darin?',
                f='Fünf Haus- und Eigentümerverzeichnisse (1926, 1931, 1933, 1938, 1942); am ausführlichsten ist das Verzeichnis von 1933 (Eigentümer, Geschosszahl, Mieteinnahmen). Die Bewohner werden durch die privaten Teilnehmer der Telefonbücher vertreten.',
                m='Jedes Haus wird an seiner eigenen Adresse kartiert, und die Karte fasst in Zellen oder Straßen zusammen (mindestens 5 Immobilien), sodass kein einzelner Eigentümer erkennbar ist. Ob ein Muster mehr als Zufall ist, entscheidet der Vergleich mit vielen zufällig durchmischten Fassungen der Daten.',
                e='Der Hausbesitz war zersplittert: Die meisten Häuser gehörten Privatpersonen, oft mehreren Eigentümern, und keine Handvoll Immobilienfirmen beherrschte ihn. Die Zusammensetzung der Bewohner schichtete sich nach dem Preis des Hauses, nicht nach seinem Eigentümer; Bewohner der inneren Pester Bezirke besaßen auch Häuser in den äußeren Bezirken.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (dieselben Häuser im Zeitverlauf) · {a("cegek", F["cegh"])} (die Häuser der Firmen) · {a("varos", F["varos"])} (die Telefonbücher)'),
            'fr': dict(
                q='Qui possédait les immeubles de Budapest entre 1926 et 1942, que rapportaient-ils et qui y habitait ?',
                f='Cinq registres d’immeubles et de propriétaires (1926, 1931, 1933, 1938, 1942) ; le plus détaillé est l’annuaire de 1933 (propriétaire, nombre d’étages, revenu locatif). Les habitants sont représentés par les abonnés particuliers des annuaires téléphoniques.',
                m='Chaque immeuble est placé à sa propre adresse, et la carte agrège par cellules ou par rues (au moins 5 biens), si bien qu’aucun propriétaire ne peut être identifié. Pour savoir si un motif dépasse le hasard, on le compare à de nombreuses versions des données mélangées au hasard.',
                e='La propriété immobilière était morcelée : la plupart des immeubles appartenaient à des particuliers, souvent à plusieurs propriétaires, et aucune poignée de sociétés immobilières ne la dominait. La composition des habitants se stratifiait selon le prix de l’immeuble, non selon son propriétaire ; les habitants des arrondissements centraux de Pest possédaient aussi des immeubles dans les arrondissements extérieurs.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (les mêmes immeubles dans le temps) · {a("cegek", F["cegh"])} (les immeubles des entreprises) · {a("varos", F["varos"])} (les annuaires téléphoniques)'),
        }[l],
        # ---------------- Ingatlantulajdon → Változások ----------------
        'ingatlan-valtozasok': {
            'hu': dict(
                q='Hogyan változott 1926 és 1942 között a házak tulajdonosa, rangja és lakóik összetétele?',
                f='Ugyanazok a házak a négy ingatlanjegyzékben (1926, 1931, 1933, 1942); az 1938-as háztulajdonosi címtár a váltások időzítéséhez; a lakók az 1929-es és az 1936-os telefonkönyvből.',
                m='Két kötetben akkor tekintünk egy házat azonosnak, ha helyrajzi száma és házszáma is egyezik (1926-ban Pesten a teljes cím), és egy házhoz egyetlen tétel tartozik; a kétes kapcsolatokat elhagyjuk. A változást csak az így összekötött házakon mérjük, cellánként legalább 5 házból.',
                e='A gazdacsere a válság éveiben volt a legélénkebb, utána lelassult; a házak bérjövedelem-rangsora, a lakók rétegződése és a tőkeáramlás iránya 1929 és 1942 között alig változott.',
                k=f'{a("haztulajdon", F["haz"])} (az egyes kötetek állapota) · {a("cegek", F["cegh"])} (cégek és képviselőik)'),
            'en': dict(
                q='How did the owners of the houses, their rank and the make-up of their residents change between 1926 and 1942?',
                f='The same houses in the four property registers (1926, 1931, 1933, 1942); the 1938 directory of house owners for dating the changes; the residents from the 1929 and 1936 telephone directories.',
                m='A house counts as the same in two volumes if both its plot number and its house number match (in Pest in 1926, the full address), and only one entry belongs to it; doubtful links are dropped. Change is measured only on houses linked in this way, from at least 5 houses per cell.',
                e='Owner turnover was liveliest in the years of the slump and slowed down afterwards; the rental-income ranking of the houses, the stratification of their residents and the direction of capital flows hardly changed between 1929 and 1942.',
                k=f'{a("haztulajdon", F["haz"])} (the state in each volume) · {a("cegek", F["cegh"])} (firms and their representatives)'),
            'de': dict(
                q='Wie veränderten sich zwischen 1926 und 1942 die Eigentümer der Häuser, ihr Rang und die Zusammensetzung ihrer Bewohner?',
                f='Dieselben Häuser in den vier Immobilienverzeichnissen (1926, 1931, 1933, 1942); das Hauseigentümerverzeichnis von 1938 zur Datierung der Wechsel; die Bewohner aus den Telefonbüchern von 1929 und 1936.',
                m='Ein Haus gilt in zwei Bänden als dasselbe, wenn Grundstücksnummer und Hausnummer übereinstimmen (1926 in Pest die volle Adresse) und ihm nur ein einziger Eintrag zugeordnet ist; zweifelhafte Verknüpfungen entfallen. Veränderungen werden nur an so verknüpften Häusern gemessen, mit mindestens 5 Häusern je Zelle.',
                e='Der Eigentümerwechsel war in den Krisenjahren am lebhaftesten und verlangsamte sich danach; die Rangfolge der Häuser nach Mieteinnahmen, die Schichtung ihrer Bewohner und die Richtung der Kapitalströme änderten sich zwischen 1929 und 1942 kaum.',
                k=f'{a("haztulajdon", F["haz"])} (der Stand in den einzelnen Bänden) · {a("cegek", F["cegh"])} (Firmen und ihre Vertreter)'),
            'fr': dict(
                q='Comment les propriétaires des immeubles, leur rang et la composition de leurs habitants ont-ils évolué entre 1926 et 1942 ?',
                f='Les mêmes immeubles dans les quatre registres immobiliers (1926, 1931, 1933, 1942) ; l’annuaire des propriétaires de 1938 pour dater les changements ; les habitants d’après les annuaires téléphoniques de 1929 et 1936.',
                m='Un immeuble est tenu pour le même dans deux volumes si son numéro cadastral et son numéro de rue concordent (à Pest en 1926, l’adresse complète) et qu’une seule entrée lui correspond ; les liens douteux sont écartés. Le changement n’est mesuré que sur les immeubles ainsi reliés, à partir d’au moins 5 immeubles par cellule.',
                e='Les changements de propriétaire furent les plus nombreux pendant les années de crise, puis ralentirent ; le classement des immeubles par revenu locatif, la stratification de leurs habitants et le sens des flux de capitaux ont à peine changé entre 1929 et 1942.',
                k=f'{a("haztulajdon", F["haz"])} (l’état dans chaque volume) · {a("cegek", F["cegh"])} (les entreprises et leurs représentants)'),
        }[l],
        # ---------------- Céghálók ----------------
        'cegek': {
            'hu': dict(
                q='Hogyan kapcsolódtak egymáshoz a budapesti cégek, cégjegyzőik és házaik, és hogyan alakult ez a háló 1920 és 1950 között?',
                f='A BFL közjegyzői cégjegyzési okiratai (1920–1944, 22 295 okirat), az 1929-es és az 1936-os telefonkönyv, az ingatlanjegyzékek; a folytonossághoz a háború utáni telefonkönyvek (1945–1950).',
                m='Két cég akkor kapcsolódik, ha közös cégjegyzőjük van. Hogy a háló alakja vagy földrajza több-e a véletlennél, azt véletlen párosításokkal vetjük össze. Személy neve csak akkor jelenik meg, ha a telefonkönyvben biztosan azonosítható; a többi szereplő névtelen.',
                e='A háló sok kis, cégtípusonként szerveződő csoportra esik, városi mag nélkül. A cég, a vezetője és a háza többnyire egymás közelében volt, a cégek összefonódása viszont nem követte a távolságot; 1938 után sok új jegyző lépett be egyszerre több cégnél.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (cégek háztulajdona időben) · {a("ipartopografia", F["ipar"])} (kisvállalkozások a nagyüzemek körül) · {a("cegek-valtozasok", F["cv"])} (a közjegyzői okiratok évente) · {a("bunos-varos", F["bun"])} (a cégelit a bíróság előtt, 1945–1949)'),
            'en': dict(
                q='How were the firms of Budapest, their signatories and their houses connected, and how did this network develop between 1920 and 1950?',
                f='The notarial company-signature deeds of the Budapest City Archives (1920–1944, 22,295 deeds), the 1929 and 1936 telephone directories, the property registers; for continuity, the post-war telephone directories (1945–1950).',
                m='Two firms are linked if they share a signatory. Whether the shape or the geography of the network is more than chance is tested against random pairings. A person’s name appears only if he or she can be identified with certainty in the telephone directory; all other actors remain anonymous.',
                e='The network falls into many small groups organised by type of firm, with no city-wide core. A firm, its manager and its house were mostly close to one another, but the interlocking of firms did not follow distance; after 1938 many new signatories joined several firms at once.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (firms’ house ownership over time) · {a("ipartopografia", F["ipar"])} (small businesses around large plants) · {a("cegek-valtozasok", F["cv"])} (the notarial deeds year by year) · {a("bunos-varos", F["bun"])} (the business elite in court, 1945–1949)'),
            'de': dict(
                q='Wie waren die Budapester Firmen, ihre Zeichnungsberechtigten und ihre Häuser miteinander verbunden, und wie entwickelte sich dieses Netz zwischen 1920 und 1950?',
                f='Die notariellen Firmenzeichnungsurkunden des Budapester Stadtarchivs (1920–1944, 22 295 Urkunden), die Telefonbücher von 1929 und 1936, die Immobilienverzeichnisse; für die Kontinuität die Telefonbücher der Nachkriegszeit (1945–1950).',
                m='Zwei Firmen sind verbunden, wenn sie einen gemeinsamen Zeichnungsberechtigten haben. Ob Form oder Geographie des Netzes mehr als Zufall sind, wird mit zufälligen Paarungen geprüft. Der Name einer Person erscheint nur, wenn sie im Telefonbuch sicher identifiziert ist; alle anderen bleiben anonym.',
                e='Das Netz zerfällt in viele kleine, nach Firmentyp gegliederte Gruppen ohne städtischen Kern. Firma, Leiter und Haus lagen meist nahe beieinander, die Verflechtung der Firmen folgte jedoch nicht der Entfernung; nach 1938 traten viele neue Zeichnungsberechtigte zugleich in mehrere Firmen ein.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (Hausbesitz der Firmen im Zeitverlauf) · {a("ipartopografia", F["ipar"])} (Kleinbetriebe um Großbetriebe) · {a("cegek-valtozasok", F["cv"])} (die Notariatsurkunden nach Jahren) · {a("bunos-varos", F["bun"])} (die Firmenelite vor Gericht, 1945–1949)'),
            'fr': dict(
                q='Comment les entreprises de Budapest, leurs signataires et leurs immeubles étaient-ils reliés, et comment ce réseau a-t-il évolué entre 1920 et 1950 ?',
                f='Les actes notariés de signature d’entreprise des Archives de la ville de Budapest (1920–1944, 22 295 actes), les annuaires téléphoniques de 1929 et 1936, les registres immobiliers ; pour la continuité, les annuaires d’après-guerre (1945–1950).',
                m='Deux entreprises sont reliées si elles ont un signataire commun. On vérifie par des appariements aléatoires si la forme ou la géographie du réseau dépasse le hasard. Le nom d’une personne n’apparaît que si elle est identifiée avec certitude dans l’annuaire ; tous les autres acteurs restent anonymes.',
                e='Le réseau se divise en nombreux petits groupes organisés par type d’entreprise, sans noyau à l’échelle de la ville. L’entreprise, son dirigeant et son immeuble étaient le plus souvent proches, mais l’imbrication des entreprises ne suivait pas la distance ; après 1938, beaucoup de nouveaux signataires entrèrent à la fois dans plusieurs entreprises.',
                k=f'{a("ingatlan-valtozasok", F["iv"])} (la propriété immobilière des entreprises dans le temps) · {a("ipartopografia", F["ipar"])} (petites entreprises autour des grandes usines) · {a("cegek-valtozasok", F["cv"])} (les actes notariés année par année) · {a("bunos-varos", F["bun"])} (l’élite des affaires devant les tribunaux, 1945–1949)'),
        }[l],
    }


# fejezetcímek és -vezetők (fülenként, a fejezet sorszáma szerint)
FEJ = {
    'haztulajdon': {
        'hu': [
            ('Tulajdonosok', 'Kik voltak a házak gazdái? A jegyzékek tulajdonosmezőjét típusokra (magánszemély, házaspár, tulajdonostársak, cég, közület) és megnevezett személyekre bontjuk, a háztulajdonosok foglalkozását pedig a telefonkönyvből vesszük. A magánházak mintegy felének egynél több gazdája volt, a cégtulajdon pedig a Lipótvárosban sűrűsödött.'),
            ('A házak értéke és jellege', 'Mennyit hozott egy ház, és milyen volt a környéke? Az érték közelítője az 1933-as címtár évi bérjövedelme; a forró pont-próba azt mutatja, hol tömörülnek a magas vagy az alacsony értékek erősebben, mint véletlenül várható. A drága bérházak a belső pesti kerületekben, a családi házak és villák Budán álltak; 1942-ben a lift és a központi fűtés is a Lipótvárosban és a Belvárosban sűrűsödött.'),
            ('Lakók', 'Kik laktak a drága és az olcsó házakban? A telefonkönyv személyes előfizetőit házszám szerint a házakhoz kötöttük, és a kerületen belüli véletlen elhelyezéshez mértük, mely foglalkozások gyakoribbak egy-egy bérötödben vagy tulajdonostípusnál. A rétegződést a ház bérjövedelme hordozza: az orvosok és a jogászok a drága, a fuvarozók és a fa- és fémipari előfizetők az olcsó házakban voltak felülreprezentálva, a tulajdonos típusa alig számított.'),
            ('Tőke', 'Hol laktak azok, akik máshol birtokoltak házat? A nem helyben lakó magántulajdonosok lakóhelyét a telefonkönyvből kerülethez rendeltük, az áramlást pedig ingatlanszám és bérjövedelem szerint összegeztük. A Terézváros (VI.) és a II. kerület lakói többet birtokoltak máshol, mint mások náluk; a VII., VIII. és V. kerület házainak bérjövedelme nagyrészt máshol lakókhoz folyt, a máshol lakók villái pedig 96%-ban az I. és II. kerületben álltak.'),
            ('A telefonkönyvekből', 'Mit árul el maga a telefonkönyv? Két kérdést teszünk fel neki: kik hiányoznak belőle a lakásjegyzékhez képest, és hová költöztek nyáron az előfizetők a kötetek nyári és téli címei szerint. Telefonja csak keveseknek volt, a nyári címek pedig túlnyomórészt a budai hegyvidékre mutatnak.'),
        ],
        'en': [
            ('Owners', 'Who were the owners of the houses? We split the owner field of the registers into types (private person, married couple, co-owners, firm, public body) and named persons, and take the owners’ occupations from the telephone directory. About half of the private houses had more than one owner, and company ownership was concentrated in Lipótváros.'),
            ('Value and character of the houses', 'What did a house yield, and what were its surroundings like? Value is approximated by the annual rental income in the 1933 directory; the hot-spot test shows where high or low values cluster more strongly than chance would lead us to expect. Expensive apartment houses stood in the inner Pest districts, family houses and villas in Buda; in 1942 lifts and central heating were also concentrated in Lipótváros and the Inner City.'),
            ('Residents', 'Who lived in the expensive and in the cheap houses? We linked the personal subscribers of the telephone directory to the houses by house number and compared with a random placement within the district which occupations were more frequent in a given rent fifth or owner type. Stratification is carried by the rental income of the house: doctors and lawyers were over-represented in expensive houses, carters and wood- and metal-working subscribers in cheap ones, while the owner type hardly mattered.'),
            ('Capital', 'Where did those who owned houses elsewhere live? We assigned the residence of private owners not living in their own house to a district using the telephone directory and summed the flows by number of properties and by rental income. Residents of Terézváros (VI) and District II owned more elsewhere than others owned with them; the rental income of houses in Districts VII, VIII and V went largely to owners living elsewhere, and 96% of the villas of owners living elsewhere stood in Districts I and II.'),
            ('From the telephone directories', 'What does the telephone directory itself tell us? We ask it two questions: who is missing from it compared with the address directory, and where subscribers moved in summer according to the summer and winter addresses in the volumes. Few people had a telephone, and the summer addresses point overwhelmingly to the Buda hills.'),
        ],
        'de': [
            ('Eigentümer', 'Wem gehörten die Häuser? Wir zerlegen das Eigentümerfeld der Verzeichnisse in Typen (Privatperson, Ehepaar, Miteigentümer, Firma, öffentliche Körperschaft) und namentlich genannte Personen und entnehmen die Berufe der Hauseigentümer dem Telefonbuch. Etwa die Hälfte der Privathäuser hatte mehr als einen Eigentümer, und Firmenbesitz ballte sich in der Leopoldstadt (Lipótváros).'),
            ('Wert und Art der Häuser', 'Was warf ein Haus ab, und wie war seine Umgebung? Näherungswert ist der jährliche Mietertrag im Verzeichnis von 1933; der Hotspot-Test zeigt, wo sich hohe oder niedrige Werte stärker ballen, als zufällig zu erwarten wäre. Teure Mietshäuser standen in den inneren Pester Bezirken, Einfamilienhäuser und Villen in Buda; 1942 ballten sich auch Aufzug und Zentralheizung in der Leopoldstadt und der Innenstadt.'),
            ('Bewohner', 'Wer wohnte in den teuren und wer in den billigen Häusern? Wir haben die privaten Telefonteilnehmer über die Hausnummer den Häusern zugeordnet und mit einer zufälligen Verteilung innerhalb des Bezirks verglichen, welche Berufe in einem Mietfünftel oder bei einem Eigentümertyp häufiger sind. Die Schichtung trägt der Mietertrag des Hauses: Ärzte und Juristen waren in teuren, Fuhrleute sowie Holz- und Metallgewerbe in billigen Häusern überrepräsentiert, der Eigentümertyp spielte kaum eine Rolle.'),
            ('Kapital', 'Wo wohnten jene, die anderswo ein Haus besaßen? Den Wohnort der nicht im eigenen Haus wohnenden Privateigentümer haben wir über das Telefonbuch einem Bezirk zugeordnet und die Ströme nach Zahl der Immobilien und nach Mietertrag summiert. Wer in der Theresienstadt (VI.) oder im II. Bezirk wohnte, besaß mehr anderswo, als andere dort besaßen; der Mietertrag der Häuser im VII., VIII. und V. Bezirk floss großenteils an anderswo Wohnende, und 96 % der Villen anderswo wohnender Eigentümer standen im I. und II. Bezirk.'),
            ('Aus den Telefonbüchern', 'Was verrät das Telefonbuch selbst? Wir stellen ihm zwei Fragen: Wer fehlt darin im Vergleich zum Adressbuch, und wohin zogen die Teilnehmer im Sommer, nach den Sommer- und Winteradressen der Bände? Nur wenige hatten ein Telefon, und die Sommeradressen weisen ganz überwiegend in die Budaer Berge.'),
        ],
        'fr': [
            ('Propriétaires', 'Qui étaient les propriétaires des immeubles ? Nous décomposons le champ « propriétaire » des registres en types (particulier, couple marié, copropriétaires, entreprise, collectivité) et en personnes nommées, et prenons la profession des propriétaires dans l’annuaire téléphonique. Environ la moitié des immeubles privés avaient plus d’un propriétaire, et la propriété des entreprises se concentrait à Lipótváros.'),
            ('Valeur et caractère des immeubles', 'Que rapportait un immeuble, et quel était son environnement ? La valeur est approchée par le revenu locatif annuel de l’annuaire de 1933 ; le test des points chauds montre où les valeurs élevées ou faibles se regroupent plus fortement que ne le voudrait le hasard. Les immeubles de rapport chers se trouvaient dans les arrondissements centraux de Pest, les maisons individuelles et les villas à Buda ; en 1942, l’ascenseur et le chauffage central se concentraient eux aussi à Lipótváros et dans la Vieille Ville.'),
            ('Habitants', 'Qui habitait les immeubles chers et les immeubles bon marché ? Nous avons rattaché les abonnés particuliers de l’annuaire aux immeubles par le numéro de rue et comparé à un placement aléatoire dans l’arrondissement quelles professions étaient plus fréquentes dans un quintile de loyer ou pour un type de propriétaire. C’est le revenu locatif de l’immeuble qui porte la stratification : médecins et juristes étaient surreprésentés dans les immeubles chers, voituriers et abonnés du bois et du métal dans les immeubles bon marché, tandis que le type de propriétaire comptait à peine.'),
            ('Capital', 'Où habitaient ceux qui possédaient un immeuble ailleurs ? Nous avons rattaché à un arrondissement, d’après l’annuaire, le domicile des propriétaires particuliers n’habitant pas leur immeuble, et additionné les flux par nombre de biens et par revenu locatif. Les habitants de Terézváros (VIe) et du IIe arrondissement possédaient davantage ailleurs que les autres chez eux ; le revenu locatif des immeubles des VIIe, VIIIe et Ve arrondissements allait en grande partie à des propriétaires domiciliés ailleurs, et 96 % des villas des propriétaires domiciliés ailleurs se trouvaient dans les Ier et IIe arrondissements.'),
            ('D’après les annuaires téléphoniques', 'Que dit l’annuaire téléphonique lui-même ? Nous lui posons deux questions : qui en est absent par rapport à l’annuaire des adresses, et où les abonnés s’installaient l’été, d’après les adresses d’été et d’hiver des volumes. Peu de gens avaient le téléphone, et les adresses d’été renvoient très majoritairement aux collines de Buda.'),
        ],
    },
    'ingatlan-valtozasok': {
        'hu': [
            ('Tulajdonosváltás, 1926–1942', 'Mennyi ház cserélt gazdát? A térkép az összekötött házak közül azok arányát mutatja, amelyeknél a későbbi kötetben más a tulajdonos; a kötetpár a bal oldalon, az időhatárokkal választható. Az alábbi szakasz a cégek és a cégképviselők részesedését követi a négy jegyzékben.'),
            ('Mikor cseréltek gazdát?', 'Az 1933 és 1942 közötti váltások két szakaszra bonthatók: az 1938-as címtár nem közli a házak címét, de a tulajdonosok nevét igen, így eldönthető, hogy a régi vagy az új tulajdonos szerepel-e benne. Ebből derül ki, mennyi váltás esett 1937 elé és mennyi utána.'),
            ('A házak rangja és lakóik, 1929–1942', 'Megmaradt-e a drága és az olcsó házak sorrendje, és vele a lakók rétegződése? Ugyanazokat a házakat követjük az 1933-as és az 1942-es bérjövedelem szerint, a lakókat az 1929-es és az 1936-os telefonkönyvből, a tulajdonosok lakóhelyét pedig mindhárom ingatlankötetben. A sorrend, a rétegződés és a tőke iránya tartósnak bizonyult.'),
        ],
        'en': [
            ('Change of owner, 1926–1942', 'How many houses changed hands? The map shows the share of linked houses whose owner differs in the later volume; the pair of volumes is chosen on the left with the time limits. The section below follows the share of firms and their representatives in the four registers.'),
            ('When did houses change hands?', 'The changes between 1933 and 1942 can be split into two stages: the 1938 directory does not give house addresses but does give owners’ names, so it can be decided whether the old or the new owner appears in it. This shows how many changes fell before 1937 and how many after.'),
            ('Rank of the houses and their residents, 1929–1942', 'Did the order of expensive and cheap houses persist, and with it the stratification of their residents? We follow the same houses by their 1933 and 1942 rental income, the residents from the 1929 and 1936 telephone directories, and the owners’ residence in all three property volumes. The order, the stratification and the direction of capital proved durable.'),
        ],
        'de': [
            ('Eigentümerwechsel, 1926–1942', 'Wie viele Häuser wechselten den Eigentümer? Die Karte zeigt den Anteil der verknüpften Häuser, deren Eigentümer im späteren Band ein anderer ist; das Bandpaar wird links über die Zeitgrenzen gewählt. Der folgende Abschnitt verfolgt den Anteil der Firmen und ihrer Vertreter in den vier Verzeichnissen.'),
            ('Wann wechselten die Häuser den Eigentümer?', 'Die Wechsel zwischen 1933 und 1942 lassen sich in zwei Abschnitte teilen: Das Verzeichnis von 1938 nennt keine Hausadressen, wohl aber die Namen der Eigentümer, sodass sich entscheiden lässt, ob der alte oder der neue Eigentümer darin steht. Daraus ergibt sich, wie viele Wechsel vor 1937 und wie viele danach lagen.'),
            ('Rang der Häuser und ihre Bewohner, 1929–1942', 'Blieb die Reihenfolge der teuren und billigen Häuser erhalten und mit ihr die Schichtung der Bewohner? Wir verfolgen dieselben Häuser nach dem Mietertrag von 1933 und 1942, die Bewohner aus den Telefonbüchern von 1929 und 1936 und den Wohnort der Eigentümer in allen drei Immobilienbänden. Reihenfolge, Schichtung und Richtung des Kapitals erwiesen sich als dauerhaft.'),
        ],
        'fr': [
            ('Changement de propriétaire, 1926–1942', 'Combien d’immeubles ont changé de mains ? La carte montre la part des immeubles reliés dont le propriétaire diffère dans le volume postérieur ; la paire de volumes se choisit à gauche avec les bornes chronologiques. La section ci-dessous suit la part des entreprises et de leurs représentants dans les quatre registres.'),
            ('Quand les immeubles ont-ils changé de mains ?', 'Les changements entre 1933 et 1942 se répartissent en deux étapes : l’annuaire de 1938 ne donne pas l’adresse des immeubles, mais bien le nom des propriétaires, si bien que l’on peut dire si c’est l’ancien ou le nouveau propriétaire qui y figure. On voit ainsi combien de changements eurent lieu avant 1937 et combien après.'),
            ('Rang des immeubles et leurs habitants, 1929–1942', 'L’ordre des immeubles chers et bon marché s’est-il maintenu, et avec lui la stratification de leurs habitants ? Nous suivons les mêmes immeubles selon leur revenu locatif de 1933 et de 1942, les habitants d’après les annuaires de 1929 et 1936, et le domicile des propriétaires dans les trois volumes immobiliers. L’ordre, la stratification et le sens des capitaux se sont révélés durables.'),
        ],
    },
    'cegek': {
        'hu': [
            ('A háló 1925–1935-ben', 'Egy évtized okiratait (1925–1935) az 1929-es telefonkönyvvel és az 1933-as ingatlan-címtárral kötöttük össze: a háló csomópontjai cégek, cégjegyzők és házak. Az ábrák a legnagyobb összefüggő csoportokat, a földrajzi próba a kapcsolatok távolságát, az utolsó ábra a cégtulajdonú házak kisvállalkozó bérlőit mutatja.'),
            ('A háló időben, 1920–1944', 'A teljes okiratsort ötéves időablakokra bontva követjük a háló alakulását, egy összevetéses modellel pedig azt, milyen cégpárok között születik új kapcsolat. Végül a lakás-, háztulajdon-, cégjegyzési és hívószám-kapcsolatokat egymásra rakva keressük a rétegeket összekötő közvetítőket.'),
            ('Elitfolytonosság', f'Kik maradtak meg a háború után a telefonkönyvekben? Az 1936-os előfizetőket a háború utáni kötetekben kerestük, és az elit (háztulajdonosok, cégjegyzők, rangot jelző foglalkozásúak) megmaradását a többiekéhez mértük. A háború előtti cégjegyzők 1945–1949-es bírósági ügyei a {a("bunos-varos", "Vádlottak térképén")} láthatók.'),
        ],
        'en': [
            ('The network in 1925–1935', 'We linked a decade of deeds (1925–1935) with the 1929 telephone directory and the 1933 property directory: the nodes of the network are firms, signatories and houses. The figures show the largest connected groups, the geographic test the distances of the ties, and the last figure the small-business tenants of company-owned houses.'),
            ('The network over time, 1920–1944', 'Splitting the full series of deeds into five-year windows, we follow how the network developed, and with a matched comparison model which pairs of firms form a new tie. Finally, we stack residence, house-ownership, signature and telephone-number ties to look for brokers who connect the layers.'),
            ('Continuity of the elite', f'Who remained in the telephone directories after the war? We looked for the 1936 subscribers in the post-war volumes and compared the survival of the elite (house owners, signatories, holders of rank-indicating occupations) with that of the others. The court cases of pre-war signatories in 1945–1949 are shown on the {a("bunos-varos", "Map of defendants")}.'),
        ],
        'de': [
            ('Das Netz 1925–1935', 'Wir haben die Urkunden eines Jahrzehnts (1925–1935) mit dem Telefonbuch von 1929 und dem Immobilienverzeichnis von 1933 verknüpft: Knoten des Netzes sind Firmen, Zeichnungsberechtigte und Häuser. Die Abbildungen zeigen die größten zusammenhängenden Gruppen, der geographische Test die Entfernungen der Verbindungen, die letzte Abbildung die Kleinbetriebe als Mieter in firmeneigenen Häusern.'),
            ('Das Netz im Zeitverlauf, 1920–1944', 'Die gesamte Urkundenreihe in Fünfjahresfenster geteilt, verfolgen wir die Entwicklung des Netzes und mit einem Vergleichsmodell, zwischen welchen Firmenpaaren eine neue Verbindung entsteht. Schließlich legen wir Wohn-, Hausbesitz-, Zeichnungs- und Rufnummernverbindungen übereinander und suchen die Vermittler, die die Schichten verbinden.'),
            ('Kontinuität der Elite', f'Wer blieb nach dem Krieg in den Telefonbüchern? Wir haben die Teilnehmer von 1936 in den Nachkriegsbänden gesucht und das Fortbestehen der Elite (Hauseigentümer, Zeichnungsberechtigte, Inhaber rangzeigender Berufe) mit dem der übrigen verglichen. Die Gerichtsverfahren der Zeichnungsberechtigten der Vorkriegszeit 1945–1949 zeigt die {a("bunos-varos", "Karte der Angeklagten")}.'),
        ],
        'fr': [
            ('Le réseau en 1925–1935', 'Nous avons relié une décennie d’actes (1925–1935) à l’annuaire téléphonique de 1929 et à l’annuaire immobilier de 1933 : les nœuds du réseau sont des entreprises, des signataires et des immeubles. Les figures montrent les plus grands groupes connexes, le test géographique la distance des liens, et la dernière figure les petites entreprises locataires d’immeubles appartenant à des sociétés.'),
            ('Le réseau dans le temps, 1920–1944', 'En découpant la série complète des actes en fenêtres de cinq ans, nous suivons l’évolution du réseau, et avec un modèle de comparaison appariée, entre quelles paires d’entreprises naît un nouveau lien. Enfin, en superposant les liens de domicile, de propriété, de signature et de numéro de téléphone, nous cherchons les intermédiaires qui relient les couches.'),
            ('Continuité de l’élite', f'Qui est resté dans les annuaires après la guerre ? Nous avons recherché les abonnés de 1936 dans les volumes d’après-guerre et comparé le maintien de l’élite (propriétaires, signataires, professions indiquant un rang) à celui des autres. Les procès des signataires d’avant-guerre en 1945–1949 figurent sur la {a("bunos-varos", "Carte des accusés")}.'),
        ],
    },
}

# új vagy átnevezett szakaszcímek
SZAKCIM = {
    'n004': {'hu': 'Cégek és cégképviselők a házjegyzékekben, 1926–1942',
             'en': 'Firms and their representatives in the house registers, 1926–1942',
             'de': 'Firmen und ihre Vertreter in den Hausverzeichnissen, 1926–1942',
             'fr': 'Entreprises et leurs représentants dans les registres immobiliers, 1926–1942'},
    'nevek': {'hu': 'Nevek és források', 'en': 'Names and sources', 'de': 'Namen und Quellen', 'fr': 'Noms et sources'},
}

# Ingatlantulajdon → Változások: egységes időválasztás
IV = {
    'hu': dict(mut='Mutató', megj='Ugyanaz a ház csak az összekötött kötetpárokban követhető: 1926 → 1933, 1931 → 1933 és 1933 → 1942. Az 1938-as kötet a házak címét nem közli; az 1933 → 1942 közötti váltások időzítését adja (a mutatók között).'),
    'en': dict(mut='Indicator', megj='The same house can be followed only in the linked pairs of volumes: 1926 → 1933, 1931 → 1933 and 1933 → 1942. The 1938 volume does not give house addresses; it dates the changes between 1933 and 1942 (among the indicators).'),
    'de': dict(mut='Indikator', megj='Dasselbe Haus lässt sich nur in den verknüpften Bandpaaren verfolgen: 1926 → 1933, 1931 → 1933 und 1933 → 1942. Der Band von 1938 nennt keine Hausadressen; er datiert die Wechsel zwischen 1933 und 1942 (unter den Indikatoren).'),
    'fr': dict(mut='Indicateur', megj='Un même immeuble ne peut être suivi que dans les paires de volumes reliées : 1926 → 1933, 1931 → 1933 et 1933 → 1942. Le volume de 1938 ne donne pas l’adresse des immeubles ; il date les changements entre 1933 et 1942 (parmi les indicateurs).'),
}


# ======================= 2. szakasz: Ipartopográfia, Ipar → Változások =======================
FUL2 = {
    'hu': dict(ipv='Ipar → Változások', cegall='Cégállomány', cv='Cégek → Változások', ipar='Ipartopográfia', varos='Térkép és kereső'),
    'en': dict(ipv='Industry → Changes', cegall='Firm stock', cv='Firms → Changes', ipar='Industrial topography', varos='Map and search'),
    'de': dict(ipv='Industrie → Veränderungen', cegall='Firmenbestand', cv='Firmen → Veränderungen', ipar='Industrietopographie', varos='Karte und Suche'),
    'fr': dict(ipv='Industrie → Évolutions', cegall='Parc d’entreprises', cv='Entreprises → Évolutions', ipar='Topographie industrielle', varos='Carte et recherche'),
}


def BEV2(l):
    F = FUL2[l]
    return {
        'ipartopografia': {
            'hu': dict(
                q='Hol tömörültek Budapest ágazatai, és mennyire valódiak a szaknévsorokból rajzolt ipari és kereskedelmi övezetek?',
                f='A telefonkönyvek szaknévsorai (1917, 1929, 1936, 1947, 1948, 1949), a tíz telefonkönyvi idősík üzleti tételei (1906–1950); kiegészítésként az 1941-es cégtelefonkönyv és a négy peremváros 1931-es iparos- és kereskedőjegyzéke.',
                m='A tételeket ágazatokba soroljuk, cellákba vagy utcákba összesítjük, a cellákat ágazati összetételük szerint csoportosítjuk, majd négy próbával ellenőrizzük, mennyire stabilak a kapott övezetek. Hogy két ágazat egymás mellé települ-e, azt véletlen címkecserével döntjük el.',
                e='Éles övezethatárok helyett folytonos átmenetek vannak: csak a belvárosi kereskedelmi mag különül el biztosan, az utcák jellegét pedig két tartós tengely írja le. A ruházati és az ipari–szállítási ágazatok harminc éven át külön tömböt alkottak, a szállítás és a faipar a teherpályaudvarok közelében sűrűsödött.',
                k=f'{a("valtozasok", F["ipv"])} (két év összevetése) · {a("cegek-terkep", F["cegall"])} (a cégek telephelyei évenként) · {a("varos", F["varos"])} (az előfizetők és az utcák)'),
            'en': dict(
                q='Where were the sectors of Budapest concentrated, and how real are the industrial and commercial zones drawn from the classified directories?',
                f='The classified sections of the telephone directories (1917, 1929, 1936, 1947, 1948, 1949) and the business entries of the ten telephone-directory time layers (1906–1950); as supplements, the 1941 firm telephone directory and the 1931 register of craftsmen and traders in the four suburbs.',
                m='Entries are assigned to sectors and aggregated into cells or streets; the cells are grouped by their sectoral make-up, and four tests check how stable the resulting zones are. Whether two sectors settle next to each other is decided by randomly swapping their labels.',
                e='Instead of sharp zone boundaries there are gradual transitions: only the commercial core of the inner city stands out reliably, and the character of streets is described by two durable axes. The clothing sectors and the industrial–transport sectors formed separate blocks for thirty years, and transport and woodworking clustered near the freight stations.',
                k=f'{a("valtozasok", F["ipv"])} (comparing two years) · {a("cegek-terkep", F["cegall"])} (firm premises by year) · {a("varos", F["varos"])} (subscribers and streets)'),
            'de': dict(
                q='Wo ballten sich die Branchen Budapests, und wie real sind die aus den Branchenverzeichnissen gezeichneten Industrie- und Geschäftszonen?',
                f='Die Branchenverzeichnisse der Telefonbücher (1917, 1929, 1936, 1947, 1948, 1949) und die geschäftlichen Einträge der zehn Telefonbuch-Zeitschichten (1906–1950); ergänzend das Firmentelefonbuch von 1941 und das Handwerker- und Händlerverzeichnis der vier Vororte von 1931.',
                m='Die Einträge werden Branchen zugeordnet und in Zellen oder Straßen zusammengefasst; die Zellen werden nach ihrer Branchenzusammensetzung gruppiert, und vier Tests prüfen, wie stabil die so gewonnenen Zonen sind. Ob zwei Branchen nebeneinander siedeln, entscheidet ein zufälliger Tausch ihrer Kennzeichnungen.',
                e='Statt scharfer Zonengrenzen gibt es fließende Übergänge: Nur der Geschäftskern der Innenstadt hebt sich sicher ab, und den Charakter der Straßen beschreiben zwei dauerhafte Achsen. Bekleidungs- und Industrie–Verkehrsbranchen bildeten dreißig Jahre lang getrennte Blöcke, Verkehr und Holzgewerbe ballten sich nahe den Güterbahnhöfen.',
                k=f'{a("valtozasok", F["ipv"])} (Vergleich zweier Jahre) · {a("cegek-terkep", F["cegall"])} (Firmenstandorte nach Jahr) · {a("varos", F["varos"])} (Teilnehmer und Straßen)'),
            'fr': dict(
                q='Où les secteurs de Budapest se concentraient-ils, et dans quelle mesure les zones industrielles et commerciales tirées des annuaires professionnels sont-elles réelles ?',
                f='Les annuaires professionnels des annuaires téléphoniques (1917, 1929, 1936, 1947, 1948, 1949) et les entrées professionnelles des dix couches temporelles (1906–1950) ; en complément, l’annuaire téléphonique des entreprises de 1941 et le répertoire des artisans et commerçants des quatre villes de banlieue (1931).',
                m='Les entrées sont rattachées à des secteurs et agrégées par cellules ou par rues ; les cellules sont regroupées selon leur composition sectorielle, et quatre tests vérifient la stabilité des zones obtenues. Pour savoir si deux secteurs s’installent côte à côte, on échange leurs étiquettes au hasard.',
                e='Au lieu de limites nettes, on observe des transitions graduelles : seul le noyau commercial du centre se distingue de façon sûre, et le caractère des rues se décrit par deux axes durables. Les secteurs de l’habillement et ceux de l’industrie et du transport ont formé des blocs distincts pendant trente ans, et le transport et le travail du bois se concentraient près des gares de marchandises.',
                k=f'{a("valtozasok", F["ipv"])} (comparaison de deux années) · {a("cegek-terkep", F["cegall"])} (établissements des entreprises par année) · {a("varos", F["varos"])} (abonnés et rues)'),
        }[l],
        'valtozasok': {
            'hu': dict(
                q='Hogyan változott Budapest üzleti és ipari térképe két tetszőleges év között 1906 és 1950 között?',
                f='Két összevetési alap választható: a szaknévsorok ágazati tételei hat évben (1917, 1929, 1936, 1947, 1948, 1949), vagy a telefonkönyvek teljes előfizetői köre tíz kötetben (1906–1950), a foglalkozásnévből becsült főcsoportokkal.',
                m='Ugyanazokat a cellákat vagy utcákat két évben vetjük össze: a város összes tételéhez mért részesedést (nem a darabszámot, mert a kötetek mérete eltér), az ágazati összetétel eltérését és a típusváltást; a telefonkönyveknél azt is, hányan maradtak ugyanott.',
                e='Az utcák ágazati jellege két egymást követő kötet között nagyrészt megmarad, a háborús törésen át is. A típusváltást óvatosan kell olvasni, mert a típushatárok maguk is bizonytalanok; a folytonos mutatók megbízhatóbbak.',
                k=f'{a("ipartopografia", F["ipar"])} (az egyes évek állapota és a típusok próbái) · {a("cegek-valtozasok", F["cv"])} (a cégek évpáronként) · {a("varos", F["varos"])} (az előfizetők)'),
            'en': dict(
                q='How did the business and industrial map of Budapest change between any two years from 1906 to 1950?',
                f='Two bases of comparison can be chosen: the sectoral entries of the classified directories in six years (1917, 1929, 1936, 1947, 1948, 1949), or the full circle of subscribers in ten telephone directories (1906–1950), with main groups estimated from the occupation names.',
                m='The same cells or streets are compared in two years: their share of all entries in the city (not the count, because the volumes differ in size), the difference in sectoral make-up and the change of type; for the telephone directories also how many subscribers stayed in the same place.',
                e='The sectoral character of streets largely persists between consecutive volumes, even across the wartime break. Changes of type should be read with caution, because the type boundaries are themselves uncertain; the continuous indicators are more reliable.',
                k=f'{a("ipartopografia", F["ipar"])} (the state in each year and the tests of the types) · {a("cegek-valtozasok", F["cv"])} (firms by pair of years) · {a("varos", F["varos"])} (the subscribers)'),
            'de': dict(
                q='Wie veränderte sich die Geschäfts- und Industriekarte Budapests zwischen zwei beliebigen Jahren von 1906 bis 1950?',
                f='Zwei Vergleichsgrundlagen stehen zur Wahl: die Brancheneinträge der Branchenverzeichnisse in sechs Jahren (1917, 1929, 1936, 1947, 1948, 1949) oder der gesamte Teilnehmerkreis in zehn Telefonbüchern (1906–1950), mit aus den Berufsbezeichnungen geschätzten Hauptgruppen.',
                m='Dieselben Zellen oder Straßen werden in zwei Jahren verglichen: ihr Anteil an allen Einträgen der Stadt (nicht die Anzahl, weil die Bände unterschiedlich groß sind), die Abweichung der Branchenzusammensetzung und der Typwechsel; bei den Telefonbüchern auch, wie viele am selben Ort blieben.',
                e='Der Branchencharakter der Straßen bleibt zwischen aufeinanderfolgenden Bänden weitgehend erhalten, auch über den Kriegsbruch hinweg. Typwechsel sind mit Vorsicht zu lesen, weil die Typgrenzen selbst unsicher sind; die stetigen Indikatoren sind verlässlicher.',
                k=f'{a("ipartopografia", F["ipar"])} (der Stand in den einzelnen Jahren und die Tests der Typen) · {a("cegek-valtozasok", F["cv"])} (Firmen nach Jahrespaaren) · {a("varos", F["varos"])} (die Teilnehmer)'),
            'fr': dict(
                q='Comment la carte des activités et de l’industrie de Budapest a-t-elle changé entre deux années quelconques de 1906 à 1950 ?',
                f='Deux bases de comparaison au choix : les entrées sectorielles des annuaires professionnels sur six années (1917, 1929, 1936, 1947, 1948, 1949), ou l’ensemble des abonnés de dix annuaires téléphoniques (1906–1950), avec des grands groupes estimés d’après l’intitulé de la profession.',
                m='Les mêmes cellules ou rues sont comparées sur deux années : leur part de l’ensemble des entrées de la ville (et non leur nombre, car les volumes n’ont pas la même taille), l’écart de composition sectorielle et le changement de type ; pour les annuaires téléphoniques, aussi le nombre d’abonnés restés au même endroit.',
                e='Le caractère sectoriel des rues se maintient en grande partie d’un volume au suivant, même à travers la rupture de la guerre. Les changements de type sont à lire avec prudence, car les limites des types sont elles-mêmes incertaines ; les indicateurs continus sont plus fiables.',
                k=f'{a("ipartopografia", F["ipar"])} (l’état de chaque année et les tests des types) · {a("cegek-valtozasok", F["cv"])} (les entreprises par paire d’années) · {a("varos", F["varos"])} (les abonnés)'),
        }[l],
    }


FEJ2 = {
    'ipartopografia': {
        'hu': [
            ('Ágazatok és övezetek 1929-ben', 'Az 1929-es szaknévsor a legrészletesebb kötet. Tételeit ágazatokba soroltuk, megnéztük, mely ágazat hol gyakoribb a városi átlagnál, a cellákat pedig ágazati összetételük szerint hat övezettípusba csoportosítottuk. Ezek a térkép alapértelmezett típusai; megbízhatóságukat a 2. fejezet vizsgálja.'),
            ('Mennyire valódiak az övezetek? Négy próba', 'A típusokat négy, egymástól független próbával ellenőrizzük: újramintavételezéssel (stabilak-e), két ábrázolás összevetésével (típusok vagy folytonos tengelyek), rács nélküli klaszterezéssel (torzít-e a rács helyzete) és forró pont-próbával (több-e egy sűrűsödés a véletlennél). A város nagy rajzolata minden próbán átjut, a típushatárok és a periféria altípusai nem.'),
            ('Szomszédság', 'Mely ágazatok települnek egymás mellé, és milyen kisvállalkozások gyűlnek a nagyüzemek, székhelyek és raktárak köré? Mindkét kérdésnél a megfigyelt szomszédságot véletlen elrendezéshez mérjük. A ruházati és az ipari–szállítási együttes harminc éven át megmaradt, a külső nagyüzemek körül pedig ágazatokon átívelő kiszolgáló gyűrű alakult ki.'),
            ('Az ipar tíz idősíkon, 1906–1950', 'A tíz telefonkönyvi idősík üzleti tételeit közös rendszerben vizsgáljuk: milyen fő irányok írják le az utcák jellegét, elválasztanak-e a kerülethatárok, és mely ágazatok kötődnek a teherforgalmi csomópontokhoz. Az utcák jellege tartós, a kerülethatár alig számít, a szállítás és a faipar a teherpályaudvarok közelében marad.'),
            ('Kiegészítő források', 'Két forrás, amely más típusú, mint a telefonkönyv, ezért külön kezeljük: az 1941-es cégtelefonkönyv a háborús évek egyetlen datált cégtopográfiája, a peremvárosok 1931-es jegyzéke pedig a négy, 1950-ig önálló szomszéd város iparosait és kereskedőit mutatja.'),
            ('A telefonkönyvekből', 'Mit árulnak el maguk az előfizetők a városrészek rangjáról? A cellákat az egészségügyi, jogi, pénzügyi és mérnöki–üzleti foglalkozású előfizetők aránya szerint ötödökbe soroltuk hat kötetben, és követtük, merre mozdultak két kötet között.'),
        ],
        'en': [
            ('Sectors and zones in 1929', 'The 1929 classified directory is the most detailed volume. We assigned its entries to sectors, examined where each sector is more frequent than the city average, and grouped the cells into six zone types by their sectoral make-up. These are the default types of the map; Chapter 2 examines how reliable they are.'),
            ('How real are the zones? Four tests', 'We check the types with four independent tests: resampling (are they stable?), a comparison of two representations (types or continuous axes), grid-free clustering (does the position of the grid distort?) and a hot-spot test (is a cluster more than chance?). The broad pattern of the city passes every test; the type boundaries and the peripheral sub-types do not.'),
            ('Neighbourhood', 'Which sectors settle next to each other, and what kinds of small businesses gather around large plants, head offices and warehouses? In both questions the observed neighbourhood is measured against a random arrangement. The clothing group and the industrial–transport group persisted for thirty years, and a service ring spanning several sectors formed around the outer large plants.'),
            ('Industry across ten time layers, 1906–1950', 'We examine the business entries of the ten telephone-directory time layers in a common framework: which main directions describe the character of streets, whether district boundaries separate, and which sectors are tied to freight hubs. Street character is durable, the district boundary hardly matters, and transport and woodworking stay close to the freight stations.'),
            ('Supplementary sources', 'Two sources of a different kind from the telephone directory, and therefore treated separately: the 1941 firm telephone directory is the only dated firm topography of the war years, and the 1931 register of the suburbs shows the craftsmen and traders of the four neighbouring towns that remained independent until 1950.'),
            ('From the telephone directories', 'What do the subscribers themselves reveal about the rank of neighbourhoods? We sorted the cells into fifths by the share of subscribers in health, law, finance and engineering or business services in six volumes, and followed where they moved between two volumes.'),
        ],
        'de': [
            ('Branchen und Zonen 1929', 'Das Branchenverzeichnis von 1929 ist der ausführlichste Band. Wir haben seine Einträge Branchen zugeordnet, untersucht, wo eine Branche häufiger ist als im städtischen Durchschnitt, und die Zellen nach ihrer Branchenzusammensetzung zu sechs Zonentypen gruppiert. Dies sind die voreingestellten Typen der Karte; wie verlässlich sie sind, prüft Kapitel 2.'),
            ('Wie real sind die Zonen? Vier Tests', 'Wir prüfen die Typen mit vier voneinander unabhängigen Tests: Neustichproben (sind sie stabil?), Vergleich zweier Darstellungen (Typen oder stetige Achsen), rasterfreies Clustering (verzerrt die Lage des Rasters?) und ein Hotspot-Test (ist eine Ballung mehr als Zufall?). Das große Muster der Stadt besteht jeden Test, die Typgrenzen und die Untertypen der Peripherie nicht.'),
            ('Nachbarschaft', 'Welche Branchen siedeln nebeneinander, und welche Kleinbetriebe sammeln sich um Großbetriebe, Firmensitze und Lager? In beiden Fragen wird die beobachtete Nachbarschaft an einer zufälligen Anordnung gemessen. Die Bekleidungs- und die Industrie–Verkehrsgruppe hielten sich dreißig Jahre lang, und um die äußeren Großbetriebe bildete sich ein branchenübergreifender Dienstleistungsring.'),
            ('Die Industrie in zehn Zeitschichten, 1906–1950', 'Wir untersuchen die geschäftlichen Einträge der zehn Telefonbuch-Zeitschichten in einem gemeinsamen Rahmen: welche Hauptrichtungen den Straßencharakter beschreiben, ob Bezirksgrenzen trennen und welche Branchen an Güterknoten gebunden sind. Der Straßencharakter ist dauerhaft, die Bezirksgrenze spielt kaum eine Rolle, Verkehr und Holzgewerbe bleiben nahe den Güterbahnhöfen.'),
            ('Ergänzende Quellen', 'Zwei Quellen anderer Art als das Telefonbuch, die wir deshalb getrennt behandeln: Das Firmentelefonbuch von 1941 ist die einzige datierte Firmentopographie der Kriegsjahre, das Vorortverzeichnis von 1931 zeigt die Handwerker und Händler der vier bis 1950 selbständigen Nachbarstädte.'),
            ('Aus den Telefonbüchern', 'Was verraten die Teilnehmer selbst über den Rang der Stadtviertel? Wir haben die Zellen in sechs Bänden nach dem Anteil der Teilnehmer aus Gesundheitswesen, Recht, Finanzen sowie Ingenieur- und Unternehmensdiensten in Fünftel eingeteilt und verfolgt, wohin sie sich zwischen zwei Bänden bewegten.'),
        ],
        'fr': [
            ('Secteurs et zones en 1929', 'L’annuaire professionnel de 1929 est le volume le plus détaillé. Nous avons rattaché ses entrées à des secteurs, examiné où chaque secteur est plus fréquent que la moyenne de la ville, et regroupé les cellules en six types de zones selon leur composition sectorielle. Ce sont les types par défaut de la carte ; le chapitre 2 examine leur fiabilité.'),
            ('Les zones sont-elles réelles ? Quatre tests', 'Nous vérifions les types par quatre tests indépendants : le rééchantillonnage (sont-ils stables ?), la comparaison de deux représentations (types ou axes continus), une classification sans grille (la position de la grille déforme-t-elle ?) et un test des points chauds (un regroupement dépasse-t-il le hasard ?). Le grand dessin de la ville résiste à tous les tests, mais pas les limites des types ni les sous-types de la périphérie.'),
            ('Voisinage', 'Quels secteurs s’installent côte à côte, et quelles petites entreprises se regroupent autour des grandes usines, des sièges et des entrepôts ? Dans les deux cas, le voisinage observé est comparé à une disposition aléatoire. Le groupe de l’habillement et celui de l’industrie et du transport se sont maintenus pendant trente ans, et un anneau de services couvrant plusieurs secteurs s’est formé autour des grandes usines extérieures.'),
            ('L’industrie sur dix couches temporelles, 1906–1950', 'Nous examinons les entrées professionnelles des dix couches temporelles dans un cadre commun : quelles directions principales décrivent le caractère des rues, si les limites d’arrondissement séparent, et quels secteurs sont liés aux nœuds de fret. Le caractère des rues est durable, la limite d’arrondissement compte à peine, et le transport et le travail du bois restent près des gares de marchandises.'),
            ('Sources complémentaires', 'Deux sources d’une autre nature que l’annuaire téléphonique, que nous traitons donc à part : l’annuaire des entreprises de 1941 est la seule topographie datée des entreprises pendant la guerre, et le répertoire de 1931 montre les artisans et commerçants des quatre villes voisines restées indépendantes jusqu’en 1950.'),
            ('D’après les annuaires téléphoniques', 'Que disent les abonnés eux-mêmes du rang des quartiers ? Nous avons classé les cellules en quintiles selon la part des abonnés de la santé, du droit, de la finance et des services d’ingénierie ou aux entreprises dans six volumes, et suivi leurs déplacements d’un volume à l’autre.'),
        ],
    },
}


# ======================= 3. szakasz: Cégállomány, Cégek → Változások =======================
FUL3 = {
    'hu': dict(cv='Cégek → Változások', cegall='Cégállomány', cegh='Céghálók', ipar='Ipartopográfia', valsag='Válságjelenségek'),
    'en': dict(cv='Firms → Changes', cegall='Firm stock', cegh='Company networks', ipar='Industrial topography', valsag='Crisis phenomena'),
    'de': dict(cv='Firmen → Veränderungen', cegall='Firmenbestand', cegh='Firmennetzwerke', ipar='Industrietopographie', valsag='Krisenerscheinungen'),
    'fr': dict(cv='Entreprises → Évolutions', cegall='Parc d’entreprises', cegh='Réseaux d’entreprises', ipar='Topographie industrielle', valsag='Phénomènes de crise'),
}

SZAKCIM3 = {
    'c41src': {'hu': 'Forrásleírás és fő eredmények', 'en': 'Source description and main results',
               'de': 'Quellenbeschreibung und wichtigste Ergebnisse', 'fr': 'Description de la source et principaux résultats'},
    'c41': {'hu': 'A cégtelefonkönyv, 1941', 'en': 'The firm telephone directory, 1941',
            'de': 'Das Firmentelefonbuch, 1941', 'fr': 'L’annuaire téléphonique des entreprises, 1941'},
}

# az Ipartopográfián maradó rövid szöveg a cégtelefonkönyvről
C41ROVID = {
    'hu': '<p>A bal oldali „Cégtelefonkönyv 1941” jelölővel a kötet térképre tett cégei az ipartopográfia fölött is megjeleníthetők. A forrás leírása és fő eredményei a <a href="#cegek-terkep">Cégállomány</a> fül 3. fejezetében.</p>',
    'en': '<p>With the “Firm telephone directory 1941” box on the left, the mapped firms of this volume can also be shown over the industrial topography. The description of the source and its main results are in Chapter 3 of the <a href="#cegek-terkep">Firm stock</a> tab.</p>',
    'de': '<p>Mit dem Kästchen „Firmentelefonbuch 1941“ links lassen sich die kartierten Firmen dieses Bandes auch über der Industrietopographie anzeigen. Die Beschreibung der Quelle und ihre wichtigsten Ergebnisse stehen in Kapitel 3 des Reiters <a href="#cegek-terkep">Firmenbestand</a>.</p>',
    'fr': '<p>La case « Annuaire des entreprises 1941 » à gauche permet d’afficher aussi les entreprises cartographiées de ce volume sur la topographie industrielle. La description de la source et ses principaux résultats figurent au chapitre 3 de l’onglet <a href="#cegek-terkep">Parc d’entreprises</a>.</p>',
}

# hivatkozás a Cégek → Változásokon az idősík-ábrákra
CVLINK = {
    'hu': '<p class="muted">Az idősíkok állapota (viszonylagos cégsűrűség 1906–1950, kerületi telephelyi hányados évenként): <a href="#cegek-terkep">Cégállomány</a>, 1. fejezet.</p>',
    'en': '<p class="muted">The state of each time layer (relative firm density 1906–1950, district location quotient by year): <a href="#cegek-terkep">Firm stock</a>, Chapter 1.</p>',
    'de': '<p class="muted">Der Stand der Zeitschichten (relative Firmendichte 1906–1950, Standortquotient der Bezirke nach Jahr): <a href="#cegek-terkep">Firmenbestand</a>, Kapitel 1.</p>',
    'fr': '<p class="muted">L’état de chaque couche temporelle (densité relative des entreprises 1906–1950, quotient de localisation par arrondissement et par année) : <a href="#cegek-terkep">Parc d’entreprises</a>, chapitre 1.</p>',
}

# Cégek → Változások: szövegcsere a bal panelen és a közjegyzői okiratok kapcsolója
CVCTRL = {
    'hu': dict(regi='a fenti évsáv a gyakori párokat és a közjegyzői okiratokat kínálja.',
               uj='az alsó és a felső év a fenti évsávon is állítható; a közjegyzői okiratok lent, külön kapcsolóval nyílnak meg.',
               kjh='Közjegyzői okiratok', kjl='Közjegyzői cégjegyzési okiratok, 1920–1944 (évenkénti összesítés, térkép nélkül)'),
    'en': dict(regi='the year bar above offers the common pairs and the notarial deeds.',
               uj='the lower and upper year can also be set in the year bar above; the notarial deeds open below, with a separate switch.',
               kjh='Notarial deeds', kjl='Notarial company-signature deeds, 1920–1944 (yearly totals, no map)'),
    'de': dict(regi='die Jahresleiste oben bietet die häufigen Paare und die Notariatsurkunden.',
               uj='unteres und oberes Jahr lassen sich auch in der Jahresleiste oben einstellen; die Notariatsurkunden öffnen sich unten über einen eigenen Schalter.',
               kjh='Notariatsurkunden', kjl='Notarielle Firmenzeichnungsurkunden, 1920–1944 (jährliche Summen, ohne Karte)'),
    'fr': dict(regi='la barre des années ci-dessus propose les paires courantes et les actes notariés.',
               uj='l’année de début et de fin se règlent aussi dans la barre des années ci-dessus ; les actes notariés s’ouvrent plus bas, par un interrupteur distinct.',
               kjh='Actes notariés', kjl='Actes notariés de signature d’entreprise, 1920–1944 (totaux annuels, sans carte)'),
}


def BEV3(l):
    F = FUL3[l]
    return {
        'cegek-terkep': {
            'hu': dict(
                q='Hol működtek Budapest cégei 1906 és 1950 között, és hogyan változott a cégek városon belüli eloszlása?',
                f='A telefonkönyvek jogi formára utaló nevű tételei (1906–1950), a szaknévsorok, az 1921-es Cégmutató és az 1941-es cégtelefonkönyv; a korai részvénytársaságokhoz a fővárosi statisztikai közlemények (1906–1909).',
                m='Mivel a kötetek mérete és névmezői eltérnek, nem a cégek számát, hanem a viszonylagos cégsűrűséget hasonlítjuk össze: hányszorosa a cella cégaránya a városi átlagnak. Cégnek a jogi formára utaló nevű tételt tekintjük (rt., kft., bt., szövetkezet, bank, gyár, vállalat).',
                e='A Lipótváros minden évben, Kőbánya 1917-től tartósan átlag feletti cégsűrűségű volt, a budai kerületek lakóövezetek maradtak. A korai részvénytársaságoknak csak kisebb része mutatható ki a két világháború között.',
                k=f'{a("cegek-valtozasok", F["cv"])} (két év összevetése) · {a("cegek", F["cegh"])} (a cégek kapcsolatai) · {a("ipartopografia", F["ipar"])} (ágazatok és övezetek)'),
            'en': dict(
                q='Where did the firms of Budapest operate between 1906 and 1950, and how did their distribution within the city change?',
                f='Telephone-directory entries whose names indicate a legal form (1906–1950), the classified directories, the 1921 Cégmutató and the 1941 firm telephone directory; for the early joint-stock companies, the municipal statistical bulletins (1906–1909).',
                m='Because the volumes differ in size and name fields, we compare not the number of firms but relative firm density: how many times the city average a cell’s share of firms is. A firm is an entry whose name indicates a legal form (Rt., Kft., Bt., cooperative, bank, factory, enterprise).',
                e='Lipótváros had above-average firm density in every year, and Kőbánya consistently from 1917; the Buda districts remained residential. Only a minority of the early joint-stock companies can be traced between the two world wars.',
                k=f'{a("cegek-valtozasok", F["cv"])} (comparing two years) · {a("cegek", F["cegh"])} (ties between firms) · {a("ipartopografia", F["ipar"])} (sectors and zones)'),
            'de': dict(
                q='Wo waren die Budapester Firmen zwischen 1906 und 1950 tätig, und wie veränderte sich ihre Verteilung in der Stadt?',
                f='Telefonbucheinträge, deren Name auf eine Rechtsform hinweist (1906–1950), die Branchenverzeichnisse, der Cégmutató von 1921 und das Firmentelefonbuch von 1941; für die frühen Aktiengesellschaften die städtischen statistischen Mitteilungen (1906–1909).',
                m='Weil Umfang und Namensfelder der Bände abweichen, vergleichen wir nicht die Zahl der Firmen, sondern die relative Firmendichte: das Wievielfache des städtischen Durchschnitts der Firmenanteil einer Zelle ist. Als Firma gilt ein Eintrag, dessen Name auf eine Rechtsform hinweist (AG, GmbH, KG, Genossenschaft, Bank, Fabrik, Unternehmen).',
                e='Die Leopoldstadt hatte in jedem Jahr, Kőbánya ab 1917 dauerhaft eine überdurchschnittliche Firmendichte; die Budaer Bezirke blieben Wohngebiete. Nur ein kleinerer Teil der frühen Aktiengesellschaften lässt sich zwischen den Weltkriegen nachweisen.',
                k=f'{a("cegek-valtozasok", F["cv"])} (Vergleich zweier Jahre) · {a("cegek", F["cegh"])} (Verbindungen der Firmen) · {a("ipartopografia", F["ipar"])} (Branchen und Zonen)'),
            'fr': dict(
                q='Où les entreprises de Budapest étaient-elles établies entre 1906 et 1950, et comment leur répartition dans la ville a-t-elle évolué ?',
                f='Les entrées des annuaires téléphoniques dont le nom indique une forme juridique (1906–1950), les annuaires professionnels, le Cégmutató de 1921 et l’annuaire des entreprises de 1941 ; pour les premières sociétés anonymes, les bulletins statistiques municipaux (1906–1909).',
                m='Comme la taille et les champs de nom des volumes diffèrent, nous comparons non pas le nombre d’entreprises mais leur densité relative : combien de fois la moyenne de la ville représente la part d’entreprises d’une cellule. Est une entreprise toute entrée dont le nom indique une forme juridique (SA, SARL, SCS, coopérative, banque, fabrique, entreprise).',
                e='Lipótváros avait chaque année une densité d’entreprises supérieure à la moyenne, Kőbánya durablement à partir de 1917 ; les arrondissements de Buda restèrent résidentiels. Seule une minorité des premières sociétés anonymes se retrouve entre les deux guerres.',
                k=f'{a("cegek-valtozasok", F["cv"])} (comparaison de deux années) · {a("cegek", F["cegh"])} (liens entre entreprises) · {a("ipartopografia", F["ipar"])} (secteurs et zones)'),
        }[l],
        'cegek-valtozasok': {
            'hu': dict(
                q='Hogyan rendeződtek át térben a budapesti cégek két tetszőleges év között, és mit mutatnak a közjegyzői okiratok a cégek életéről?',
                f='A telefonkönyvek jogi formás cégtételei (az 1921-es Cégmutatóval és az 1941-es cégtelefonkönyvvel együtt tizenkét év, 1906–1950), valamint a BFL közjegyzői cégjegyzési okiratai (1920–1944).',
                m='A két év viszonylagos cégsűrűségét vetjük össze cellánként, így a kötetek eltérő mérete nem torzít; kísérletként azt is megnézzük, hány cég található meg újra a későbbi névsorban. Az okiratokat évenként összesítjük, térkép nélkül, mert székhelyet nem adnak meg.',
                e='A Lipótváros és Kőbánya súlya tartós volt; az 1936-os cégeknek 1945 októberében csak kb. hatoda szerepel újra, 1939-től pedig tartósan két és félszeresére nőtt az okiratok száma.',
                k=f'{a("cegek-terkep", F["cegall"])} (az egyes évek állapota) · {a("cegek", F["cegh"])} (a cégjegyzők hálója) · {a("valsag", F["valsag"])} (a fordulópontok)'),
            'en': dict(
                q='How did the firms of Budapest reorganise spatially between any two years, and what do the notarial deeds show about the life of firms?',
                f='Telephone-directory entries of firms with a legal form (together with the 1921 Cégmutató and the 1941 firm telephone directory, twelve years, 1906–1950), and the notarial company-signature deeds of the Budapest City Archives (1920–1944).',
                m='We compare the relative firm density of the two years cell by cell, so the differing size of the volumes does not distort; as an experiment we also check how many firms are found again in the later directory. The deeds are summed by year, without a map, because they give no seat.',
                e='The weight of Lipótváros and Kőbánya was durable; only about one sixth of the 1936 firms reappear in October 1945, and from 1939 the number of deeds rose permanently to two and a half times its former level.',
                k=f'{a("cegek-terkep", F["cegall"])} (the state in each year) · {a("cegek", F["cegh"])} (the network of signatories) · {a("valsag", F["valsag"])} (the turning points)'),
            'de': dict(
                q='Wie schichteten sich die Budapester Firmen zwischen zwei beliebigen Jahren räumlich um, und was zeigen die Notariatsurkunden über das Leben der Firmen?',
                f='Telefonbucheinträge von Firmen mit Rechtsform (zusammen mit dem Cégmutató von 1921 und dem Firmentelefonbuch von 1941 zwölf Jahre, 1906–1950) sowie die notariellen Firmenzeichnungsurkunden des Budapester Stadtarchivs (1920–1944).',
                m='Wir vergleichen die relative Firmendichte der beiden Jahre Zelle für Zelle, sodass der unterschiedliche Umfang der Bände nicht verzerrt; versuchsweise prüfen wir auch, wie viele Firmen im späteren Verzeichnis wiedergefunden werden. Die Urkunden werden jährlich summiert, ohne Karte, weil sie keinen Sitz nennen.',
                e='Das Gewicht der Leopoldstadt und Kőbányas war dauerhaft; von den Firmen von 1936 erscheint im Oktober 1945 nur etwa ein Sechstel wieder, und ab 1939 stieg die Zahl der Urkunden dauerhaft auf das Zweieinhalbfache.',
                k=f'{a("cegek-terkep", F["cegall"])} (der Stand in den einzelnen Jahren) · {a("cegek", F["cegh"])} (das Netz der Zeichnungsberechtigten) · {a("valsag", F["valsag"])} (die Wendepunkte)'),
            'fr': dict(
                q='Comment les entreprises de Budapest se sont-elles réorganisées dans l’espace entre deux années quelconques, et que montrent les actes notariés de leur vie ?',
                f='Les entrées d’entreprises à forme juridique des annuaires téléphoniques (avec le Cégmutató de 1921 et l’annuaire des entreprises de 1941, douze années, 1906–1950), ainsi que les actes notariés de signature d’entreprise des Archives de la ville de Budapest (1920–1944).',
                m='Nous comparons cellule par cellule la densité relative des entreprises des deux années, si bien que la taille différente des volumes ne fausse rien ; à titre expérimental, nous vérifions aussi combien d’entreprises se retrouvent dans l’annuaire postérieur. Les actes sont additionnés par année, sans carte, car ils n’indiquent pas de siège.',
                e='Le poids de Lipótváros et de Kőbánya fut durable ; seul un sixième environ des entreprises de 1936 réapparaît en octobre 1945, et à partir de 1939 le nombre d’actes passa durablement à deux fois et demie son niveau antérieur.',
                k=f'{a("cegek-terkep", F["cegall"])} (l’état de chaque année) · {a("cegek", F["cegh"])} (le réseau des signataires) · {a("valsag", F["valsag"])} (les tournants)'),
        }[l],
    }


FEJ3 = {
    'cegek-terkep': {
        'hu': [
            ('A cégállomány idősíkjai', 'Az idősíkok egymás mellett: a kis térképsorozat a viszonylagos cégsűrűséget cellánként, a kerületi ábra évenként mutatja. Az évenkénti nagy térképek az első ábra alatt nyithatók meg; két év változását a Cégek → Változások fül számolja.'),
            ('Korai részvénytársaságok és továbbélésük', 'A fővárosi statisztikai közlemények 1906 és 1909 között minden budapesti részvénytársaság tőkéjét és osztalékát közölték. Ezeket a társaságokat név szerint kerestük a későbbi telefonkönyvekben, cégjegyzékekben és házjegyzékekben. A társaságok pontjai az 1906-os idősíkon, a bal oldali jelölővel kapcsolhatók be.'),
            ('A cégtelefonkönyv, 1941', 'A háborús évekből egyetlen datált cégforrás maradt: a válogatott, díjköteles 1941-es cégtelefonkönyv. Itt írjuk le egy helyen; az Ipartopográfia kiegészítő rétegként mutatja.'),
        ],
        'en': [
            ('Time layers of the firm stock', 'The time layers side by side: the small multiples show relative firm density cell by cell, the district chart year by year. The large map of each year opens below the first figure; the change between two years is computed on the Firms → Changes tab.'),
            ('Early joint-stock companies and their survival', 'Between 1906 and 1909 the municipal statistical bulletins published the capital and dividends of every joint-stock company in Budapest. We searched for these companies by name in the later telephone directories, company registers and house registers. Their points can be switched on with the box on the left in the 1906 time layer.'),
            ('The firm telephone directory, 1941', 'Only one dated firm source survives from the war years: the selective, fee-based firm telephone directory of 1941. It is described here in one place; the industrial topography shows it as a supplementary layer.'),
        ],
        'de': [
            ('Zeitschichten des Firmenbestands', 'Die Zeitschichten nebeneinander: Die Kartenserie zeigt die relative Firmendichte Zelle für Zelle, das Bezirksdiagramm Jahr für Jahr. Die große Karte jedes Jahres öffnet sich unter der ersten Abbildung; die Veränderung zwischen zwei Jahren berechnet der Reiter Firmen → Veränderungen.'),
            ('Frühe Aktiengesellschaften und ihr Fortbestehen', 'Die städtischen statistischen Mitteilungen veröffentlichten 1906 bis 1909 Kapital und Dividende jeder Budapester Aktiengesellschaft. Diese Gesellschaften haben wir namentlich in den späteren Telefonbüchern, Firmenverzeichnissen und Hausverzeichnissen gesucht. Ihre Punkte lassen sich in der Zeitschicht 1906 mit dem Kästchen links einblenden.'),
            ('Das Firmentelefonbuch, 1941', 'Aus den Kriegsjahren ist nur eine datierte Firmenquelle erhalten: das ausgewählte, kostenpflichtige Firmentelefonbuch von 1941. Es wird hier an einer Stelle beschrieben; die Industrietopographie zeigt es als ergänzende Ebene.'),
        ],
        'fr': [
            ('Couches temporelles du parc d’entreprises', 'Les couches temporelles côte à côte : les petits multiples montrent la densité relative des entreprises cellule par cellule, le graphique des arrondissements année par année. La grande carte de chaque année s’ouvre sous la première figure ; l’évolution entre deux années est calculée dans l’onglet Entreprises → Évolutions.'),
            ('Premières sociétés anonymes et leur survie', 'De 1906 à 1909, les bulletins statistiques municipaux publiaient le capital et le dividende de chaque société anonyme de Budapest. Nous avons recherché ces sociétés par leur nom dans les annuaires téléphoniques, registres d’entreprises et registres immobiliers ultérieurs. Leurs points s’affichent dans la couche 1906, avec la case à gauche.'),
            ('L’annuaire téléphonique des entreprises, 1941', 'Une seule source datée sur les entreprises subsiste pour les années de guerre : l’annuaire sélectif et payant de 1941. Il est décrit ici en un seul endroit ; la topographie industrielle le montre comme couche complémentaire.'),
        ],
    },
    'cegek-valtozasok': {
        'hu': [
            ('Évpárok', 'A bal oldalon vagy a felső évsávon választott két év között cellánként mérjük, hol nőtt és hol csökkent a cégek súlya a városi átlaghoz képest. Az első ábra gyakori évpárokat mutat egymás mellett, a második a városi szintű arányokat; az idősíkok állapota a Cégállomány fülön látható.'),
            ('Közjegyzői okiratok, 1920–1944', 'Az okiratsor nem állapotot, hanem változást rögzít: minden okirat egy cégjegyző bejelentése egy cégnél. Évenként összesítve kirajzolja az alapítási hullámokat és a vezetőcseréket; a bal oldali kapcsolóval nyitható meg.'),
        ],
        'en': [
            ('Pairs of years', 'Between the two years chosen on the left or in the year bar above, we measure cell by cell where the weight of firms rose or fell relative to the city average. The first figure shows common pairs of years side by side, the second the city-wide shares; the state of each time layer is on the Firm stock tab.'),
            ('Notarial deeds, 1920–1944', 'The series of deeds records change, not a state: each deed is a signatory’s registration with a firm. Summed by year, it traces the waves of foundations and changes of management; it opens with the switch on the left.'),
        ],
        'de': [
            ('Jahrespaare', 'Zwischen den links oder in der Jahresleiste oben gewählten zwei Jahren messen wir Zelle für Zelle, wo das Gewicht der Firmen gegenüber dem städtischen Durchschnitt stieg oder sank. Die erste Abbildung zeigt häufige Jahrespaare nebeneinander, die zweite die stadtweiten Anteile; den Stand der Zeitschichten zeigt der Reiter Firmenbestand.'),
            ('Notariatsurkunden, 1920–1944', 'Die Urkundenreihe hält Veränderung fest, keinen Zustand: Jede Urkunde ist die Anmeldung eines Zeichnungsberechtigten bei einer Firma. Jährlich summiert zeichnet sie die Gründungswellen und Leitungswechsel nach; sie öffnet sich über den Schalter links.'),
        ],
        'fr': [
            ('Paires d’années', 'Entre les deux années choisies à gauche ou dans la barre des années ci-dessus, nous mesurons cellule par cellule où le poids des entreprises a augmenté ou diminué par rapport à la moyenne de la ville. La première figure montre des paires d’années courantes côte à côte, la seconde les parts à l’échelle de la ville ; l’état de chaque couche temporelle figure dans l’onglet Parc d’entreprises.'),
            ('Actes notariés, 1920–1944', 'La série des actes enregistre un changement, non un état : chaque acte est la déclaration d’un signataire auprès d’une entreprise. Additionnée par année, elle dessine les vagues de fondations et les changements de direction ; elle s’ouvre avec l’interrupteur à gauche.'),
        ],
    },
}
