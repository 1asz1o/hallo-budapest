# 244 – a nyári/téli lakcím-blokk számainak frissítése a teljes lapképes ellenőrzés után (4 nyelv)
import shutil, sys
B = '/home/claude/site243/pub/'
R = {
'hu': [
 ('(n = 52, 181, 302, 398, 24)', '(n = 50, 169, 292, 382, 23)'),
 ('szezonális üzemek (94 tétel)', 'szezonális üzemek (87 tétel)'),
 ('1906 és 1936 között 87–92%-ban Budán voltak, legtöbbször a Svábhegyen (1917: 33, 1929: 56, 1936: 67 cím), a Széchenyi-hegyen (1936: 44) és az Istenhegyen (26)',
  '1906 és 1936 között 90–93%-ban Budán voltak, legtöbbször a Svábhegyen (1917: 31, 1929: 59, 1936: 72 cím), a Széchenyi-hegyen (1936: 45) és az Istenhegyen (27)'),
 ('(1936: 30 cím, 8%)', '(1936: 32 cím, 8%)'),
 ('1917-ben 88%-ban, 1929-ben 84%-ban, 1936-ban 79%-ban', '1917-ben 87,5%-ban, 1929-ben 84,8%-ban, 1936-ban 78,5%-ban'),
 ('házszámig azonosított 505 nyári címből 248 esik', 'házszámig azonosított 508 nyári címből 255 esik'),
 ('Ezek közül 101-nek a tulajdonosa máshol lakott Budapesten; 30 esetben', 'Ezek közül 109-nek a tulajdonosa máshol lakott Budapesten; 36 esetben'),
 ('együtt 24 személy és 12 szezonális üzem (strand, csónakház, gyermeküdülő, kerthelyiség)', 'együtt 23 személy és 9 szezonális üzem (strandfürdő, csónakház, gyermeküdülő, panzió, vendéglő)'),
 ('összevetettük; ahol eltértek, és minden olyan tételtípusnál, ahol az egyezés is félrevezető lehetett (646 tétel), a lapképet néztük meg. 201 ismétlődő és 94 nem nyári sort töröltünk; 57 tétel csak az első olvasatból ismert. Az egyező tételekből vett 24 elemes szúrópróbában 22 nyári cím volt helyes; a két hibát és az ugyanilyen mintájú további tételeket kijavítottuk.',
  'összevetettük, majd a végső adatkör minden tételét a lapképen is megnéztük, a nyári és a téli címet egyaránt. 240 ismétlődő és 103 nem nyári sort töröltünk. A megmaradt 1003 nyári címből 896-ot a lapkép alapján ellenőriztünk (ebből 470-et javítottunk); 107 tételnél a nyári sor a lapkép kivágatán nem látszik, ezek csak az első olvasatból ismertek.'),
],
'en': [
 ('(n = 52, 181, 302, 398, 24)', '(n = 50, 169, 292, 382, 23)'),
 ('seasonal businesses (94 entries)', 'seasonal businesses (87 entries)'),
 ('Between 1906 and 1936, 87–92% of summer addresses were in Buda, most often on Svábhegy (1917: 33, 1929: 56, 1936: 67 addresses), Széchenyi-hegy (1936: 44) and Istenhegy (26)',
  'Between 1906 and 1936, 90–93% of summer addresses were in Buda, most often on Svábhegy (1917: 31, 1929: 59, 1936: 72 addresses), Széchenyi-hegy (1936: 45) and Istenhegy (27)'),
 ('(1936: 30 addresses, 8%)', '(1936: 32 addresses, 8%)'),
 ('in 88% of cases in 1917, 84% in 1929 and 79% in 1936', 'in 87.5% of cases in 1917, 84.8% in 1929 and 78.5% in 1936'),
 ('Of the 505 summer addresses', 'Of the 508 summer addresses'),
 ('located to the house number, 248 lie', 'located to the house number, 255 lie'),
 ('For 101 of these the owner lived elsewhere in Budapest; in 30 cases', 'For 109 of these the owner lived elsewhere in Budapest; in 36 cases'),
 ('summer addresses for 24 persons and 12 seasonal businesses (lido, boathouse, children’s holiday home, garden restaurant)',
  'summer addresses for 23 persons and 9 seasonal businesses (lido, boathouse, children’s holiday home, guesthouse, restaurant)'),
 ('were compared; where they differed, and for every entry type where agreement could also be misleading (646 entries), the page image was checked. 201 duplicate and 94 non-summer lines were removed; 57 entries are known from the first reading only. In a random check of 24 agreeing entries, 22 summer addresses were correct; the two errors and further entries with the same pattern were corrected.',
  'were compared, and then every entry of the final dataset was also checked on the page image, both the summer and the winter address. 240 duplicate and 103 non-summer lines were removed. Of the remaining 1,003 summer addresses, 896 were checked on the page image (470 of them corrected); for 107 entries the summer line is not visible in the page crop, so they are known from the first reading only.'),
],
'de': [
 ('(n = 52, 181, 302, 398, 24)', '(n = 50, 169, 292, 382, 23)'),
 ('Saisonbetriebe (94 Einträge)', 'Saisonbetriebe (87 Einträge)'),
 ('lagen 87–92 % der Sommeradressen in Buda, am häufigsten auf dem Schwabenberg/Svábhegy (1917: 33, 1929: 56, 1936: 67 Adressen), dem Széchenyi-Berg (1936: 44) und dem Istenhegy (26)',
  'lagen 90–93 % der Sommeradressen in Buda, am häufigsten auf dem Schwabenberg/Svábhegy (1917: 31, 1929: 59, 1936: 72 Adressen), dem Széchenyi-Berg (1936: 45) und dem Istenhegy (27)'),
 ('(1936: 30 Adressen, 8 %)', '(1936: 32 Adressen, 8 %)'),
 ('1917 zu 88 %, 1929 zu 84 % und 1936 zu 79 %', '1917 zu 87,5 %, 1929 zu 84,8 % und 1936 zu 78,5 %'),
 ('Von den 505 bis auf die Hausnummer verorteten Sommeradressen von 1929 und 1936 liegen 248', 'Von den 508 bis auf die Hausnummer verorteten Sommeradressen von 1929 und 1936 liegen 255'),
 ('Bei 101 davon wohnte der Eigentümer anderswo in Budapest; in 30 Fällen', 'Bei 109 davon wohnte der Eigentümer anderswo in Budapest; in 36 Fällen'),
 ('Sommeradressen für 24 Personen und 12 Saisonbetriebe (Strandbad, Bootshaus, Kinderferienheim, Gartenlokal)',
  'Sommeradressen für 23 Personen und 9 Saisonbetriebe (Strandbad, Bootshaus, Kinderferienheim, Pension, Gaststätte)'),
 ('wurden verglichen; wo sie abwichen und bei allen Eintragstypen, bei denen auch die Übereinstimmung täuschen konnte (646 Einträge), wurde das Seitenbild geprüft. 201 doppelte und 94 Nicht-Sommer-Zeilen wurden entfernt; 57 Einträge sind nur aus der ersten Lesung bekannt. In einer Stichprobe von 24 übereinstimmenden Einträgen waren 22 Sommeradressen richtig; die zwei Fehler und weitere Einträge mit demselben Muster wurden korrigiert.',
  'wurden verglichen; danach wurde jeder Eintrag des endgültigen Datensatzes auch am Seitenbild geprüft, Sommer- wie Winteradresse. 240 doppelte und 103 Nicht-Sommer-Zeilen wurden entfernt. Von den verbleibenden 1003 Sommeradressen wurden 896 am Seitenbild geprüft (davon 470 korrigiert); bei 107 Einträgen ist die Sommerzeile im Bildausschnitt nicht sichtbar, sie sind nur aus der ersten Lesung bekannt.'),
],
'fr': [
 ('(n = 52, 181, 302, 398, 24)', '(n = 50, 169, 292, 382, 23)'),
 ('établissements saisonniers (94 entrées)', 'établissements saisonniers (87 entrées)'),
 ('Entre 1906 et 1936, 87 à 92 % des adresses d’été étaient à Buda, le plus souvent au Svábhegy (1917 : 33, 1929 : 56, 1936 : 67 adresses), au mont Széchenyi (1936 : 44) et à l’Istenhegy (26)',
  'Entre 1906 et 1936, 90 à 93 % des adresses d’été étaient à Buda, le plus souvent au Svábhegy (1917 : 31, 1929 : 59, 1936 : 72 adresses), au mont Széchenyi (1936 : 45) et à l’Istenhegy (27)'),
 ('(1936 : 30 adresses, 8 %)', '(1936 : 32 adresses, 8 %)'),
 ('dans 88 % des cas en 1917, 84 % en 1929 et 79 % en 1936', 'dans 87,5 % des cas en 1917, 84,8 % en 1929 et 78,5 % en 1936'),
 ('Sur les 505 adresses d’été de 1929 et 1936 localisées au numéro, 248 se trouvent', 'Sur les 508 adresses d’été de 1929 et 1936 localisées au numéro, 255 se trouvent'),
 ('Pour 101 d’entre elles, le propriétaire habitait ailleurs à Budapest ; dans 30 cas', 'Pour 109 d’entre elles, le propriétaire habitait ailleurs à Budapest ; dans 36 cas'),
 ('une adresse d’été pour 24 personnes et 12 établissements saisonniers (plage, hangar à bateaux, colonie de vacances, restaurant-jardin)',
  'une adresse d’été pour 23 personnes et 9 établissements saisonniers (plage, hangar à bateaux, colonie de vacances, pension, restaurant)'),
 ('ont été comparées ; lorsqu’elles divergeaient, et pour tous les types d’entrées où l’accord pouvait aussi tromper (646 entrées), l’image de la page a été vérifiée. 201 lignes en double et 94 lignes sans adresse d’été ont été supprimées ; 57 entrées ne sont connues que par la première lecture. Dans un contrôle aléatoire de 24 entrées concordantes, 22 adresses d’été étaient justes ; les deux erreurs et d’autres entrées du même type ont été corrigées.',
  'ont été comparées, puis chaque entrée du jeu final a aussi été vérifiée sur l’image de la page, l’adresse d’été comme celle d’hiver. 240 lignes en double et 103 lignes sans adresse d’été ont été supprimées. Sur les 1 003 adresses d’été restantes, 896 ont été vérifiées sur l’image (dont 470 corrigées) ; pour 107 entrées, la ligne d’été n’est pas visible dans l’extrait de page : elles ne sont connues que par la première lecture.'),
],
}
P = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
bad = 0
for L, pairs in R.items():
    f = B + P[L]; s = open(f, encoding='utf-8').read()
    for a, b in pairs:
        n = s.count(a)
        if n != 1:
            print('HIBA', L, n, a[:70]); bad += 1; continue
        s = s.replace(a, b)
    open(f, 'w', encoding='utf-8').write(s)
shutil.copy('/mnt/user-data/uploads/_admin_HUN/_claude_tmp_nyar/243_nyari_lakcimek.png', B + 'img/243_nyari_lakcimek.png')
print('hibák:', bad)
