# 271c – Céghálók fül: két új szakasz a Részletesen csoportban (kapcsolatképződés 1921–1944; rétegek és közvetítők 1929–1936),
# ábrával és ábraaláírással, 4 nyelven; valamint (267-es döntés) „Egyéb változások 1933 → 1942” fejléc a Háztulajdon → Változások listában.
# Csak összesítések, nevek és egyedi helyek nélkül. (A második szakasz zárómondata eltér a 259-es szakaszétól, mert a lap az azonos bekezdéseket kiszűri.)
# Használat: honlap_fix271c.py be.html ki.html hu|en|de|fr abra_mappa
import sys, base64
be, ki, lang, ad = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
h = open(be, encoding='utf-8').read()
b64 = lambda f: base64.b64encode(open(f'{ad}/{f}', 'rb').read()).decode()
A = ' data-k271="1"'
IMG = '<img' + A + ' src="data:image/png;base64,{b}" alt="{alt}" style="width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)">'

T = {
'hu': dict(
 valt=('<h3>Egyéb változások</h3>', '<h3>Egyéb változások 1933 → 1942</h3>'),
 horgony='\n   <h4>Tőkeáramlás 1933, 1938, 1942</h4>',
 nrm="NRM_R['Kik maradtak a csúcson? 1936–1950']='reszl';",
 c1='Hogyan születnek a cégkapcsolatok? 1921–1944',
 b1='<p{A}>Megnéztük, mi teszi valószínűbbé, hogy két cég kapcsolatba kerüljön, vagyis hogy a közjegyzői okiratokban először legyen közös cégjegyzőjük. A 6 562 új kapcsolat mindegyike mellé 20 olyan véletlen cégpárt választottunk, amely akkor működött, de még nem volt kapcsolatban, és három korszakban megnéztük, miben különböznek.</p>'
    '<ul{A}><li><b>A kapcsolatok többsége alapításkor születik.</b> Az új kapcsolatok 70–86%-ában szerepel újonnan megjelenő cég, a véletlen pároknál csak 34–50%-ban: az új cégek a már működő cégek embereivel indulnak. A több jegyzős, nagyobb cégek is gyakrabban kapcsolódnak.</li>'
    '<li><b>A szakma számít.</b> Az azonos ágazatú cégpárok 3–5-ször nagyobb eséllyel kerülnek kapcsolatba, a legerősebben 1930–1937 között.</li>'
    '<li><b>A „partnerem partnere” 1930 után erősödik meg.</b> Egy közös partner 1921–1929-ben kétszeresére, 1930–1937-ben 85-szörösére, 1938–1944-ben 12-szeresére növeli az esélyt. Az ilyen kapcsolatok aránya azonban legfeljebb 8,2%, a háló tehát nem főként háromszögek bezárásával nőtt.</li>'
    '<li><b>A közelség nem igazolható.</b> A székhely csak 48 új kapcsolatnál ismert mindkét cégnél, és ott a távolság hatása nem szignifikáns. A jegyzők azonos lakókerülete a leggyengébb tényező.</li></ul>',
 k1='A tényezők súlya korszakonként', alt1='A tényezők súlya a cégkapcsolatok keletkezésében, három korszakban',
 a1='Mennyit romlik a modell, ha egy-egy tényezőt elhagyunk (valószínűséghányados-statisztika, logaritmikus skála; a szaggatott vonal az 5%-os szignifikancia küszöbe). Feltételes logit, minden új kapcsolat mellé 20 véletlen cégpár; 50 kontrollpárral, másik véletlenmaggal és a HÉV-cégek nélkül is lényegében ugyanez a sorrend. A cégtípus a cégnévből becsült. Közjegyzői okiratok 1920–1944, saját feldolgozás. © 2026 Ferenczi László, CC BY 4.0.',
 m1='Az okiratok csak évre pontosak, és a modell együttjárást mér, nem okságot.',
 c2='A rétegek együtt: közvetítők 1929–1936',
 b2='<p{A}>Négy kapcsolattípust raktunk egymásra: telefon ugyanabban a házban, közös háztulajdon, közjegyzői szerep ugyanannál a cégnél és közös hívószám. Azt kerestük, kik kötik össze a rétegeket.</p>'
    '<ul{A}><li><b>A rétegek alig fedik egymást.</b> A személyek közötti 77 332 kapcsolatnak csak 0,9%-a van meg két rétegben. Az összevont háló 6 001 részre esik. A legnagyobb összefüggő része 1 027 személy (3,9%); ezt a közjegyzői szerepek és az ugyanabban a házban lévő telefonok tartják össze, a háztulajdon szinte nincs benne.</li>'
    '<li><b>Vannak valódi közvetítők.</b> Közvetítőnek azt tekintjük, aki az összevont hálóban a legközpontibbak közé tartozik, de egyik rétegben sem. A legmagasabb közöttiségű 102 szereplő közül 22 ilyen (22%); véletlenszerűen átkötött hálókban ez az arány csak 8%.</li>'
    '<li><b>Jellemzően belvárosi jogászok és tisztviselők.</b> Az ágazattal ismert közvetítők fele a jog, közigazgatás, hatóság ágazatából való (az összes szereplőnél 14%), telefonjuk leggyakrabban az V. és a VI. kerületben volt. A példában egy közvetítő két cégcsoportot köt össze egy közös házban lévő telefonnal.</li>'
    '<li><b>Óvatosan értelmezendő.</b> A közvetítők száma kicsi, és függ a személyazonosítás szigorúságától: szigorúbb, 0,95-ös azonosításnál az összefüggő rész és a közvetítők száma is a felére vagy még kisebbre csökken. Egyes személyekről ezért nem állítunk semmit.</li></ul>',
 k2='A legnagyobb összefüggő rész és egy közvetítő környezete', alt2='Névtelen hálóábra: az összevont háló legnagyobb összefüggő része és egy közvetítő kétlépéses környezete',
 a2='Fent: az összevont háló legnagyobb összefüggő része, 1 027 személy; a vonalak színe a kapcsolattípust, a karikák a közvetítőket jelölik (a közöttiség felső 10%-a az összevont hálóban, legalább két rétegben van kapcsolata, és egyik rétegben sem tartozik a felső 10%-ba). Lent: a legmagasabb közöttiségű közvetítő kétlépéses környezete, 35 személy. Nevek és helyek nélkül. Egységes entitásgráf (telefonkönyvek 1929, 1936; háztulajdonosi jegyzékek 1931, 1933; közjegyzői okiratok 1929–1936), legalább 0,75-ös bizonyosságú személyazonosítás; saját feldolgozás. © 2026 Ferenczi László, CC BY 4.0.',
 m2='A közvetítőkről csak legalább öt főből álló összesítéseket közlünk, nevek nélkül.'),
'en': dict(
 valt=('<h3>Other changes</h3>', '<h3>Other changes 1933 → 1942</h3>'),
 horgony='\n   <h4>Capital flows 1933, 1938, 1942</h4>',
 nrm="NRM_R['Who stayed at the top? 1936–1950']='reszl';",
 c1='How do company ties form? 1921–1944',
 b1='<p{A}>We asked what makes it more likely that two firms become linked, that is, that they first share a signatory in the notarial deeds. Each of the 6,562 new ties was matched with 20 random pairs of firms that were active at the time but not yet linked, and we compared them in three periods.</p>'
    '<ul{A}><li><b>Most ties form at founding.</b> A newly appearing firm is involved in 70–86% of new ties, but in only 34–50% of the random pairs: new firms start with people from existing firms. Larger firms with more signatories also link more often.</li>'
    '<li><b>Sector matters.</b> Pairs of firms in the same sector are 3–5 times more likely to become linked, most strongly in 1930–1937.</li>'
    '<li><b>“My partner’s partner” gains weight after 1930.</b> One shared partner doubles the odds in 1921–1929, multiplies them by 85 in 1930–1937 and by 12 in 1938–1944. Such ties are at most 8.2% of all new ties, so the network did not grow mainly by closing triangles.</li>'
    '<li><b>Proximity cannot be shown.</b> Both seats are known for only 48 new ties, and there the effect of distance is not significant. Signatories living in the same district is the weakest factor.</li></ul>',
 k1='Weight of the factors by period', alt1='Weight of the factors in the formation of company ties, three periods',
 a1='How much the model worsens when each factor is dropped (likelihood-ratio statistic, log scale; the dashed line marks the 5% significance threshold). Conditional logit, 20 random firm pairs per new tie; with 50 control pairs, another random seed and without the suburban railway (HÉV) firms the order stays essentially the same. Firm type is estimated from the firm name. Notarial deeds 1920–1944, own processing. © 2026 László Ferenczi, CC BY 4.0.',
 m1='The deeds are dated only to the year, and the model measures association, not causation.',
 c2='The layers together: brokers 1929–1936',
 b2='<p{A}>We stacked four kinds of ties – telephone in the same house, co-owned house, notarial role at the same firm and shared telephone number – and looked for the people who connect the layers.</p>'
    '<ul{A}><li><b>The layers barely overlap.</b> Only 0.9% of the 77,332 ties between persons exist in two layers. The merged network breaks into 6,001 parts. Its largest connected part has 1,027 persons (3.9%); it is held together by notarial roles and telephones in the same house, while house ownership is almost absent from it.</li>'
    '<li><b>Real brokers exist.</b> We call a broker someone who is among the most central in the merged network but in none of the single layers. Of the 102 actors with the highest betweenness, 22 are brokers (22%); in randomly rewired networks the share is only 8%.</li>'
    '<li><b>Typically lawyers and officials in the inner city.</b> Half of the brokers with a known sector are in law, administration and authorities (14% among all actors), and their telephones were most often in districts V and VI. In the example, one broker connects two groups of firms through a telephone in a shared house.</li>'
    '<li><b>To be read with caution.</b> The number of brokers is small and depends on how strictly persons are identified: with stricter (0.95) identification, both the connected part and the number of brokers shrink to half or less. We therefore make no claims about individual persons.</li></ul>',
 k2='The largest connected part and one broker’s neighbourhood', alt2='Anonymous network drawing: the largest connected part of the merged network and one broker’s two-step neighbourhood',
 a2='Top: the largest connected part of the merged network, 1,027 persons; line colours show the type of tie, circles mark brokers (top 10% betweenness in the merged network, ties in at least two layers, and not in the top 10% of any single layer). Bottom: the two-step neighbourhood of the broker with the highest betweenness, 35 persons. No names or places. Unified entity graph (telephone directories 1929, 1936; house-owner registers 1931, 1933; notarial deeds 1929–1936), person identification with at least 0.75 certainty; own processing. © 2026 László Ferenczi, CC BY 4.0.',
 m2='For brokers, only aggregates of at least five persons are shown, without names.'),
'de': dict(
 valt=('<h3>Weitere Veränderungen</h3>', '<h3>Weitere Veränderungen 1933 → 1942</h3>'),
 horgony='\n   <h4>Kapitalströme 1933, 1938, 1942</h4>',
 nrm="NRM_R['Wer blieb an der Spitze? 1936–1950']='reszl';",
 c1='Wie entstehen Firmenverbindungen? 1921–1944',
 b1='<p{A}>Wir haben untersucht, was es wahrscheinlicher macht, dass zwei Firmen in Verbindung treten, also in den Notariatsurkunden zum ersten Mal einen gemeinsamen Zeichnungsberechtigten haben. Jeder der 6 562 neuen Verbindungen wurden 20 zufällige Firmenpaare gegenübergestellt, die damals tätig, aber noch nicht verbunden waren; verglichen wurde in drei Zeitabschnitten.</p>'
    '<ul{A}><li><b>Die meisten Verbindungen entstehen bei der Gründung.</b> An 70–86 % der neuen Verbindungen ist eine neu auftretende Firma beteiligt, bei den Zufallspaaren nur an 34–50 %: Neue Firmen starten mit Leuten aus bestehenden Firmen. Größere Firmen mit mehr Zeichnern verbinden sich ebenfalls häufiger.</li>'
    '<li><b>Die Branche zählt.</b> Firmenpaare derselben Branche verbinden sich mit 3- bis 5-mal höherer Chance, am stärksten 1930–1937.</li>'
    '<li><b>„Der Partner meines Partners“ gewinnt nach 1930 an Gewicht.</b> Ein gemeinsamer Partner verdoppelt die Chance 1921–1929, erhöht sie 1930–1937 auf das 85-Fache und 1938–1944 auf das 12-Fache. Solche Verbindungen machen aber höchstens 8,2 % aus; das Netz wuchs also nicht vor allem durch das Schließen von Dreiecken.</li>'
    '<li><b>Nähe lässt sich nicht nachweisen.</b> Beide Firmensitze sind nur bei 48 neuen Verbindungen bekannt, und dort ist der Einfluss der Entfernung nicht signifikant. Der gemeinsame Wohnbezirk der Zeichner ist der schwächste Faktor.</li></ul>',
 k1='Gewicht der Faktoren nach Zeitabschnitt', alt1='Gewicht der Faktoren bei der Entstehung von Firmenverbindungen, drei Zeitabschnitte',
 a1='Wie stark sich das Modell verschlechtert, wenn ein Faktor weggelassen wird (Likelihood-Quotienten-Statistik, logarithmische Skala; die gestrichelte Linie markiert die 5-%-Signifikanzschwelle). Bedingtes Logit-Modell, 20 zufällige Firmenpaare je neuer Verbindung; mit 50 Kontrollpaaren, einem anderen Zufallsstartwert und ohne die Vorortbahn-(HÉV-)Firmen bleibt die Reihenfolge im Wesentlichen gleich. Der Firmentyp ist aus dem Firmennamen geschätzt. Notariatsurkunden 1920–1944, eigene Auswertung. © 2026 László Ferenczi, CC BY 4.0.',
 m1='Die Urkunden sind nur auf das Jahr genau datiert, und das Modell misst Zusammenhänge, keine Ursachen.',
 c2='Die Schichten zusammen: Vermittler 1929–1936',
 b2='<p{A}>Wir haben vier Arten von Verbindungen übereinandergelegt – Telefon im selben Haus, gemeinsamer Hausbesitz, notarielle Rolle bei derselben Firma und gemeinsame Rufnummer – und gesucht, wer die Schichten verbindet.</p>'
    '<ul{A}><li><b>Die Schichten überlappen kaum.</b> Nur 0,9 % der 77 332 Verbindungen zwischen Personen bestehen in zwei Schichten. Das zusammengeführte Netz zerfällt in 6 001 Teile. Sein größter zusammenhängender Teil umfasst 1 027 Personen (3,9 %); ihn halten notarielle Rollen und Telefone im selben Haus zusammen, Hausbesitz kommt darin kaum vor.</li>'
    '<li><b>Es gibt echte Vermittler.</b> Als Vermittler gilt, wer im zusammengeführten Netz zu den zentralsten gehört, in keiner einzelnen Schicht aber. Von den 102 Akteuren mit der höchsten Zwischenzentralität sind 22 Vermittler (22 %); in zufällig neu verknüpften Netzen sind es nur 8 %.</li>'
    '<li><b>Meist Juristen und Beamte in der Innenstadt.</b> Die Hälfte der Vermittler mit bekannter Branche gehört zu Recht, Verwaltung und Behörden (unter allen Akteuren 14 %), ihre Telefone lagen am häufigsten im V. und VI. Bezirk. Im Beispiel verbindet ein Vermittler zwei Firmengruppen über ein Telefon in einem gemeinsamen Haus.</li>'
    '<li><b>Mit Vorsicht zu lesen.</b> Die Zahl der Vermittler ist klein und hängt davon ab, wie streng Personen identifiziert werden: Bei strengerer Identifizierung (0,95) schrumpfen der zusammenhängende Teil und die Zahl der Vermittler auf die Hälfte oder weniger. Über einzelne Personen sagen wir deshalb nichts aus.</li></ul>',
 k2='Der größte zusammenhängende Teil und die Umgebung eines Vermittlers', alt2='Anonymes Netzbild: der größte zusammenhängende Teil des zusammengeführten Netzes und die Zwei-Schritt-Umgebung eines Vermittlers',
 a2='Oben: der größte zusammenhängende Teil des zusammengeführten Netzes, 1 027 Personen; die Linienfarben zeigen die Art der Verbindung, Kreise markieren Vermittler (oberste 10 % der Zwischenzentralität im zusammengeführten Netz, Verbindungen in mindestens zwei Schichten, in keiner einzelnen Schicht unter den obersten 10 %). Unten: die Zwei-Schritt-Umgebung des Vermittlers mit der höchsten Zwischenzentralität, 35 Personen. Ohne Namen und Orte. Einheitlicher Entitätengraph (Telefonbücher 1929, 1936; Hausbesitzerverzeichnisse 1931, 1933; Notariatsurkunden 1929–1936), Personenidentifizierung mit mindestens 0,75 Sicherheit; eigene Auswertung. © 2026 László Ferenczi, CC BY 4.0.',
 m2='Zu den Vermittlern stehen nur Aggregate ab fünf Personen, ohne Namen.'),
'fr': dict(
 valt=('<h3>Autres évolutions</h3>', '<h3>Autres évolutions 1933 → 1942</h3>'),
 horgony='\n   <h4>Flux de capitaux 1933, 1938, 1942</h4>',
 nrm="NRM_R['Qui est resté au sommet ? 1936–1950']='reszl';",
 c1='Comment naissent les liens entre entreprises ? 1921–1944',
 b1='<p{A}>Nous avons cherché ce qui rend plus probable que deux entreprises entrent en relation, c’est-à-dire qu’elles aient pour la première fois un signataire commun dans les actes notariés. Chacun des 6 562 nouveaux liens a été comparé à 20 paires d’entreprises tirées au hasard, actives à ce moment mais pas encore liées, sur trois périodes.</p>'
    '<ul{A}><li><b>La plupart des liens naissent à la fondation.</b> Une entreprise nouvellement apparue figure dans 70–86 % des nouveaux liens, contre 34–50 % des paires aléatoires : les nouvelles entreprises démarrent avec des personnes venues d’entreprises existantes. Les entreprises plus grandes, avec davantage de signataires, se lient aussi plus souvent.</li>'
    '<li><b>Le secteur compte.</b> Les paires d’entreprises du même secteur ont 3 à 5 fois plus de chances de se lier, le plus nettement en 1930–1937.</li>'
    '<li><b>« Le partenaire de mon partenaire » pèse davantage après 1930.</b> Un partenaire commun double les chances en 1921–1929, les multiplie par 85 en 1930–1937 et par 12 en 1938–1944. Ces liens ne représentent toutefois qu’au plus 8,2 % des nouveaux liens : le réseau ne s’est donc pas surtout développé en fermant des triangles.</li>'
    '<li><b>La proximité ne peut pas être démontrée.</b> Les deux sièges ne sont connus que pour 48 nouveaux liens, et l’effet de la distance n’y est pas significatif. Le même arrondissement de résidence des signataires est le facteur le plus faible.</li></ul>',
 k1='Poids des facteurs par période', alt1='Poids des facteurs dans la formation des liens entre entreprises, trois périodes',
 a1='Dégradation du modèle lorsqu’on retire chaque facteur (statistique du rapport de vraisemblance, échelle logarithmique ; la ligne pointillée marque le seuil de signification de 5 %). Logit conditionnel, 20 paires d’entreprises aléatoires par nouveau lien ; avec 50 paires témoins, une autre graine aléatoire et sans les entreprises du chemin de fer de banlieue (HÉV), l’ordre reste pour l’essentiel le même. Le type d’entreprise est estimé d’après la raison sociale. Actes notariés 1920–1944, traitement propre. © 2026 László Ferenczi, CC BY 4.0.',
 m1='Les actes ne sont datés qu’à l’année près, et le modèle mesure des associations, non des causes.',
 c2='Les couches ensemble : intermédiaires 1929–1936',
 b2='<p{A}>Nous avons superposé quatre types de liens – téléphone dans le même immeuble, immeuble en copropriété, rôle notarial dans la même entreprise et numéro de téléphone partagé – et cherché qui relie les couches.</p>'
    '<ul{A}><li><b>Les couches se recouvrent à peine.</b> Seuls 0,9 % des 77 332 liens entre personnes existent dans deux couches. Le réseau fusionné se divise en 6 001 parties. Sa plus grande partie connexe compte 1 027 personnes (3,9 %) ; elle tient par les rôles notariaux et les téléphones dans le même immeuble, la propriété immobilière en est presque absente.</li>'
    '<li><b>Il existe de véritables intermédiaires.</b> Nous appelons intermédiaire une personne parmi les plus centrales du réseau fusionné, mais d’aucune couche prise isolément. Sur les 102 acteurs à plus forte intermédiarité, 22 sont des intermédiaires (22 %) ; dans des réseaux recâblés au hasard, la part n’est que de 8 %.</li>'
    '<li><b>Surtout des juristes et des fonctionnaires du centre-ville.</b> La moitié des intermédiaires dont le secteur est connu relève du droit, de l’administration et des autorités (14 % parmi tous les acteurs), et leurs téléphones se trouvaient le plus souvent dans les arrondissements V et VI. Dans l’exemple, un intermédiaire relie deux groupes d’entreprises par un téléphone dans un immeuble commun.</li>'
    '<li><b>À lire avec prudence.</b> Le nombre d’intermédiaires est faible et dépend de la rigueur de l’identification des personnes : avec une identification plus stricte (0,95), la partie connexe et le nombre d’intermédiaires diminuent de moitié ou davantage. Nous n’affirmons donc rien sur des personnes individuelles.</li></ul>',
 k2='La plus grande partie connexe et le voisinage d’un intermédiaire', alt2='Dessin de réseau anonyme : la plus grande partie connexe du réseau fusionné et le voisinage à deux pas d’un intermédiaire',
 a2='En haut : la plus grande partie connexe du réseau fusionné, 1 027 personnes ; la couleur des lignes indique le type de lien, les cercles marquent les intermédiaires (10 % supérieurs d’intermédiarité dans le réseau fusionné, liens dans au moins deux couches, hors des 10 % supérieurs de chaque couche prise isolément). En bas : le voisinage à deux pas de l’intermédiaire à plus forte intermédiarité, 35 personnes. Sans noms ni lieux. Graphe d’entités unifié (annuaires téléphoniques 1929, 1936 ; registres des propriétaires 1931, 1933 ; actes notariés 1929–1936), identification des personnes avec une certitude d’au moins 0,75 ; traitement propre. © 2026 László Ferenczi, CC BY 4.0.',
 m2='Pour les intermédiaires, seuls des agrégats d’au moins cinq personnes sont présentés, sans noms.'),
}[lang]

# 1) 267: az „Egyéb változások” fejléc kiegészítése
r, u = T['valt']; assert h.count(r) == 1, (lang, h.count(r)); h = h.replace(r, u)
# 2) a két új cím a Részletesen csoportba
assert h.count(T['nrm']) == 1; h = h.replace(T['nrm'], T['nrm'] + f"\nNRM_R['{T['c1']}']='reszl'; NRM_R['{T['c2']}']='reszl';   /* 271 */")
# 3) a két szakasz a Céghálók szövegében, a „Tőkeáramlás” szakasz elé
for k in ('b1', 'b2'): assert '`' not in T[k] and '${' not in T[k]
sec = ''
for n in ('1', '2'):
    sec += (f'\n   <h4{A}>{T["c" + n]}</h4>' + T['b' + n].replace('{A}', A)
            + f'<p class="abracim"{A}><b>{T["k" + n]}</b></p>' + IMG.format(b=b64(f'271_honlap_abra{n}_{lang}.png'), alt=T['alt' + n])
            + f'<p class="abraal"{A}>{T["a" + n]}</p><p class="muted"{A}>{T["m" + n]}</p>')
assert h.count(T['horgony']) == 1, (lang, h.count(T['horgony']))
assert 'data-k271' not in h
h = h.replace(T['horgony'], sec + T['horgony'])
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, '+', len(sec), 'karakter')
