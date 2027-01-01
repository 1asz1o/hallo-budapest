# k277_szovegek.py – 277: pontosított szövegek (rangvesztés, csúszás, gazdacsere helyett teljes magyarázat)
# Mindegyik tétel: (régi, új). A K257-szakasz tételei a lapon, a mentett szövegjavítás o és uj mezőjében is cserélődnek.

TUL_HU = ('<li><b>A tulajdonosváltás nem rontotta a ház helyét a bérjövedelem-rangsorban.</b> '
  'A változatlan tulajdonú házakhoz mérve, azonos 1933-as ötöd, környék, adómentesség, méret és felszereltség mellett '
  'a házastárshoz vagy azonos vezetéknevű új tulajdonoshoz került házak percentilis-helye 0,80 ponttal (95%-os intervallum: −0,02 – 1,63), '
  'a más család tulajdonába került házaké 0,42 ponttal (−0,16 – 0,99) változott kedvezőbben, '
  'azoké pedig, amelyeknek 1933-ban vagy 1942-ben cég vagy közület volt a tulajdonosa, 0,02 ponttal (−0,82 – 0,78) kedvezőtlenebbül. '
  'Mindhárom eltérés egy percentilispontnál kisebb, és egyik intervallum sem zárja ki a nullát. '
  'A mutató a ház bérjövedelmét, vagyis a lakók által fizetett bért méri; a tulajdonos vagyoni veszteségéről, '
  'például egy kényszerű eladás vételáráról nem mond semmit. Azt, hogy az 1938 előtti és utáni tulajdonosváltások hatása eltér-e, nem vizsgáltuk.</li>')
TUL_EN = ('<li><b>A change of owner did not worsen a house’s position in the rental-income ranking.</b> '
  'Compared with houses whose owner did not change, and with the 1933 fifth, neighbourhood, tax exemption, size and amenities held equal, '
  'the percentile position of houses that passed to a spouse or to a new owner with the same surname changed 0.80 points more favourably (95% interval: −0.02 to 1.63), '
  'that of houses that passed to another family 0.42 points more favourably (−0.16 to 0.99), '
  'and that of houses owned by a company or public body in 1933 or 1942 0.02 points less favourably (−0.82 to 0.78). '
  'All three differences are smaller than one percentile point, and none of the intervals excludes zero. '
  'The measure is the house’s rental income, that is, the rent paid by its residents; it says nothing about the owner’s financial loss, '
  'such as the price obtained in a forced sale. Whether owner changes before and after 1938 differed in effect was not examined.</li>')
TUL_DE = ('<li><b>Ein Eigentümerwechsel verschlechterte die Stellung eines Hauses in der Mietertragsrangliste nicht.</b> '
  'Gegenüber Häusern mit unverändertem Eigentümer und bei gleichem Fünftel von 1933, gleicher Umgebung, Steuerbefreiung, Größe und Ausstattung '
  'veränderte sich der Perzentilrang von Häusern, die an Ehepartner oder an einen neuen Eigentümer gleichen Familiennamens übergingen, um 0,80 Punkte günstiger (95%-Intervall: −0,02 bis 1,63), '
  'der von Häusern, die an eine andere Familie gingen, um 0,42 Punkte günstiger (−0,16 bis 0,99), '
  'und der von Häusern, die 1933 oder 1942 einer Firma oder öffentlichen Körperschaft gehörten, um 0,02 Punkte ungünstiger (−0,82 bis 0,78). '
  'Alle drei Abweichungen sind kleiner als ein Perzentilpunkt, und keines der Intervalle schließt null aus. '
  'Das Maß ist der Mietertrag des Hauses, also die von den Bewohnern gezahlte Miete; über den Vermögensverlust des Eigentümers, '
  'etwa den Preis bei einem Zwangsverkauf, sagt es nichts. Ob sich Eigentümerwechsel vor und nach 1938 in ihrer Wirkung unterschieden, wurde nicht untersucht.</li>')
TUL_FR = ('<li><b>Un changement de propriétaire n’a pas dégradé la position d’un immeuble dans le classement des revenus locatifs.</b> '
  'Par rapport aux immeubles dont le propriétaire n’a pas changé, à cinquième de 1933, voisinage, exonération fiscale, taille et équipements égaux, '
  'le rang centile des immeubles passés à un conjoint ou à un nouveau propriétaire portant le même nom de famille a évolué de 0,80 point plus favorablement (intervalle à 95 % : −0,02 à 1,63), '
  'celui des immeubles passés à une autre famille de 0,42 point plus favorablement (−0,16 à 0,99), '
  'et celui des immeubles appartenant en 1933 ou en 1942 à une société ou à une collectivité de 0,02 point moins favorablement (−0,82 à 0,78). '
  'Les trois écarts sont inférieurs à un point de centile et aucun intervalle n’exclut zéro. '
  'La mesure est le revenu locatif de l’immeuble, c’est-à-dire le loyer payé par ses résidents ; elle ne dit rien de la perte patrimoniale du propriétaire, '
  'par exemple du prix obtenu lors d’une vente forcée. Nous n’avons pas examiné si les changements de propriétaire antérieurs et postérieurs à 1938 avaient un effet différent.</li>')

# K257 szakasz (a lapon; a magyarnál a mentett javítás o és uj mezőjében is)
K257 = {
 'hu': [
  ('<b>Az orvos-, ügyvéd- és mérnöklakós házak nem csúsztak érdemben jobban.</b>',
   '<b>Az orvos-, ügyvéd- és mérnöklakós házak helye a bérjövedelem-rangsorban érdemben nem romlott jobban, mint a többi házé.</b>'),
  ('<b>Az orvos-, ügyvéd- és mérnöklakós házak nem csúsztak le érdemben jobban.</b>',   # csak a mentett uj-ban
   '<b>Az orvos-, ügyvéd- és mérnöklakós házak helye a bérjövedelem-rangsorban érdemben nem romlott jobban, mint a többi házé.</b>'),
  ('<li><b>A tulajdonosváltás nem járt együtt rangvesztéssel,</b> sem 1938 előtt, sem utána, sem családon belül, sem más családhoz kerülve.</li>', TUL_HU),
  ('<li><b>A tulajdonosváltás nem járt együtt rangvesztéssel,</b> sem 1938 előtt, sem utána.</li>', TUL_HU),   # csak a mentett uj-ban
  ('Ez a régi házak sorrendjét 1939-től befagyaszthatta, a rangváltozást nem magyarázza.',
   'Ez a régi házak sorrendjét 1939-től befagyaszthatta, a házak rangsorbeli helyének 1933 és 1942 közötti változását nem magyarázza.'),
  ('alt="Túlsúly a legdrágább ötödben és rangváltozás csoportonként"',
   'alt="Túlsúly a legdrágább ötödben és a rangsorbeli hely változása csoportonként"'),
  ('(b) Átlagos rangváltozás 1933 és 1942 között csoportonként, percentilispontban.',
   '(b) A bérjövedelem-rangsorbeli hely átlagos változása 1933 és 1942 között csoportonként (1942-es mínusz 1933-as percentilis, percentilispontban).'),
  ('<b>A csúszás felbontása</b>', '<b>A rangsorbeli helyváltozás felbontása</b>'),
  ('Az egyes csoportok eltérése a többi háztól, ahogy lépésenként',
   'Az egyes csoportok rangsorbeli helyváltozásának eltérése a többi házétól, percentilispontban, ahogy lépésenként'),
 ],
 'en': [
  ('<b>Houses with doctor, lawyer or engineer residents did not fall noticeably more.</b>',
   '<b>The position of houses with doctor, lawyer or engineer residents in the rental-income ranking did not worsen noticeably more than that of other houses.</b>'),
  ('<li><b>A change of owner did not go with a loss of rank,</b> neither before nor after 1938, neither within the family nor to another family.</li>', TUL_EN),
  ('it does not explain the change in rank.', 'it does not explain the change in the houses’ ranking positions between 1933 and 1942.'),
  ('alt="Over-representation in the most expensive fifth and rank change by group"',
   'alt="Over-representation in the most expensive fifth and change in ranking position by group"'),
  ('(b) Mean rank change 1933–1942 by group, in percentile points.',
   '(b) Mean change in the position in the rental-income ranking, 1933–1942, by group (1942 percentile minus 1933 percentile, in percentile points).'),
  ('<b>Decomposing the fall</b>', '<b>Decomposing the change in ranking position</b>'),
  ('Difference of each group from the other houses as',
   'Difference between each group’s change in ranking position and that of the other houses, in percentile points, as'),
 ],
 'de': [
  ('<b>Häuser mit Ärzten, Anwälten oder Ingenieuren als Bewohnern fielen nicht merklich stärker.</b>',
   '<b>Die Stellung von Häusern mit Ärzten, Anwälten oder Ingenieuren als Bewohnern in der Mietertragsrangliste verschlechterte sich nicht merklich stärker als die der übrigen Häuser.</b>'),
  ('<li><b>Ein Eigentümerwechsel ging nicht mit Rangverlust einher,</b> weder vor noch nach 1938, weder innerhalb der Familie noch an eine andere Familie.</li>', TUL_DE),
  ('die Rangänderung erklärt es nicht.', 'die Veränderung der Ranglistenstellung der Häuser zwischen 1933 und 1942 erklärt es nicht.'),
  ('alt="Überrepräsentation im teuersten Fünftel und Rangänderung nach Gruppe"',
   'alt="Überrepräsentation im teuersten Fünftel und Veränderung der Ranglistenstellung nach Gruppe"'),
  ('(b) Mittlere Rangänderung 1933–1942 nach Gruppe, in Perzentilpunkten.',
   '(b) Mittlere Veränderung der Stellung in der Mietertragsrangliste 1933–1942 nach Gruppe (Perzentil 1942 minus Perzentil 1933, in Perzentilpunkten).'),
  ('<b>Zerlegung des Rückgangs</b>', '<b>Zerlegung der Veränderung der Ranglistenstellung</b>'),
  ('Abweichung der einzelnen Gruppen von den übrigen Häusern, wenn',
   'Abweichung der Veränderung der Ranglistenstellung der einzelnen Gruppen von der der übrigen Häuser, in Perzentilpunkten, wenn'),
 ],
 'fr': [
  ('<b>Les immeubles habités par des médecins, des avocats ou des ingénieurs n’ont pas reculé sensiblement plus.</b>',
   '<b>La position des immeubles habités par des médecins, des avocats ou des ingénieurs dans le classement des revenus locatifs ne s’est pas dégradée sensiblement plus que celle des autres immeubles.</b>'),
  ('<li><b>Un changement de propriétaire n’allait pas de pair avec une perte de rang,</b> ni avant ni après 1938, ni au sein de la famille ni vers une autre famille.</li>', TUL_FR),
  ('cela n’explique pas la variation de rang.', 'cela n’explique pas la variation de la position des immeubles dans le classement entre 1933 et 1942.'),
  ('alt="Surreprésentation dans le cinquième le plus cher et variation du rang par groupe"',
   'alt="Surreprésentation dans le cinquième le plus cher et variation de la position dans le classement par groupe"'),
  ('(b) Variation moyenne du rang 1933–1942 par groupe, en points de centile.',
   '(b) Variation moyenne de la position dans le classement des revenus locatifs 1933–1942 par groupe (centile 1942 moins centile 1933, en points de centile).'),
  ('<b>Décomposition du recul</b>', '<b>Décomposition de la variation de la position dans le classement</b>'),
  ('Écart de chaque groupe par rapport aux autres immeubles lorsque',
   'Écart entre la variation de position de chaque groupe et celle des autres immeubles, en points de centile, lorsque'),
 ],
}

# A lap többi része: K276 fejezetcímek, vezetők, bevezetők, valamint a magyar panelszövegek gazda-kifejezései
EGYEB = {
 'hu': [
  ('a házak tulajdonosa, rangja és lakóik összetétele?', 'a házak tulajdonosa, helye a bérjövedelem-rangsorban és lakóik összetétele?'),
  ('<b>Eredmény.</b> A gazdacsere a válság éveiben volt a legélénkebb', '<b>Eredmény.</b> A tulajdonosváltás a válság éveiben volt a legélénkebb'),
  ('"Mennyi ház cserélt gazdát? ', '"Hány ház tulajdonosa változott meg? '),
  ('"c": "Mikor cseréltek gazdát?"', '"c": "Mikor változott a házak tulajdonosa?"'),
  ('"c": "A házak rangja és lakóik, 1929–1942"', '"c": "A házak helye a bérjövedelem-rangsorban és lakóik, 1929–1942"'),
  ('"Kik voltak a házak gazdái? ', '"Kik voltak a házak tulajdonosai? '),
  ('A magánházak mintegy felének egynél több gazdája volt', 'A magánházak mintegy felének egynél több tulajdonosa volt'),
  ('Ahol a ház gazdát cserélt, a váltások 15–20%-a családon belül maradt', 'Ahol a ház tulajdonosa megváltozott, a váltások 15–20%-a családon belül maradt'),
  ('a magántulajdonból közületi tulajdonba került házak 87%-a 1937 után váltott gazdát, a fordított irányúak csak 24%-a.',
   'a magántulajdonból közületi tulajdonba került házak 87%-ánál 1937 után történt a tulajdonosváltás, a fordított irányú váltásoknak csak 24%-a esett 1937 utánra.'),
  ('A magántulajdonból közületi tulajdonba került házak 87%-a 1937 után váltott gazdát, a fordított irányúak csak 24%-a.',
   'A magántulajdonból közületi tulajdonba került házak 87%-ánál 1937 után történt a tulajdonosváltás, a fordított irányú váltásoknak csak 24%-a esett 1937 utánra.'),
  ('A házak évente 12,4%-a cserélt gazdát 1931–33-ban, 1926–31-ben 7,7%:',
   '1931–33-ban a házak 12,4%-ának változott évente a tulajdonosa, 1926–31-ben 7,7%-ának:'),
  ('<li><b>A válság éveiben nem látszik tömeges lecsúszás.</b>', '<li><b>A válság éveiben a lakók nem költöztek tömegesen olcsóbb házakba.</b>'),
  # 273 (Ipartopográfia, Városrészek …): a szakaszcím a felhasználóé, a meghatározott „rang” marad; a pontatlan igék helyett pontos leírás
  ('és magával húzza-e egy lecsúszó környezet a szomszédos területet?',
   'és ha egy cella lejjebb kerül az ötödök között, lejjebb kerülnek-e vele a szomszédos cellák is?'),
  ('1906 és 1917 között a Lipótváros (V.) emelkedett; 1936 és 1947 között, amikor a két rangsor a legkevésbé hasonlított egymásra, az I. kerület emelkedett, a VI. és a VII. csúszott.',
   '1906 és 1917 között a Lipótváros (V.) cellái kerültek feljebb az ötödök között; 1936 és 1947 között, amikor a két rangsor a legkevésbé hasonlított egymásra, az I. kerület cellái kerültek feljebb, a VI. és a VII. kerületéi lejjebb.'),
  ('A lecsúszás szomszédról szomszédra terjedése sem mutatható ki.',
   'Az sem mutatható ki, hogy egy cella ötödök közötti visszaesése a szomszédos cellákra átterjedne.'),
 ],
 'en': [
  ('How did the owners of the houses, their rank and the make-up of their residents change', 'How did the owners of the houses, their position in the rental-income ranking and the make-up of their residents change'),
  ('"c": "Rank of the houses and their residents, 1929–1942"', '"c": "Position of the houses in the rental-income ranking and their residents, 1929–1942"'),
 ],
 'de': [
  ('die Eigentümer der Häuser, ihr Rang und die Zusammensetzung', 'die Eigentümer der Häuser, ihre Stellung in der Mietertragsrangliste und die Zusammensetzung'),
  ('"c": "Rang der Häuser und ihre Bewohner, 1929–1942"', '"c": "Stellung der Häuser in der Mietertragsrangliste und ihre Bewohner, 1929–1942"'),
 ],
 'fr': [
  ('les propriétaires des immeubles, leur rang et la composition', 'les propriétaires des immeubles, leur position dans le classement des revenus locatifs et la composition'),
  ('"c": "Rang des immeubles et leurs habitants, 1929–1942"', '"c": "Position des immeubles dans le classement des revenus locatifs et leurs habitants, 1929–1942"'),
 ],
}
