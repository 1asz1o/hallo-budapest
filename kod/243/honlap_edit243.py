import re
T={
'hu':dict(
 h4='Nyári és téli lakcímek a telefonkönyvekben, 1906–1950', key7='"7. ábra. Mely ágazatok emberei voltak háztulajdonosok?": "reszl"', pre='8. ábra. ',
 alt='Nyári címek kötetenként és budai városrészenként', img='img/243_nyari_lakcimek.png',
 cap='Nyári és téli lakcímek a telefonkönyvekben, 1906–1950. (a) Személyek és háztartások nyári címe övezetek szerint, kötetenként (n = 52, 187, 302, 398, 24). (b) A tizenkét leggyakoribb budai hegyvidéki városrész 1917-ben, 1929-ben és 1936-ban. A strandok, csónakházak, vendéglők és más szezonális üzemek (96 tétel) nincsenek benne. Forrás: budapesti telefonkönyvek 1906–1950 (Hungaricana).',
 ul=['<b>Hol?</b> A nyári címek 1906 és 1936 között 85–92%-ban Budán voltak, legtöbbször a Svábhegyen (1917: 33, 1929: 56, 1936: 67 cím), a Széchenyi-hegyen (1936: 44) és az Istenhegyen (26). Az elővárosok (Mátyásföld, Csillaghegy, Budatétény) súlya lassan nőtt (1936: 30 cím, 8%); a távolabbi nyaralóhelyek (Leányfalu, Pócsmegyer, Göd) a telefonkönyvben ritkák.',
     '<b>Honnan?</b> A téli cím 1917-ben 89%-ban, 1929-ben 84%-ban, 1936-ban 79%-ban a belső pesti kerületekben (IV–VIII.) volt, leggyakrabban a Lipótvárosban (V.) és a Terézvárosban (VI.). A téli és a nyári cím távolsága jellemzően 5–6 km.',
     '<b>Saját villa vagy bérlet?</b> Az 1929-es és 1936-os, házszámig azonosított 505 nyári címből 248 esik 40 m-en belül egy 1933-as ingatlan-címtárbeli házhoz. Ezek közül 101-nek a tulajdonosa máshol lakott Budapesten; 30 esetben a tulajdonos lakóhelye 60 m-en belül van az előfizető téli címétől, vagyis az előfizető nyáron valószínűleg a saját villájába költözött.',
     '<b>1945 után</b> a jelzés szinte eltűnik: 1947 és 1950 között a négy kötetben együtt 24 személy és 12 szezonális üzem (strand, csónakház, gyermeküdülő, kerthelyiség) ad meg nyári címet.'],
 acc='Pontosság: a 1632 jelölt tétel két független olvasatát (a feldolgozott szöveget és egy második OCR-t) összevetettük; ahol eltértek, és minden olyan tételtípusnál, ahol az egyezés is félrevezető lehetett (637 tétel), a lapképet néztük meg. 193 ismétlődő és 94 nem nyári sort töröltünk; 57 tétel csak az első olvasatból ismert. Az egyező tételekből vett 24 elemes szúrópróbában 22 nyári cím volt helyes; a két hibát és az ugyanilyen mintájú további tételeket kijavítottuk.',
 bullet_old='a pesti tulajdonosok sokszor a Terézvárosban laktak.</li>',
 bullet_new='a pesti tulajdonosok sokszor a Terézvárosban laktak. A telefonkönyvek nyári–téli jelzései ugyanezt a mintát mutatják 1906-tól 1936-ig: a nyári címek 85–92%-a budai, a téli címek 79–89%-a belső pesti (lásd a „Nyári és téli lakcímek” ábrát).</li>',
 terv_old='<p class="muted">Állapot: részben megvalósult – a villatulajdonosok kettős lakóhelye a Háztulajdon fülön (1933, „Budai második otthonok”); a telefonkönyvek nyári–téli jelzéseinek feldolgozása még hátravan.</p>',
 terv_new='<p class="muted">Állapot: megvalósult – Háztulajdon fül, „Budai második otthonok” és „Nyári és téli lakcímek a telefonkönyvekben, 1906–1950” (1906, 1917, 1929, 1936, 1947–1950). A két cím összekötése a térképen még hátravan.</p>'),
'en':dict(
 h4='Summer and winter addresses in the telephone directories, 1906–1950', key7='"Fig. 7. People of which sectors were home owners?": "reszl"', pre='Fig. 8. ',
 alt='Summer addresses by volume and by Buda neighbourhood', img='../img/243_nyari_lakcimek.png',
 cap='Summer and winter addresses in the telephone directories, 1906–1950. (a) Summer addresses of persons and households by zone, per volume (n = 52, 187, 302, 398, 24). (b) The twelve most frequent neighbourhoods of the Buda hills in 1917, 1929 and 1936. Lidos, boathouses, restaurants and other seasonal businesses (96 entries) are excluded. Labels in Hungarian. Source: Budapest telephone directories 1906–1950 (Hungaricana).',
 ul=['<b>Where?</b> Between 1906 and 1936, 85–92% of summer addresses were in Buda, most often on Svábhegy (1917: 33, 1929: 56, 1936: 67 addresses), Széchenyi-hegy (1936: 44) and Istenhegy (26). The suburbs (Mátyásföld, Csillaghegy, Budatétény) slowly gained weight (1936: 30 addresses, 8%); resorts further away (Leányfalu, Pócsmegyer, Göd) are rare in the directories.',
     '<b>From where?</b> The winter address lay in the inner Pest districts (IV–VIII) in 89% of cases in 1917, 84% in 1929 and 79% in 1936, most often in Lipótváros (V) and Terézváros (VI). Winter and summer addresses were typically 5–6 km apart.',
     '<b>Own villa or rented?</b> Of the 505 summer addresses of 1929 and 1936 located to the house number, 248 lie within 40 m of a house in the 1933 property directory. For 101 of these the owner lived elsewhere in Budapest; in 30 cases the owner’s residence lies within 60 m of the subscriber’s winter address, so the subscriber most likely moved to his own villa for the summer.',
     '<b>After 1945</b> the mark almost disappears: between 1947 and 1950 the four volumes together list summer addresses for 24 persons and 12 seasonal businesses (lido, boathouse, children’s holiday home, garden restaurant).'],
 acc='Accuracy: the two independent readings of the 1,632 candidate entries (the processed text and a second OCR) were compared; where they differed, and for every entry type where agreement could also be misleading (637 entries), the page image was checked. 193 duplicate and 94 non-summer lines were removed; 57 entries are known from the first reading only. In a random check of 24 agreeing entries, 22 summer addresses were correct; the two errors and further entries with the same pattern were corrected.',
 bullet_old='the Pest owners often lived in Terézváros.</li>',
 bullet_new='the Pest owners often lived in Terézváros. The summer and winter marks in the telephone directories show the same pattern from 1906 to 1936: 85–92% of summer addresses were in Buda, 79–89% of winter addresses in inner Pest (see the figure “Summer and winter addresses”).</li>',
 terv_old='<p class="muted">Status: partly done – the dual residences of villa owners are on the House ownership tab (1933, “Second homes in Buda”); the summer and winter marks in the telephone directories are still to be processed.</p>',
 terv_new='<p class="muted">Status: done – House ownership tab, “Second homes in Buda” and “Summer and winter addresses in the telephone directories, 1906–1950” (1906, 1917, 1929, 1936, 1947–1950). Linking the two addresses on the map is still to come.</p>'),
'de':dict(
 h4='Sommer- und Winteradressen in den Telefonbüchern, 1906–1950', key7='"Abb. 7. Menschen welcher Branchen waren Hauseigentümer?": "reszl"', pre='Abb. 8. ',
 alt='Sommeradressen nach Band und Budaer Stadtteil', img='../img/243_nyari_lakcimek.png',
 cap='Sommer- und Winteradressen in den Telefonbüchern, 1906–1950. (a) Sommeradressen von Personen und Haushalten nach Zone und Band (n = 52, 187, 302, 398, 24). (b) Die zwölf häufigsten Stadtteile der Budaer Berge 1917, 1929 und 1936. Strandbäder, Bootshäuser, Gaststätten und andere Saisonbetriebe (96 Einträge) sind nicht enthalten. Beschriftung ungarisch. Quelle: Budapester Telefonbücher 1906–1950 (Hungaricana).',
 ul=['<b>Wo?</b> Zwischen 1906 und 1936 lagen 85–92 % der Sommeradressen in Buda, am häufigsten auf dem Schwabenberg/Svábhegy (1917: 33, 1929: 56, 1936: 67 Adressen), dem Széchenyi-Berg (1936: 44) und dem Istenhegy (26). Die Vororte (Mátyásföld, Csillaghegy, Budatétény) gewannen langsam an Gewicht (1936: 30 Adressen, 8 %); entferntere Sommerfrischen (Leányfalu, Pócsmegyer, Göd) sind in den Telefonbüchern selten.',
     '<b>Woher?</b> Die Winteradresse lag 1917 zu 89 %, 1929 zu 84 % und 1936 zu 79 % in den inneren Pester Bezirken (IV–VIII), am häufigsten in der Leopoldstadt (V.) und der Theresienstadt (VI.). Winter- und Sommeradresse lagen meist 5–6 km auseinander.',
     '<b>Eigene Villa oder Miete?</b> Von den 505 bis auf die Hausnummer verorteten Sommeradressen von 1929 und 1936 liegen 248 im Umkreis von 40 m um ein Haus des Immobilienverzeichnisses 1933. Bei 101 davon wohnte der Eigentümer anderswo in Budapest; in 30 Fällen liegt sein Wohnort weniger als 60 m von der Winteradresse des Teilnehmers entfernt – der Teilnehmer zog im Sommer also wahrscheinlich in die eigene Villa.',
     '<b>Nach 1945</b> verschwindet der Vermerk fast ganz: 1947–1950 nennen die vier Bände zusammen Sommeradressen für 24 Personen und 12 Saisonbetriebe (Strandbad, Bootshaus, Kinderferienheim, Gartenlokal).'],
 acc='Genauigkeit: Die zwei unabhängigen Lesungen der 1632 Kandidateneinträge (der verarbeitete Text und eine zweite OCR) wurden verglichen; wo sie abwichen und bei allen Eintragstypen, bei denen auch die Übereinstimmung täuschen konnte (637 Einträge), wurde das Seitenbild geprüft. 193 doppelte und 94 Nicht-Sommer-Zeilen wurden entfernt; 57 Einträge sind nur aus der ersten Lesung bekannt. In einer Stichprobe von 24 übereinstimmenden Einträgen waren 22 Sommeradressen richtig; die zwei Fehler und weitere Einträge mit demselben Muster wurden korrigiert.',
 bullet_old='die Pester Eigentümer wohnten oft in der Theresienstadt.</li>',
 bullet_new='die Pester Eigentümer wohnten oft in der Theresienstadt. Die Sommer- und Winter-Vermerke der Telefonbücher zeigen von 1906 bis 1936 dasselbe Muster: 85–92 % der Sommeradressen lagen in Buda, 79–89 % der Winteradressen in der inneren Pester Stadt (siehe Abbildung „Sommer- und Winteradressen“).</li>',
 terv_old='<p class="muted">Stand: teilweise umgesetzt – die doppelten Wohnsitze der Villenbesitzer stehen im Reiter Hausbesitz (1933, „Zweitwohnsitze in Buda“); die Sommer- und Winter-Vermerke der Telefonbücher sind noch auszuwerten.</p>',
 terv_new='<p class="muted">Stand: umgesetzt – Reiter Hausbesitz, „Zweitwohnsitze in Buda“ und „Sommer- und Winteradressen in den Telefonbüchern, 1906–1950“ (1906, 1917, 1929, 1936, 1947–1950). Die Verbindung der beiden Adressen auf der Karte steht noch aus.</p>'),
'fr':dict(
 h4='Adresses d’été et d’hiver dans les annuaires, 1906–1950', key7='"Fig. 7. Les gens de quels secteurs étaient propriétaires ?": "reszl"', pre='Fig. 8. ',
 alt='Adresses d’été par volume et par quartier de Buda', img='../img/243_nyari_lakcimek.png',
 cap='Adresses d’été et d’hiver dans les annuaires téléphoniques, 1906–1950. (a) Adresses d’été des personnes et ménages par zone et par volume (n = 52, 187, 302, 398, 24). (b) Les douze quartiers des collines de Buda les plus fréquents en 1917, 1929 et 1936. Plages, hangars à bateaux, restaurants et autres établissements saisonniers (96 entrées) exclus. Libellés en hongrois. Source : annuaires téléphoniques de Budapest 1906–1950 (Hungaricana).',
 ul=['<b>Où ?</b> Entre 1906 et 1936, 85 à 92 % des adresses d’été étaient à Buda, le plus souvent au Svábhegy (1917 : 33, 1929 : 56, 1936 : 67 adresses), au mont Széchenyi (1936 : 44) et à l’Istenhegy (26). Les banlieues (Mátyásföld, Csillaghegy, Budatétény) ont lentement gagné du poids (1936 : 30 adresses, 8 %) ; les villégiatures plus lointaines (Leányfalu, Pócsmegyer, Göd) sont rares dans les annuaires.',
     '<b>D’où ?</b> L’adresse d’hiver se trouvait dans les arrondissements centraux de Pest (IV–VIII) dans 89 % des cas en 1917, 84 % en 1929 et 79 % en 1936, le plus souvent à Lipótváros (V) et Terézváros (VI). Les deux adresses étaient généralement distantes de 5 à 6 km.',
     '<b>Villa propre ou location ?</b> Sur les 505 adresses d’été de 1929 et 1936 localisées au numéro, 248 se trouvent à moins de 40 m d’une maison du répertoire immobilier de 1933. Pour 101 d’entre elles, le propriétaire habitait ailleurs à Budapest ; dans 30 cas son domicile est à moins de 60 m de l’adresse d’hiver de l’abonné : celui-ci s’installait donc probablement l’été dans sa propre villa.',
     '<b>Après 1945</b>, la mention disparaît presque : de 1947 à 1950, les quatre volumes réunis donnent une adresse d’été pour 24 personnes et 12 établissements saisonniers (plage, hangar à bateaux, colonie de vacances, restaurant-jardin).'],
 acc='Précision : les deux lectures indépendantes des 1 632 entrées candidates (le texte traité et un second OCR) ont été comparées ; lorsqu’elles divergeaient, et pour tous les types d’entrées où l’accord pouvait aussi tromper (637 entrées), l’image de la page a été vérifiée. 193 lignes en double et 94 lignes sans adresse d’été ont été supprimées ; 57 entrées ne sont connues que par la première lecture. Dans un contrôle aléatoire de 24 entrées concordantes, 22 adresses d’été étaient justes ; les deux erreurs et d’autres entrées du même type ont été corrigées.',
 bullet_old='les propriétaires de Pest habitaient souvent à Terézváros.</li>',
 bullet_new='les propriétaires de Pest habitaient souvent à Terézváros. Les mentions été/hiver des annuaires montrent le même schéma de 1906 à 1936 : 85 à 92 % des adresses d’été à Buda, 79 à 89 % des adresses d’hiver dans le centre de Pest (voir la figure « Adresses d’été et d’hiver »).</li>',
 terv_old='<p class="muted">État : partiellement réalisé – la double résidence des propriétaires de villas figure dans l’onglet Propriété immobilière (1933, « Résidences secondaires à Buda ») ; les mentions été/hiver des annuaires restent à traiter.</p>',
 terv_new='<p class="muted">État : réalisé – onglet Propriété immobilière, « Résidences secondaires à Buda » et « Adresses d’été et d’hiver dans les annuaires, 1906–1950 » (1906, 1917, 1929, 1936, 1947–1950). La liaison des deux adresses sur la carte reste à faire.</p>'),
}
for L,t in T.items():
    s=open(f'new/{L}.html',encoding='utf-8').read()
    n0=len(s)
    # 1) figure block after 048_abra3 caption
    i=s.find('048_abra3_agazatok_haztulajdon.png'); assert i>0
    j=s.find('</p>',i)+4
    block=(f'\n   <h4>{t["h4"]}</h4><img src="{t["img"]}" alt="{t["alt"]}"><p class="abraal">{t["cap"]}</p>'
           f'\n   <ul>'+''.join(f'<li>{x}</li>' for x in t['ul'])+'</ul>'
           f'\n   <p class="muted">{t["acc"]}</p>')
    s=s[:j]+block+s[j:]
    # 2) mapping key
    assert s.count(t['key7'])==1, (L,'key7',s.count(t['key7']))
    s=s.replace(t['key7'], t['key7']+f', "{t["pre"]}{t["h4"]}": "reszl"')
    # 3) bullet
    assert s.count(t['bullet_old'])==1,(L,'bullet',s.count(t['bullet_old']))
    s=s.replace(t['bullet_old'],t['bullet_new'])
    # 4) planned status
    assert s.count(t['terv_old'])==1,(L,'terv',s.count(t['terv_old']))
    s=s.replace(t['terv_old'],t['terv_new'])
    open(f'new/{L}.html','w',encoding='utf-8').write(s)
    print(L,n0,len(s))
