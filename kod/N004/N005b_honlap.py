# N005b – a Hálózatkutatás fül „A háló időben” részének bővítése két új alszakasszal, mind a 8 oldalon (nyilvános + belső, 4 nyelv)
import sys, os, shutil
R = sys.argv[1]        # a két honlapmappát tartalmazó munkamappa
IMG = '/home/claude/N004/honlap_img/'
MARK = 'halo_idoben_berotod_'
T = {
'hu': ('A háló időben, 1926–1942', '''<h4>Ki lakott drága és olcsó házakban? 1929, 1936, 1942</h4>
   <p>Az 1929-es telefonkönyv lakóit az 1933-as házjegyzékhez kötve kiderült, hogy a lakók összetételét a ház bérjövedelme rétegzi, nem a tulajdonos típusa (lásd az Ingatlantulajdon fület). Ugyanezt megismételtük az 1936-os telefonkönyvvel ugyanazokon a házakon, valamint az 1942-es házjegyzék bérjövedelme szerint.</p>
   <ul><li><b>A rétegződés tartós.</b> Az ágazatok sorrendje a legolcsóbbtól a legdrágább házakig 1929-ben és 1936-ban szinte azonos (ρ = 0,84). Az olcsó házakban mindkét évben a fuvarozók, a faiparosok és a gépiparosok, a drágákban az orvosok és a jogászok vannak túlsúlyban.</li>
   <li><b>Két elmozdulás.</b> A vendéglátók a drágább házakból az olcsóbbakba kerültek. Az 1942-es bérrangsor szerint az orvosok és a jogászok már nem felülreprezentáltak a legdrágább házakban, bár a legolcsóbbakból továbbra is hiányoznak. Mivel a lakók itt ugyanazok (1936), ez a házak rangsorának változása, nem költözés.</li>
   <li>A tulajdonos típusa 1936-ban sem jósolja a lakókat; csak az állami, egyházi és egyesületi házakban gyakoribbak az oktatási és kulturális előfizetők.</li>
   <li><b>A válság éveiben nem látszik tömeges lecsúszás.</b> Az 1929-ben és 1936-ban is azonosítható lakók 43%-a ugyanabban a házban maradt, a költözők pedig ugyanannyian kerültek drágább, mint olcsóbb házba (39–39%).</li></ul>
   <img src="{P}img/halo_idoben_berotod_hu.png" alt="Ágazatok a ház bérjövedelme szerint, három kötetpárban">
   <h4>Tőkeáramlás 1933, 1938, 1942</h4>
   <p>A lokalizált magántulajdonosok mintegy ötöde (18–24%) más kerületben birtokolt házat, mint ahol lakott, és ez az arány 1933 és 1942 között nem változott. Az áramlás iránya mindhárom kötetben ugyanaz: a belső kerületekben (IV–IX.) lakók mintegy kétszer annyi házat birtokoltak a külső kerületekben, mint fordítva; 1938-ban főként Zuglóban, Kelenföldön és a budai I. kerületben. Bérjövedelem szerint a VII., VIII. és IX. kerület nettó „importőr”, a Terézváros (VI.) „exportőr”, és súlya 1942-re nő.</p>
   <p class="muted">A tulajdonosok lakóhelyének kerületét 1933-ban és 1942-ben egyszerűsített eljárással rendeltük hozzá, ezért a kerületenkénti mérleg előjele egyes kerületeknél bizonytalan; itt csak a mindhárom kötetben egybehangzó vonásokat közöljük. Az 1938-as kötet nem közli a házak címét és bérjövedelmét, az 1942-es csak az I–X. kerületet tartalmazza.</p>
   <img src="{P}img/halo_idoben_tokearamlas_hu.png" alt="Tőkeáramlás 1933, 1938, 1942">
   {B}'''),
'en': ('The network over time, 1926–1942', '''<h4>Who lived in expensive and cheap houses? 1929, 1936, 1942</h4>
   <p>Linking the residents in the 1929 phonebook to the 1933 house register showed that residents are stratified by the rental income of the house, not by the type of owner (see the Property ownership tab). We repeated this with the 1936 phonebook on the same houses, and with the rental income of the 1942 house register.</p>
   <ul><li><b>The stratification persists.</b> The order of sectors from the cheapest to the most expensive houses is almost the same in 1929 and 1936 (ρ = 0.84). In both years, carters, woodworkers and metalworkers are over-represented in cheap houses, doctors and lawyers in expensive ones.</li>
   <li><b>Two shifts.</b> Catering moved from more expensive to cheaper houses. By the 1942 rent ranking, doctors and lawyers are no longer over-represented in the most expensive houses, although they are still absent from the cheapest. As the residents are the same here (1936), this reflects a change in the ranking of houses, not moves.</li>
   <li>In 1936, too, the type of owner does not predict the residents; only state, church and association houses have more educational and cultural subscribers.</li>
   <li><b>No mass downward mobility is visible in the crisis years.</b> Of residents identifiable in both 1929 and 1936, 43% stayed in the same house, and movers went to more and to less expensive houses in equal numbers (39% each).</li></ul>
   <img src="{P}img/halo_idoben_berotod_en.png" alt="Sectors by the rental income of the house, three pairs of volumes">
   <h4>Capital flows 1933, 1938, 1942</h4>
   <p>About one fifth (18–24%) of located private owners owned a house in a different district from the one they lived in, and this share did not change between 1933 and 1942. The direction of flows is the same in all three volumes: residents of the inner districts (IV–IX) owned about twice as many houses in the outer districts as the other way round; in 1938 mainly in Zugló, Kelenföld and Buda's district I. By rental income, districts VII, VIII and IX are net “importers” and Terézváros (VI) an “exporter”, with growing weight by 1942.</p>
   <p class="muted">Owners’ districts of residence in 1933 and 1942 were assigned in a simplified way, so the sign of the balance is uncertain for some districts; only features consistent across all three volumes are reported here. The 1938 volume does not give house addresses or rental income; the 1942 volume covers districts I–X only.</p>
   <img src="{P}img/halo_idoben_tokearamlas_en.png" alt="Capital flows 1933, 1938, 1942">
   {B}'''),
'de': ('Das Netz im Zeitverlauf, 1926–1942', '''<h4>Wer wohnte in teuren und billigen Häusern? 1929, 1936, 1942</h4>
   <p>Die Verknüpfung der Bewohner im Telefonbuch 1929 mit dem Häuserverzeichnis 1933 zeigte, dass die Bewohner nach dem Mietertrag des Hauses geschichtet sind, nicht nach dem Eigentümertyp (siehe den Reiter Immobilienbesitz). Wir haben dies mit dem Telefonbuch 1936 für dieselben Häuser wiederholt sowie mit dem Mietertrag des Häuserverzeichnisses 1942.</p>
   <ul><li><b>Die Schichtung ist beständig.</b> Die Reihenfolge der Branchen vom billigsten bis zum teuersten Haus ist 1929 und 1936 nahezu gleich (ρ = 0,84). In beiden Jahren sind Fuhrleute, Holz- und Metallhandwerker in billigen Häusern, Ärzte und Juristen in teuren überrepräsentiert.</li>
   <li><b>Zwei Verschiebungen.</b> Das Gastgewerbe wanderte aus teureren in billigere Häuser. Nach der Mietrangfolge von 1942 sind Ärzte und Juristen in den teuersten Häusern nicht mehr überrepräsentiert, fehlen aber weiterhin in den billigsten. Da die Bewohner hier dieselben sind (1936), spiegelt dies eine veränderte Rangfolge der Häuser, keine Umzüge.</li>
   <li>Auch 1936 sagt der Eigentümertyp die Bewohner nicht voraus; nur in staatlichen, kirchlichen und Vereinshäusern sind Bildungs- und Kulturteilnehmer häufiger.</li>
   <li><b>In den Krisenjahren ist kein massenhafter Abstieg zu sehen.</b> Von den 1929 und 1936 identifizierbaren Bewohnern blieben 43 % im selben Haus; Umziehende kamen gleich oft in teurere wie in billigere Häuser (je 39 %).</li></ul>
   <img src="{P}img/halo_idoben_berotod_de.png" alt="Branchen nach dem Mietertrag des Hauses, drei Bandpaare">
   <h4>Kapitalströme 1933, 1938, 1942</h4>
   <p>Etwa ein Fünftel (18–24 %) der lokalisierten Privateigentümer besaß ein Haus in einem anderen Bezirk als dem Wohnbezirk; dieser Anteil änderte sich zwischen 1933 und 1942 nicht. Die Richtung ist in allen drei Bänden gleich: Bewohner der inneren Bezirke (IV–IX) besaßen etwa doppelt so viele Häuser in den äußeren Bezirken wie umgekehrt, 1938 vor allem in Zugló, Kelenföld und im Budaer I. Bezirk. Nach Mietertrag sind die Bezirke VII, VIII und IX Netto-„Importeure“, die Theresienstadt (VI) ein „Exporteur“ mit wachsendem Gewicht bis 1942.</p>
   <p class="muted">Die Wohnbezirke der Eigentümer 1933 und 1942 wurden vereinfacht zugeordnet; das Vorzeichen der Bilanz ist daher für einige Bezirke unsicher. Hier werden nur Merkmale berichtet, die in allen drei Bänden übereinstimmen. Der Band 1938 nennt weder Hausadressen noch Mieterträge, der Band 1942 umfasst nur die Bezirke I–X.</p>
   <img src="{P}img/halo_idoben_tokearamlas_de.png" alt="Kapitalströme 1933, 1938, 1942">
   {B}'''),
'fr': ('Le réseau dans le temps, 1926–1942', '''<h4>Qui habitait les immeubles chers et bon marché ? 1929, 1936, 1942</h4>
   <p>Le rattachement des habitants de l’annuaire de 1929 au registre des immeubles de 1933 a montré que les habitants sont stratifiés selon le revenu locatif de l’immeuble, et non selon le type de propriétaire (voir l’onglet Propriété immobilière). Nous l’avons répété avec l’annuaire de 1936 pour les mêmes immeubles, ainsi qu’avec le revenu locatif du registre de 1942.</p>
   <ul><li><b>La stratification persiste.</b> L’ordre des secteurs, de l’immeuble le moins cher au plus cher, est presque identique en 1929 et en 1936 (ρ = 0,84). Les deux années, voituriers, menuisiers et métallurgistes sont surreprésentés dans les immeubles bon marché, médecins et juristes dans les immeubles chers.</li>
   <li><b>Deux déplacements.</b> La restauration est passée des immeubles plus chers aux moins chers. Selon le classement des loyers de 1942, médecins et juristes ne sont plus surreprésentés dans les immeubles les plus chers, mais restent absents des moins chers. Les habitants étant ici les mêmes (1936), il s’agit d’un changement du classement des immeubles, non de déménagements.</li>
   <li>En 1936 non plus, le type de propriétaire ne prédit pas les habitants ; seuls les immeubles de l’État, des Églises et des associations abritent davantage d’abonnés de l’enseignement et de la culture.</li>
   <li><b>Pas de déclassement massif visible pendant la crise.</b> Parmi les habitants identifiables en 1929 et en 1936, 43 % sont restés dans le même immeuble ; ceux qui ont déménagé sont allés autant vers des immeubles plus chers que moins chers (39 % chacun).</li></ul>
   <img src="{P}img/halo_idoben_berotod_fr.png" alt="Secteurs selon le revenu locatif de l’immeuble, trois paires de volumes">
   <h4>Flux de capitaux 1933, 1938, 1942</h4>
   <p>Environ un cinquième (18–24 %) des propriétaires privés localisés possédaient un immeuble dans un autre arrondissement que celui où ils habitaient, et cette part n’a pas changé entre 1933 et 1942. Le sens des flux est le même dans les trois volumes : les habitants des arrondissements intérieurs (IV–IX) possédaient environ deux fois plus d’immeubles dans les arrondissements extérieurs que l’inverse ; en 1938 surtout à Zugló, à Kelenföld et dans le Ier arrondissement de Buda. Selon le revenu locatif, les arrondissements VII, VIII et IX sont « importateurs » nets, Terézváros (VI) « exportateur », avec un poids croissant en 1942.</p>
   <p class="muted">L’arrondissement de résidence des propriétaires en 1933 et 1942 a été attribué de façon simplifiée ; le signe du solde est donc incertain pour certains arrondissements, et seuls les traits concordants dans les trois volumes sont présentés ici. Le volume de 1938 ne donne ni adresses ni revenus locatifs, celui de 1942 ne couvre que les arr. I–X.</p>
   <img src="{P}img/halo_idoben_tokearamlas_fr.png" alt="Flux de capitaux 1933, 1938, 1942">
   {B}'''),
}
BELSO = '<p class="muted">Belső: N004 (10_halozat/N004), N005.</p>'
for root in (R + '/hallo-budapest', R + '/hallo-budapest_belso'):
    belso = root.endswith('_belso')
    for lang, (head, blk) in T.items():
        f = f'{root}/index.html' if lang == 'hu' else f'{root}/{lang}/index.html'
        s = open(f, encoding='utf-8').read()
        if MARK in s: print('már kész', f); continue
        a = s.index('async function viewCegek'); end = s.index("r.querySelectorAll('img')", a)
        h = s.index(f'<h4>{head}</h4>', a); assert h < end
        nx = s.index('<h4>', h + 5); assert nx < end
        P = '' if lang == 'hu' else '../'
        new = blk.replace('{P}', P).replace('{B}', BELSO if belso else '')
        assert '`' not in new and '${' not in new
        s = s[:nx] + new + '\n   ' + s[nx:]
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
os.makedirs(R + '/hallo-budapest/img', exist_ok=True)
for fn in os.listdir(IMG): shutil.copy(IMG + fn, R + '/hallo-budapest/img/' + fn)
