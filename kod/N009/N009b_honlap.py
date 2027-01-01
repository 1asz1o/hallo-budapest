# N009b – honlapfrissítés mind a 8 oldalon: (1) egy pont a „Földrajzi-e a cégháló?” listájába (szigorúbb próbák),
# (2) „A cégjegyzési háló 1920–1944” alszakasz az „A háló időben” rész végére (a tőkeáramlás-ábra után),
# (3) „Mely ágazatok települnek egymás mellé?” az Ipartopográfia csomópont-ábrája után
import sys, os, shutil
R = sys.argv[1]; IMG = '/home/claude/N009/img/'
LI = {
'hu': '<li><b>Szigorúbb próbával is.</b> Ha a véletlen partnert a megfigyelttel azonos kerületből választjuk, a Dunán át a hidakon mérünk, és cégenként csak egy megfigyelést számolunk, az első két állítás megmarad (cégjegyző–cég: 1,5 km vs. 1,7 km; cég–ház: 1,2 km vs. 2,3 km), a saját házak csekély közelsége viszont eltűnik (3,3 km vs. 3,4 km). Az összefonódást nem a távolság, hanem a cégtípus szervezi: az azonos típusú cégek (bankok, ipari és közlekedési cégek, szövetkezetek) gyakrabban fonódnak össze (mátrixregresszió, p = 0,01), a távolság hatása nem szignifikáns.</li>',
'en': '<li><b>Also under stricter tests.</b> When the random partner is drawn from the same district as the observed one, distances across the Danube are measured via the bridges, and each firm counts only once, the first two findings hold (signatory–firm: 1.5 km vs 1.7 km; firm–house: 1.2 km vs 2.3 km), while the slight proximity of signatories’ own houses disappears (3.3 km vs 3.4 km). Interlocking is organised not by distance but by firm type: firms of the same type (banks, industrial and transport firms, cooperatives) interlock more often (matrix regression, p = 0.01); the effect of distance is not significant.</li>',
'de': '<li><b>Auch bei strengeren Tests.</b> Wird der Zufallspartner aus demselben Bezirk wie der beobachtete gezogen, die Entfernung über die Donau über die Brücken gemessen und jede Firma nur einmal gezählt, bleiben die ersten beiden Befunde bestehen (Zeichner–Firma: 1,5 km gegenüber 1,7 km; Firma–Haus: 1,2 km gegenüber 2,3 km), die geringe Nähe der eigenen Häuser verschwindet dagegen (3,3 km gegenüber 3,4 km). Die Verflechtung folgt nicht der Entfernung, sondern dem Firmentyp: Firmen desselben Typs (Banken, Industrie- und Verkehrsfirmen, Genossenschaften) sind häufiger verflochten (Matrixregression, p = 0,01); der Entfernungseffekt ist nicht signifikant.</li>',
'fr': '<li><b>Aussi avec des tests plus stricts.</b> Si le partenaire aléatoire est tiré dans le même arrondissement que le partenaire observé, si les distances de part et d’autre du Danube sont mesurées par les ponts et si chaque entreprise ne compte qu’une fois, les deux premiers constats tiennent (signataire–entreprise : 1,5 km contre 1,7 km ; entreprise–immeuble : 1,2 km contre 2,3 km), tandis que la légère proximité des immeubles propres disparaît (3,3 km contre 3,4 km). L’imbrication n’est pas organisée par la distance mais par le type d’entreprise : les entreprises de même type (banques, industrie, transports, coopératives) s’imbriquent plus souvent (régression matricielle, p = 0,01) ; l’effet de la distance n’est pas significatif.</li>',
}
HALO = {
'hu': '''<h4>A cégjegyzési háló 1920–1944</h4>
   <p>A teljes közjegyzői okiratsorból (1920–1944) ötéves időablakonként felépítettük a cégek hálóját. Két cég akkor kapcsolódik, ha közös jegyzőjük a véletlennél szignifikánsan gyakrabban fordul elő (hipergeometrikus próba).</p>
   <ul><li><b>Nincs városi mag.</b> A háló minden időszakban sok kis, szoros csoportra esik: helyi érdekű vasutak, Hangya-szövetkezetek, parcellázó telekkft.-k (1935–1939); a Weiss Manfréd-cégek, film- és sajtócégek, vidéki bankok (1940–1944).</li>
   <li><b>A cégtípus szervezi.</b> Az azonos típusú cégek közti kapcsolatok aránya 23%-ról (1920–1924) 69%-ra (1935–1939) nő.</li>
   <li><b>1938–1942: új szereplők.</b> Kb. háromszor annyi új jegyző lép be egyszerre több cégnél, mint korábban, és 1940–1944-ben az erős kapcsolatok háromnegyedét ilyen új személyek hordozzák. Ez összefér a zsidótörvények nyomán végrehajtott vezetőcserékkel, de ugyanebbe az irányba hat a visszacsatolt területek cégeinek bejegyzése és a cégjogi átjegyzések hulláma is; a forrás önmagában nem dönti el, melyik mennyit számít.</li></ul>
   <p class="muted">Egy cégjegyzési okirat egy-egy bejelentést rögzít, nem a teljes igazgatóságot, ezért a háló időablakonkénti keresztmetszet. Ez a rész személyneveket nem közöl.</p>
   <img src="{P}img/cegjegyzes_halo_idosor_{L}.png" alt="A cégjegyzési háló idősora">
   <img src="{P}img/cegjegyzes_halo_gerinc_{L}.png" alt="Összefonódott cégek 1935–1939 és 1940–1944">''',
'en': '''<h4>The company-signature network 1920–1944</h4>
   <p>From the full series of notarial deeds (1920–1944) we built the network of firms in five-year windows. Two firms are linked if their shared signatories occur significantly more often than chance (hypergeometric test).</p>
   <ul><li><b>No city-wide core.</b> In every period the network breaks into many small, tight groups: local railways, Hangya cooperatives, plot-selling limited companies (1935–1939); the Weiss Manfréd firms, film and press companies, provincial banks (1940–1944).</li>
   <li><b>Organised by firm type.</b> The share of links between firms of the same type rises from 23% (1920–1924) to 69% (1935–1939).</li>
   <li><b>1938–1942: new actors.</b> About three times as many new signatories as before appear at several firms at once, and in 1940–1944 three quarters of the strong links are carried by such new persons. This is consistent with management changes following the anti-Jewish laws, but the registration of firms from the re-annexed territories and a wave of company-law re-registrations point the same way; the source alone cannot tell how much each counts.</li></ul>
   <p class="muted">A signature deed records a single registration, not the full board, so the network is a cross-section per window. This section does not show personal names.</p>
   <img src="{P}img/cegjegyzes_halo_idosor_{L}.png" alt="Time series of the company-signature network">
   <img src="{P}img/cegjegyzes_halo_gerinc_{L}.png" alt="Interlocked firms 1935–1939 and 1940–1944">''',
'de': '''<h4>Das Netz der Firmenzeichnungen 1920–1944</h4>
   <p>Aus der vollständigen Reihe der Notariatsurkunden (1920–1944) haben wir das Netz der Firmen in Fünfjahresfenstern aufgebaut. Zwei Firmen sind verbunden, wenn ihre gemeinsamen Zeichner signifikant häufiger als zufällig vorkommen (hypergeometrischer Test).</p>
   <ul><li><b>Kein städtischer Kern.</b> In jedem Zeitraum zerfällt das Netz in viele kleine, enge Gruppen: Lokalbahnen, Hangya-Genossenschaften, Parzellierungsgesellschaften (1935–1939); die Weiss-Manfréd-Firmen, Film- und Pressefirmen, Provinzbanken (1940–1944).</li>
   <li><b>Nach Firmentyp geordnet.</b> Der Anteil der Verbindungen zwischen Firmen desselben Typs steigt von 23 % (1920–1924) auf 69 % (1935–1939).</li>
   <li><b>1938–1942: neue Akteure.</b> Etwa dreimal so viele neue Zeichner wie zuvor treten gleichzeitig bei mehreren Firmen auf, und 1940–1944 werden drei Viertel der starken Verbindungen von solchen neuen Personen getragen. Das ist mit Leitungswechseln infolge der Judengesetze vereinbar, doch wirken die Eintragung von Firmen aus den rückgegliederten Gebieten und eine Welle firmenrechtlicher Umschreibungen in dieselbe Richtung; die Quelle allein entscheidet nicht, was wie viel ausmacht.</li></ul>
   <p class="muted">Eine Zeichnungsurkunde hält eine einzelne Anmeldung fest, nicht den ganzen Vorstand; das Netz ist daher ein Querschnitt je Zeitfenster. Dieser Abschnitt nennt keine Personennamen.</p>
   <img src="{P}img/cegjegyzes_halo_idosor_{L}.png" alt="Zeitreihe des Zeichnungsnetzes">
   <img src="{P}img/cegjegyzes_halo_gerinc_{L}.png" alt="Verflochtene Firmen 1935–1939 und 1940–1944">''',
'fr': '''<h4>Le réseau des signatures d’entreprises, 1920–1944</h4>
   <p>À partir de la série complète des actes notariés (1920–1944), nous avons construit le réseau des entreprises par fenêtres de cinq ans. Deux entreprises sont liées si leurs signataires communs apparaissent significativement plus souvent que le hasard (test hypergéométrique).</p>
   <ul><li><b>Pas de noyau à l’échelle de la ville.</b> À chaque période, le réseau se fragmente en nombreux petits groupes serrés : chemins de fer d’intérêt local, coopératives Hangya, sociétés de lotissement (1935–1939) ; entreprises Weiss Manfréd, sociétés de cinéma et de presse, banques de province (1940–1944).</li>
   <li><b>Organisé par type d’entreprise.</b> La part des liens entre entreprises de même type passe de 23 % (1920–1924) à 69 % (1935–1939).</li>
   <li><b>1938–1942 : de nouveaux acteurs.</b> Environ trois fois plus de nouveaux signataires qu’auparavant apparaissent simultanément dans plusieurs entreprises, et en 1940–1944 les trois quarts des liens forts sont portés par ces nouvelles personnes. Cela concorde avec les changements de direction consécutifs aux lois antijuives, mais l’enregistrement d’entreprises des territoires réannexés et une vague de réinscriptions au registre vont dans le même sens ; la source seule ne permet pas de faire la part de chacun.</li></ul>
   <p class="muted">Un acte de signature enregistre une déclaration ponctuelle, non le conseil complet ; le réseau est donc une coupe par fenêtre. Cette section ne donne pas de noms de personnes.</p>
   <img src="{P}img/cegjegyzes_halo_idosor_{L}.png" alt="Série temporelle du réseau des signatures">
   <img src="{P}img/cegjegyzes_halo_gerinc_{L}.png" alt="Entreprises imbriquées 1935–1939 et 1940–1944">''',
}
CLQ = {
'hu': '''<h4>Mely ágazatok települnek egymás mellé? 1917–1949</h4>
   <p>Az együtt-telepedési hányados azt méri, hogy egy ágazat tételeinek tíz legközelebbi szomszédja között hányszor gyakoribb egy másik ágazat, mint a városi arány alapján várnánk (szignifikancia: véletlen címkecsere).</p>
   <ul><li>Harminc éven át két tartós együttes van: a <b>ruházati</b> (textil, személyi szolgáltatás, bőr- és cipőipar) és az <b>ipari–szállítási</b> (fuvarozás, fa-, gép- és fémipar). A kettő kerüli egymást: a textil és az építőipar, a fuvarozás és a bankok, ügyvédek, orvosok a legtöbb vizsgált évben távol települnek.</li>
   <li>A kereskedelem és a vendéglátás saját tömbjei 1917 és 1949 között feloldódnak, a fuvarozás, a bányászat és energia, a bőr- és a textilipar megtartja negyedét.</li></ul>
   <img src="{P}img/agazati_egyutt_telepedes_{L}.png" alt="Ágazati együtt-telepedés 1917–1949">''',
'en': '''<h4>Which sectors settle next to each other? 1917–1949</h4>
   <p>The co-location quotient measures how much more often another sector occurs among the ten nearest neighbours of a sector’s entries than its city-wide share would suggest (significance: random label swaps).</p>
   <ul><li>For thirty years there are two lasting clusters: <b>clothing</b> (textiles, personal services, leather and shoes) and <b>industry–transport</b> (carting, wood, machinery and metal). The two avoid each other: textiles and construction, transport and banks, lawyers, doctors settle apart in most years studied.</li>
   <li>The own clusters of trade and catering dissolve between 1917 and 1949, while transport, mining and energy, leather and textiles keep their quarters.</li></ul>
   <img src="{P}img/agazati_egyutt_telepedes_{L}.png" alt="Sectoral co-location 1917–1949">''',
'de': '''<h4>Welche Branchen siedeln nebeneinander? 1917–1949</h4>
   <p>Der Kolokationsquotient misst, wie viel häufiger eine andere Branche unter den zehn nächsten Nachbarn der Einträge einer Branche vorkommt, als ihr städtischer Anteil erwarten ließe (Signifikanz: zufällige Vertauschung der Branchen).</p>
   <ul><li>Dreißig Jahre lang gibt es zwei beständige Gruppen: <b>Bekleidung</b> (Textil, persönliche Dienstleistungen, Leder und Schuhe) und <b>Industrie–Verkehr</b> (Fuhrwesen, Holz-, Maschinen- und Metallindustrie). Beide meiden einander: Textil und Bauwesen, Verkehr und Banken, Anwälte, Ärzte siedeln in den meisten untersuchten Jahren getrennt.</li>
   <li>Die eigenen Ballungen von Handel und Gastgewerbe lösen sich zwischen 1917 und 1949 auf, Verkehr, Bergbau und Energie, Leder und Textil behalten ihre Viertel.</li></ul>
   <img src="{P}img/agazati_egyutt_telepedes_{L}.png" alt="Branchen-Kolokation 1917–1949">''',
'fr': '''<h4>Quels secteurs s’installent côte à côte ? 1917–1949</h4>
   <p>Le quotient de co-localisation mesure combien de fois plus souvent un autre secteur figure parmi les dix plus proches voisins des entrées d’un secteur que ne le laisserait attendre sa part dans la ville (signification : permutations aléatoires des secteurs).</p>
   <ul><li>Pendant trente ans, deux ensembles durables : l’<b>habillement</b> (textile, services à la personne, cuir et chaussure) et l’<b>industrie–transport</b> (camionnage, bois, mécanique et métaux). Les deux s’évitent : textile et bâtiment, transports et banques, avocats, médecins s’installent à distance la plupart des années étudiées.</li>
   <li>Les regroupements propres du commerce et de la restauration se dissolvent entre 1917 et 1949, tandis que transports, mines et énergie, cuir et textile gardent leurs quartiers.</li></ul>
   <img src="{P}img/agazati_egyutt_telepedes_{L}.png" alt="Co-localisation sectorielle 1917–1949">''',
}
BELSO = '<p class="muted">Belső: N006–N009.</p>'
for root in (R + '/hallo-budapest', R + '/hallo-budapest_belso'):
    belso = root.endswith('_belso')
    for lang in ('hu', 'en', 'de', 'fr'):
        f = f'{root}/index.html' if lang == 'hu' else f'{root}/{lang}/index.html'
        s = open(f, encoding='utf-8').read()
        if 'cegjegyzes_halo_idosor_' in s: print('már kész', f); continue
        P = '' if lang == 'hu' else '../'
        for blk in (LI[lang], HALO[lang], CLQ[lang]): assert '`' not in blk and '${' not in blk
        # (1) Földrajzi-e: a pontlista vége a H003-as ábra előtt
        a = s.index('async function viewCegek'); i = s.index('img/H003_abra1_foldrajzi_proba.png', a); u = s.rindex('</ul>', a, i)
        s = s[:u] + LI[lang] + s[u:]
        # (2) a háló időben: a tőkeáramlás-ábra img-je után
        j = s.index(f'img/halo_idoben_tokearamlas_{lang}.png', a); k = s.index('>', j) + 1
        s = s[:k] + '\n   ' + HALO[lang].replace('{P}', P).replace('{L}', lang) + ('\n   ' + BELSO if belso else '') + s[k:]
        # (3) Ipartopográfia: a csomópont-ábra után
        b = s.index('async function viewIpar'); m = s.index('img/200_abra5_csomopontok_terkep.png', b); k = s.index('>', m) + 1
        s = s[:k] + '\n   ' + CLQ[lang].replace('{P}', P).replace('{L}', lang) + s[k:]
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
os.makedirs(R + '/hallo-budapest/img', exist_ok=True)
for fn in os.listdir(IMG): shutil.copy(IMG + fn, R + '/hallo-budapest/img/' + fn)
