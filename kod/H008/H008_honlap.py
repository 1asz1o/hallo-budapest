# H008 – honlap: a H008-as javítások számai (1926-os kapcsolás, 1942-es újrahelyezés és új időzítések, panel), valamint a
# forrásoldal fordítatlan magyar maradványai az angol, német és francia változatban. Pontos csere darabszám-ellenőrzéssel,
# 4 nyelv × nyilvános/belső; a rácsok másolása.
import sys, shutil, os
S, RACS = sys.argv[1], sys.argv[2]
HUP = '<p>Az I–X. kerület minden telke utcánként és házszámonként. Minden telekhez szerepel a tulajdonos neve és lakcíme, a telekkönyvi betét és a helyrajzi szám, a terület négyszögölben, az emeletszám és a pengőben kifejezett bérjövedelem. Ez a két világháború közti Budapest egyik legrészletesebb ingatlan-nyilvántartása; a többi kötet ehhez kapcsolódik ház szerint.</p>'
FORD = {'en/': ('<p>Every plot of districts I–X, street by street and house number by house number. For each plot the owner’s name and address, the land-register entry and the cadastral lot number, the area in square fathoms, the number of storeys and the rental income in pengő are given. It is one of the most detailed property registers of interwar Budapest; the other volumes are linked to it house by house.</p>',
                'On the website', 'e.g. ', ('November 1906', 'December 1949', 'December 1950')),
        'de/': ('<p>Jedes Grundstück der Bezirke I–X, nach Straße und Hausnummer. Zu jedem Grundstück sind Name und Wohnadresse des Eigentümers, Grundbucheinlage und Katasternummer, Fläche in Quadratklaftern, Geschosszahl und Mieteinnahme in Pengő angegeben. Es ist eines der detailliertesten Immobilienverzeichnisse des Budapest der Zwischenkriegszeit; die übrigen Bände sind hausweise damit verknüpft.</p>',
                'Auf der Website', 'z. B. ', ('November 1906', 'Dezember 1949', 'Dezember 1950')),
        'fr/': ('<p>Toutes les parcelles des arrondissements I–X, rue par rue et numéro par numéro. Pour chaque parcelle figurent le nom et l’adresse du propriétaire, l’inscription au livre foncier et le numéro cadastral, la superficie en toises carrées, le nombre d’étages et le revenu locatif en pengő. C’est l’un des registres immobiliers les plus détaillés du Budapest de l’entre-deux-guerres ; les autres volumes y sont reliés maison par maison.</p>',
                'Sur le site', 'p. ex. ', ('novembre 1906', 'décembre 1949', 'décembre 1950'))}
R = {'': [
  ('12 963 került házszám pontossággal térképre, ezek közül 10 022 kapcsolódik', '13 162 került házszám pontossággal térképre, ezek közül 10 038 kapcsolódik', 1),
  ('Összesen 11 617 tétel kapcsolódik biztosan (egy 1933-as házhoz egy 1942-es tétel): 10 635 azonos helyrajzi szám, 174 azonos helyrajzi főszám és utca, 643 azonos telekkönyvi betét és utca, 165 azonos cím alapján; ebből 10 022 van házszám pontossággal térképen.',
   'Összesen 11 633 tétel kapcsolódik biztosan (egy 1933-as házhoz egy 1942-es tétel): 10 635 azonos helyrajzi szám, 174 azonos helyrajzi főszám és utca, 643 azonos telekkönyvi betét és utca, 181 azonos cím alapján; ebből 10 038 van házszám pontossággal térképen.', 1),
  ('(1 271 tétel bizonytalan kapcsolatú)', '(1 310 tétel bizonytalan kapcsolatú)', 1),
  ('cégtől magánszemélyhez 279 ház került; magántulajdonból közületi (főleg fővárosi és állami) tulajdonba 249.', 'cégtől magánszemélyhez 280 ház került; magántulajdonból közületi (főleg fővárosi és állami) tulajdonba 251.', 1),
  ('eldönthető 2 618 váltásból', 'eldönthető 2 647 váltásból', 2), ('a fordított irányúak csak 31%-a', 'a fordított irányúak csak 30%-a', 2), ('(2 422 eset)', '(2 451 eset)', 1),
  ('biztosan kapcsolt 10 022 ház', 'biztosan kapcsolt 10 038 ház', 1), ('lift 2 000, központi fűtés 945 házban', 'lift 2 034, központi fűtés 963 házban', 1),
  ('összesen 906 ház adómentessége', 'összesen 931 ház adómentessége', 1), ('10 022 ház biztosan kapcsolva 1933-hoz', '10 038 ház biztosan kapcsolva 1933-hoz', 1),
  ('Biztosan kapcsolva az 1933-as házhoz: 7 132', 'Biztosan kapcsolva az 1933-as házhoz: 6 540', 1), ('1926 és 1933 között a kapcsolt házak 44%-a cserélt tulajdonost', '1926 és 1933 között a kapcsolt házak 41%-a cserélt tulajdonost', 1),
  ('4 041 ház 6,4–7,2%-a, az 1931–1942 között azonosítható 9 811 ház', '4 046 ház 6,4–7,1%-a, az 1931–1942 között azonosítható 9 823 ház', 1)],
 'en/': [
  ('12,963 were mapped to the house number, of which 10,022', '13,162 were mapped to the house number, of which 10,038', 1),
  ('In total 11,617 entries are securely linked (one 1942 entry per 1933 house): 10,635 by identical cadastral lot number, 174 by identical main lot number and street, 643 by identical land-register entry and street, 165 by identical address; 10,022 of them',
   'In total 11,633 entries are securely linked (one 1942 entry per 1933 house): 10,635 by identical cadastral lot number, 174 by identical main lot number and street, 643 by identical land-register entry and street, 181 by identical address; 10,038 of them', 1),
  ('(1,271 entries have an uncertain link)', '(1,310 entries have an uncertain link)', 1),
  ('279 from companies to private persons; 249 from', '280 from companies to private persons; 251 from', 1),
  ('of the 2,618 changes datable', 'of the 2,647 changes datable', 1), ('Of the 2,618 decidable changes', 'Of the 2,647 decidable changes', 1),
  ('against only 31% in the opposite direction', 'against only 30% in the opposite direction', 1), ('only 31% of those in the opposite direction', 'only 30% of those in the opposite direction', 1),
  ('(2,422 cases)', '(2,451 cases)', 1), ('based on the 10,022 houses', 'based on the 10,038 houses', 1), ('2,000 houses have a lift, 945 central heating', '2,034 houses have a lift, 963 central heating', 1),
  ('tax exemption of 906 houses', 'tax exemption of 931 houses', 1), ('10,022 houses securely linked to 1933', '10,038 houses securely linked to 1933', 1),
  ('Securely linked to the 1933 house: 7,132', 'Securely linked to the 1933 house: 6,540', 1), ('44% of the linked houses changed owner between 1926 and 1933', '41% of the linked houses changed owner between 1926 and 1933', 1),
  ('Of the 4,041 houses identifiable in all four volumes, 6.4–7.2% were company-owned, and 6.5–7.6% of the 9,811 houses', 'Of the 4,046 houses identifiable in all four volumes, 6.4–7.1% were company-owned, and 6.5–7.6% of the 9,823 houses', 1)],
 'de/': [
  ('12.963 hausnummerngenau kartiert, davon 10.022', '13.162 hausnummerngenau kartiert, davon 10.038', 1),
  ('Insgesamt 11.617 Einträge sind sicher verknüpft (ein Eintrag von 1942 je Haus von 1933): 10.635 über gleiche Katasternummer, 174 über gleiche Hauptnummer und Straße, 643 über gleiche Grundbuchnummer und Straße, 165 über gleiche Adresse; davon 10.022',
   'Insgesamt 11.633 Einträge sind sicher verknüpft (ein Eintrag von 1942 je Haus von 1933): 10.635 über gleiche Katasternummer, 174 über gleiche Hauptnummer und Straße, 643 über gleiche Grundbuchnummer und Straße, 181 über gleiche Adresse; davon 10.038', 1),
  ('(1.271 Einträge unsicher verknüpft)', '(1.310 Einträge unsicher verknüpft)', 1),
  ('279 von Firmen an Privatpersonen; 249 von', '280 von Firmen an Privatpersonen; 251 von', 1),
  ('von den 2.618 anhand', 'von den 2.647 anhand', 1), ('Von 2.618 entscheidbaren Wechseln', 'Von 2.647 entscheidbaren Wechseln', 1),
  ('in umgekehrter Richtung nur 31 %', 'in umgekehrter Richtung nur 30 %', 2), ('(2.422 Fälle)', '(2.451 Fälle)', 1),
  ('auf den 10.022 zwischen', 'auf den 10.038 zwischen', 1), ('2.000 Häuser haben einen Aufzug, 945 Zentralheizung', '2.034 Häuser haben einen Aufzug, 963 Zentralheizung', 1),
  ('Steuerbefreiung von 906 Häusern', 'Steuerbefreiung von 931 Häusern', 1), ('10.022 Häuser sicher mit 1933 verknüpft', '10.038 Häuser sicher mit 1933 verknüpft', 1),
  ('Sicher mit dem Haus von 1933 verknüpft: 7.132', 'Sicher mit dem Haus von 1933 verknüpft: 6.540', 1), ('44 % der verknüpften Häuser wechselten zwischen 1926 und 1933', '41 % der verknüpften Häuser wechselten zwischen 1926 und 1933', 1),
  ('Von den 4.041 in allen vier Bänden identifizierbaren Häusern waren 6,4–7,2 % in Firmenbesitz, von den 9.811', 'Von den 4.046 in allen vier Bänden identifizierbaren Häusern waren 6,4–7,1 % in Firmenbesitz, von den 9.823', 1)],
 'fr/': [
  ('12 963 cartographiées au numéro, dont 10 022', '13 162 cartographiées au numéro, dont 10 038', 1),
  ('Au total 11 617 entrées sont reliées de façon sûre (une entrée de 1942 par maison de 1933) : 10 635 par numéro cadastral identique, 174 par numéro principal et rue, 643 par livre foncier et rue, 165 par adresse ; 10 022 d’entre elles',
   'Au total 11 633 entrées sont reliées de façon sûre (une entrée de 1942 par maison de 1933) : 10 635 par numéro cadastral identique, 174 par numéro principal et rue, 643 par livre foncier et rue, 181 par adresse ; 10 038 d’entre elles', 1),
  ('(1 271 entrées au lien incertain)', '(1 310 entrées au lien incertain)', 1),
  ('279 d’entreprises à des particuliers ; 249 de', '280 d’entreprises à des particuliers ; 251 de', 1),
  ('sur 2 618 changements datables', 'sur 2 647 changements datables', 1), ('Sur 2 618 changements datables', 'Sur 2 647 changements datables', 1),
  ('contre 31 % seulement dans le sens inverse', 'contre 30 % seulement dans le sens inverse', 1), ('contre 31 % dans le sens inverse', 'contre 30 % dans le sens inverse', 1),
  ('(2 422 cas)', '(2 451 cas)', 1), ('sur les 10 022 maisons', 'sur les 10 038 maisons', 1), ('2 000 maisons ont un ascenseur, 945 le chauffage central', '2 034 maisons ont un ascenseur, 963 le chauffage central', 1),
  ('exonération fiscale de 906 maisons', 'exonération fiscale de 931 maisons', 1), ('10 022 maisons reliées de façon sûre à 1933', '10 038 maisons reliées de façon sûre à 1933', 1),
  ('Reliées avec certitude à la maison de 1933 : 7 132', 'Reliées avec certitude à la maison de 1933 : 6 540', 1), ('44 % des maisons reliées ont changé de propriétaire entre 1926 et 1933', '41 % des maisons reliées ont changé de propriétaire entre 1926 et 1933', 1),
  ('Sur les 4 041 maisons identifiables dans les quatre volumes, 6,4–7,2 % appartenaient à des sociétés, et 6,5–7,6 % des 9 811 maisons', 'Sur les 4 046 maisons identifiables dans les quatre volumes, 6,4–7,1 % appartenaient à des sociétés, et 6,5–7,6 % des 9 823 maisons', 1)]}
for l, (p, ah, pl, dat) in FORD.items():
    R[l] += [(HUP, p, 1), ('<dt>A honlapon</dt>', f'<dt>{ah}</dt>', 5), ('<dd>pl. ', f'<dd>{pl}', 2),
             ('<td>1906. november</td>', f'<td>{dat[0]}</td>', 2), ('<td>1949. december</td>', f'<td>{dat[1]}</td>', 2), ('<td>1950. december</td>', f'<td>{dat[2]}</td>', 2)]
for d in ('hallo-budapest', 'hallo-budapest_belso'):
    for l, L in R.items():
        f = f'{S}/{d}/{l}index.html'; s = open(f, encoding='utf-8').read()
        for a, b, n in L:
            c = s.count(a)
            assert c == n, (f, a[:70], c); s = s.replace(a, b)
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
    if os.path.isdir(f'{S}/{d}/data/racs'):
        for m in ('50', '100', '200', '500', 'utca'):
            for p in ('haz42', 'haz26'): shutil.copy(f'{RACS}/{p}_{m}.json', f'{S}/{d}/data/racs/{p}_{m}.json')
