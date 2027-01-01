# H007 – a honlap szövegeinek frissítése az 1942→1933 kapcsolás javítása után (4 nyelv × nyilvános/belső), pontos csere darabszám-ellenőrzéssel.
# A nyilvános változatból a bennmaradt munkaszám („(172b)”) is kikerül. Az angol/német/francia oldalon fordítatlanul maradt magyar
# „Időzítés” pontot lefordítjuk.
import sys, shutil, os
S, RACS = sys.argv[1], sys.argv[2]
HU_LI = '<li><b>Időzítés</b> (részletesen az évsáv 1938-as gombjával): az 1938-as címtár alapján eldönthető 3 229 váltásból 58% az 1937 utáni négy-öt évre esik, vagyis a második szakasz gyorsabb; kerületenként 53% (VI.) és 62% (X.) között.</li>'
R = {'': [
  ('13 346 került házszám pontossággal térképre, 11 498 kapcsolódik az 1933-as címtár egy házához', '12 963 került házszám pontossággal térképre, ezek közül 10 022 kapcsolódik biztosan (egy az egyhez) az 1933-as címtár egy házához', 1),
  ('Összesen 11 498 ház kapcsolódik a két kötet között: 11 289 azonos helyrajzi szám, 858 azonos helyrajzi főszám és utca, 693 azonos telekkönyvi betét és utca, 492 azonos cím alapján',
   'Összesen 11 617 tétel kapcsolódik biztosan (egy 1933-as házhoz egy 1942-es tétel): 10 635 azonos helyrajzi szám, 174 azonos helyrajzi főszám és utca, 643 azonos telekkönyvi betét és utca, 165 azonos cím alapján; ebből 10 022 van házszám pontossággal térképen. Ahol egy 1933-as házhoz több 1942-es tétel tartozik (többnyire telekosztás), csak az egyező helyrajzi számú számít (1 271 tétel bizonytalan kapcsolatú)', 1),
  ('<b>A házak kb. fele cserélt tulajdonost</b> (49%) kilenc év alatt; a legmagasabb a X. (55%), a III. és II. kerületben (52%, 51%), a legalacsonyabb a IV., VI. és VIII. kerületben (44%).',
   '<b>A házak 44%-a cserélt tulajdonost</b> kilenc év alatt; kerületenként 41% (VIII.) és 46% (IX.) között, a különbségek tehát kicsik.', 1),
  ('magánszemélytől céghez 364, cégtől magánszemélyhez 378 ház került; magántulajdonból közületi (főleg fővárosi és állami) tulajdonba 320.', 'magánszemélytől céghez 299, cégtől magánszemélyhez 279 ház került; magántulajdonból közületi (főleg fővárosi és állami) tulajdonba 249.', 1),
  ('eldönthető 3 229 váltásból 58% az 1937 utáni', 'eldönthető 2 618 váltásból 56% az 1937 utáni', 2),
  ('kerületenként 53% (VI.) és 62% (X.) között', 'kerületenként 53% (VI.) és 59% (IV.) között', 2),
  ('1937 után váltott gazdát, a fordított irányúak csak 29%-a', '1937 után váltott gazdát, a fordított irányúak csak 31%-a', 2),
  ('(3 291 eset)', '(2 422 eset)', 1),
  ('az 1933→1942 között kapcsolt 11 498 ház', 'az 1933→1942 között biztosan kapcsolt 10 022 ház', 1),
  ('lift 2 063, központi fűtés 971 házban', 'lift 2 000, központi fűtés 945 házban', 1),
  ('összesen 943 ház adómentessége', 'összesen 906 ház adómentessége', 1),
  ('11 498 ház kapcsolva 1933-hoz', '10 022 ház biztosan kapcsolva 1933-hoz', 1),
  ('1933–1937 között 20%-ban, 1937–1942 között 25%-ban', '1933–1937 között 19%-ban, 1937–1942 között 24%-ban', 1),
  ('4 079 ház 6,4–7,1%-a, az 1931–1942 között azonosítható 9 871 ház 6,6–7,7%-a', '4 041 ház 6,4–7,2%-a, az 1931–1942 között azonosítható 9 811 ház 6,5–7,6%-a', 1),
  ('a cégtulajdonú házak 7–11%-át', 'a cégtulajdonú házak 8–11%-át', 1)],
 'en/': [
  (HU_LI, '<li><b>Timing</b> (in detail with the 1938 button of the year bar): of the 2,618 changes datable from the 1938 directory, 56% fall in the four to five years after 1937, so the second phase is faster; by district between 53% (VI) and 59% (IV).</li>', 1),
  ('13,346 were mapped to the house number, 11,498 are linked to a house of the 1933 directory', '12,963 were mapped to the house number, of which 10,022 are securely (one-to-one) linked to a house of the 1933 directory', 1),
  ('In total 11,498 houses are linked between the two volumes: 11,289 by identical cadastral lot number, 858 by identical main lot number and street, 693 by identical land-register entry and street, 492 by identical address',
   'In total 11,617 entries are securely linked (one 1942 entry per 1933 house): 10,635 by identical cadastral lot number, 174 by identical main lot number and street, 643 by identical land-register entry and street, 165 by identical address; 10,022 of them are mapped to the house number. Where a 1933 house corresponds to several 1942 entries (mostly subdivided plots), only the entry with the matching lot number counts (1,271 entries have an uncertain link)', 1),
  ('<b>About half of the houses changed owner</b> (49%) in nine years; highest in District X (55%), III and II (52%, 51%), lowest in IV, VI and VIII (44%).',
   '<b>44% of the houses changed owner</b> in nine years; by district between 41% (VIII) and 46% (IX), so the differences are small.', 1),
  ('364 houses passed from private persons to companies and 378 from companies to private persons; 320 from', '299 houses passed from private persons to companies and 279 from companies to private persons; 249 from', 1),
  ('Of the 3,229 decidable changes, 58% fall', 'Of the 2,618 decidable changes, 56% fall', 1),
  ('between 53% (VI) and 62% (X)', 'between 53% (VI) and 59% (IV)', 1),
  ('against only 29% in the opposite direction', 'against only 31% in the opposite direction', 1),
  ('only 29% of those in the opposite direction', 'only 31% of those in the opposite direction', 1),
  ('(3,291 cases)', '(2,422 cases)', 1),
  ('based on the 11,498 houses linked between 1933 and 1942', 'based on the 10,022 houses securely linked between 1933 and 1942', 1),
  ('2,063 houses have a lift, 971 central heating', '2,000 houses have a lift, 945 central heating', 1),
  ('tax exemption of 943 houses', 'tax exemption of 906 houses', 1),
  ('11,498 houses linked to 1933', '10,022 houses securely linked to 1933', 1),
  ('20% between 1933 and 1937, and 25% between 1937 and 1942', '19% between 1933 and 1937, and 24% between 1937 and 1942', 1),
  ('Of the 4,079 houses identifiable in all four volumes, 6.4–7.1% were company-owned, and 6.6–7.7% of the 9,871 houses', 'Of the 4,041 houses identifiable in all four volumes, 6.4–7.2% were company-owned, and 6.5–7.6% of the 9,811 houses', 1),
  ('held 7–11% of company-owned', 'held 8–11% of company-owned', 1)],
 'de/': [
  (HU_LI, '<li><b>Datierung</b> (ausführlich über die Schaltfläche 1938 der Jahresleiste): von den 2.618 anhand des Verzeichnisses von 1938 datierbaren Wechseln fallen 56 % in die vier bis fünf Jahre nach 1937, die zweite Phase ist also schneller; nach Bezirken zwischen 53 % (VI.) und 59 % (IV.).</li>', 1),
  ('13.346 hausnummerngenau kartiert, 11.498 mit einem Haus des Verzeichnisses von 1933 verknüpft', '12.963 hausnummerngenau kartiert, davon 10.022 sicher (eins zu eins) mit einem Haus des Verzeichnisses von 1933 verknüpft', 1),
  ('Insgesamt 11.498 Häuser sind zwischen beiden Bänden verknüpft: 11.289 über gleiche Katasternummer, 858 über gleiche Hauptnummer und Straße, 693 über gleiche Grundbuchnummer und Straße, 492 über gleiche Adresse',
   'Insgesamt 11.617 Einträge sind sicher verknüpft (ein Eintrag von 1942 je Haus von 1933): 10.635 über gleiche Katasternummer, 174 über gleiche Hauptnummer und Straße, 643 über gleiche Grundbuchnummer und Straße, 165 über gleiche Adresse; davon 10.022 hausnummerngenau kartiert. Entsprechen einem Haus von 1933 mehrere Einträge von 1942 (meist geteilte Grundstücke), zählt nur der mit übereinstimmender Katasternummer (1.271 Einträge unsicher verknüpft)', 1),
  ('<b>Etwa die Hälfte der Häuser wechselte den Eigentümer</b> (49 %) in neun Jahren; am höchsten im X. (55 %), III. und II. Bezirk (52 %, 51 %), am niedrigsten im IV., VI. und VIII. (44 %).',
   '<b>44 % der Häuser wechselten den Eigentümer</b> in neun Jahren; nach Bezirken zwischen 41 % (VIII.) und 46 % (IX.), die Unterschiede sind also gering.', 1),
  ('364 Häuser gingen von Privatpersonen an Firmen, 378 von Firmen an Privatpersonen; 320 von', '299 Häuser gingen von Privatpersonen an Firmen, 279 von Firmen an Privatpersonen; 249 von', 1),
  ('Von 3.229 entscheidbaren Wechseln fallen 58 %', 'Von 2.618 entscheidbaren Wechseln fallen 56 %', 1),
  ('zwischen 53 % (VI.) und 62 % (X.)', 'zwischen 53 % (VI.) und 59 % (IV.)', 1),
  ('in umgekehrter Richtung nur 29 %', 'in umgekehrter Richtung nur 31 %', 2),
  ('(3.291 Fälle)', '(2.422 Fälle)', 1),
  ('auf den 11.498 zwischen 1933 und 1942 verknüpften Häusern', 'auf den 10.022 zwischen 1933 und 1942 sicher verknüpften Häusern', 1),
  ('2.063 Häuser haben einen Aufzug, 971 Zentralheizung', '2.000 Häuser haben einen Aufzug, 945 Zentralheizung', 1),
  ('Steuerbefreiung von 943 Häusern', 'Steuerbefreiung von 906 Häusern', 1),
  ('11.498 Häuser mit 1933 verknüpft', '10.022 Häuser sicher mit 1933 verknüpft', 1),
  ('zwischen 1933 und 1937 in 20 % und zwischen 1937 und 1942 in 25 %', 'zwischen 1933 und 1937 in 19 % und zwischen 1937 und 1942 in 24 %', 1),
  ('Von den 4.079 in allen vier Bänden identifizierbaren Häusern waren 6,4–7,1 % in Firmenbesitz, von den 9.871 zwischen 1931 und 1942 identifizierbaren 6,6–7,7 %',
   'Von den 4.041 in allen vier Bänden identifizierbaren Häusern waren 6,4–7,2 % in Firmenbesitz, von den 9.811 zwischen 1931 und 1942 identifizierbaren 6,5–7,6 %', 1),
  ('besaßen 7–11 %', 'besaßen 8–11 %', 1)],
 'fr/': [
  (HU_LI, '<li><b>Datation</b> (en détail avec le bouton 1938 de la barre des années) : sur 2 618 changements datables d’après le répertoire de 1938, 56 % tombent dans les quatre à cinq années après 1937 : la seconde phase est plus rapide ; selon l’arrondissement entre 53 % (VI) et 59 % (IV).</li>', 1),
  ('13 346 cartographiées au numéro, 11 498 reliées à une maison du répertoire de 1933', '12 963 cartographiées au numéro, dont 10 022 reliées de façon sûre (une pour une) à une maison du répertoire de 1933', 1),
  ('Au total 11 498 maisons sont reliées entre les deux volumes : 11 289 par numéro cadastral identique, 858 par numéro principal et rue, 693 par livre foncier et rue, 492 par adresse',
   'Au total 11 617 entrées sont reliées de façon sûre (une entrée de 1942 par maison de 1933) : 10 635 par numéro cadastral identique, 174 par numéro principal et rue, 643 par livre foncier et rue, 165 par adresse ; 10 022 d’entre elles sont cartographiées au numéro. Lorsqu’une maison de 1933 correspond à plusieurs entrées de 1942 (surtout des parcelles divisées), seule celle au numéro cadastral concordant compte (1 271 entrées au lien incertain)', 1),
  ('<b>Environ la moitié des maisons ont changé de propriétaire</b> (49 %) en neuf ans ; le plus dans le Xe (55 %), le IIIe et le IIe (52 %, 51 %), le moins dans les IVe, VIe et VIIIe (44 %).',
   '<b>44 % des maisons ont changé de propriétaire</b> en neuf ans ; selon l’arrondissement entre 41 % (VIIIe) et 46 % (IXe), les écarts sont donc faibles.', 1),
  ('364 maisons sont passées de particuliers à des entreprises et 378 d’entreprises à des particuliers ; 320 de', '299 maisons sont passées de particuliers à des entreprises et 279 d’entreprises à des particuliers ; 249 de', 1),
  ('Sur 3 229 changements datables, 58 %', 'Sur 2 618 changements datables, 56 %', 1),
  ('entre 53 % (VI) et 62 % (X)', 'entre 53 % (VI) et 59 % (IV)', 1),
  ('contre 29 % seulement dans le sens inverse', 'contre 31 % seulement dans le sens inverse', 1),
  ('contre 29 % dans le sens inverse', 'contre 31 % dans le sens inverse', 1),
  ('(3 291 cas)', '(2 422 cas)', 1),
  ('sur les 11 498 maisons reliées entre 1933 et 1942', 'sur les 10 022 maisons reliées de façon sûre entre 1933 et 1942', 1),
  ('2 063 maisons ont un ascenseur, 971 le chauffage central', '2 000 maisons ont un ascenseur, 945 le chauffage central', 1),
  ('exonération fiscale de 943 maisons', 'exonération fiscale de 906 maisons', 1),
  ('11 498 maisons reliées à 1933', '10 022 maisons reliées de façon sûre à 1933', 1),
  ('20 % entre 1933 et 1937 et 25 % entre 1937 et 1942', '19 % entre 1933 et 1937 et 24 % entre 1937 et 1942', 1),
  ('Sur les 4 079 maisons identifiables dans les quatre volumes, 6,4–7,1 % appartenaient à des sociétés, et 6,6–7,7 % des 9 871 maisons',
   'Sur les 4 041 maisons identifiables dans les quatre volumes, 6,4–7,2 % appartenaient à des sociétés, et 6,5–7,6 % des 9 811 maisons', 1),
  ('détenaient 7–11 %', 'détenaient 8–11 %', 1)]}
for d in ('hallo-budapest', 'hallo-budapest_belso'):
    for l, L in R.items():
        f = f'{S}/{d}/{l}index.html'; s = open(f, encoding='utf-8').read()
        for a, b, n in L:
            c = s.count(a)
            assert c == n, (f, a[:70], c); s = s.replace(a, b)
        if d == 'hallo-budapest':
            assert s.count(' (172b)') == 1, f; s = s.replace(' (172b)', '')
        else:
            assert s.count('(172b)') == 1, f; s = s.replace('(172b)', '(172b; H007)')
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
    if os.path.isdir(f'{S}/{d}/data/racs'):
        for m in ('50', '100', '200', '500', 'utca'): shutil.copy(f'{RACS}/haz42_{m}.json', f'{S}/{d}/data/racs/haz42_{m}.json')
