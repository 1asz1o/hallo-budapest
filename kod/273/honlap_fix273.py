# 273 – Ipartopográfia fül: új szakasz a Részletesen csoportban, a „Tíz idősík együtt (1906–1950)” szakasz után
# (városrészek felemelkedése és lecsúszása, 1906–1950), ábrával, 4 nyelven;
# valamint a „Még rendszerezendő elemzések” lapról az utolsó tervdoboz („Városrészek felemelkedése és lecsúszása”) törlése,
# helyén egy rövid megjegyzéssel, hogy jelenleg nincs ilyen elemzés.
# Csak cellánkénti összesítések, nevek és egyedi lakóhelyek nélkül. A szakasz a 272-es mintát követi (K272 / k272Inject / nrmRun),
# de nem a lista végére, hanem a „Tíz idősík együtt” szakasz után kerül; az ábra nem kap sorszámot, így a többi ábra számozása nem változik.
# Használat: honlap_fix273.py be.html ki.html hu|en|de|fr abra_mappa
import sys, base64
be, ki, lang, ad = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
h = open(be, encoding='utf-8').read()
A = ' data-k273="1"'
b64 = base64.b64encode(open(f'{ad}/273_abra1_{lang}.png', 'rb').read()).decode()
IMG = '<img' + A + ' src="data:image/png;base64,' + b64 + '" alt="{alt}" style="width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)">'

T = {
'hu': dict(
 doboz='Városrészek felemelkedése és lecsúszása',
 ures='Jelenleg nincs ilyen elemzés: az eddigi tervek elkészültek, eredményeik a megfelelő füleken olvashatók.',
 utan='Tíz idősík együtt (1906–1950): tengelyek, típusok, határok, csomópontok',
 cim='Városrészek felemelkedése és lecsúszása, 1906–1950',
 p1='Változott-e a városrészek társadalmi rangja 1906 és 1950 között, és magával húzza-e egy lecsúszó környezet a szomszédos területet? A várost 500 m-es cellákra osztottuk, és hat kötetben (1906, 1917, 1929, 1936, 1947, 1950) mindegyiket besoroltuk aszerint, hogy személyes előfizetői közül mekkora arányban dolgoztak az egészségügyben, a jogban és közigazgatásban, a pénzügyben vagy a mérnöki és üzleti szolgáltatásban (csak a legalább 10 ismert ágazatú előfizetőt számláló cellák). Két egymást követő kötet között megnéztük, melyik ötödből melyikbe került a cella.',
 li=['<b>Sok mozgás, tartós irány nélkül.</b> Korszakonként a cellák 26–35%-a került feljebb, 29–34%-a lejjebb legalább egy ötöddel; a felső ötödnek csak 36–50%-a maradt a helyén. Az 1906-os felső ötöd 9 cellájából 1950-ben egy volt a felső ötödben. Az elmozdulások többnyire a következő korszakban visszafordultak.',
     '<b>Két tartósabb eltolódás.</b> 1906 és 1917 között a Lipótváros (V.) emelkedett; 1936 és 1947 között, amikor a két rangsor a legkevésbé hasonlított egymásra, az I. kerület emelkedett, a VI. és a VII. csúszott.',
     '<b>A szomszédok nem húzzák magukkal a cellát.</b> A nyers adatban úgy látszik, mintha a cellák a környezetük szintje felé mozdulnának, de ha a kezdőhelyzetet és a változást a lakók két külön felén mérjük, a hatás eltűnik: mérési zaj. A lecsúszás szomszédról szomszédra terjedése sem mutatható ki.',
     '<b>Ahol sok telefon volt, ott alig változott.</b> Az előfizetők sűrűsége szerinti rangban a felső ötöd 91%-a megmaradt.'],
 k='A cellák státuszrangjának mozgása korszakonként, 1906–1950',
 alt='Öt térkép Budapestről 500 m-es cellákkal és egy sávdiagram: mely cellák kerültek feljebb vagy lejjebb az egymást követő kötetek között',
 a='500 m-es cellák, mindkét kötetben legalább 10 ismert ágazatú személyes előfizetővel; a rangot (ötödöket) a két kötetben egyaránt rangot kapó cellák között számoltuk. Narancs: legalább egy ötöddel feljebb; szürke: ugyanabban az ötödben; lila: legalább egy ötöddel lejjebb; jobbra lent az arányok korszakonként. Kerülethatár: 1929. Forrás: budapesti telefonkönyvek (Hungaricana); saját feldolgozás. © 2026 Ferenczi László, CC BY 4.0.',
 m='A rang a telefon-előfizetők összetételét méri, nem a teljes lakosságét; a korai kötetekben kevés cella kap rangot, és ezek a belvárosban vannak. A kerületi számok 5–19 cellán alapulnak. Az eredmény leíró, az elmozdulások okait nem vizsgálja. Csak összesítések; nevek és egyedi lakóhelyek nélkül.'),
'en': dict(
 doboz='The rise and decline of neighbourhoods',
 ures='There are currently no such analyses: the previous plans have been completed, and their results can be found in the relevant tabs.',
 utan='Ten time layers together (1906–1950): axes, types, boundaries, hubs',
 cim='The rise and decline of neighbourhoods, 1906–1950',
 p1='Did the social standing of Budapest’s neighbourhoods change between 1906 and 1950, and does a declining surrounding drag the adjacent area down with it? We divided the city into 500 m cells and, in six volumes (1906, 1917, 1929, 1936, 1947, 1950), ranked each by the share of its personal subscribers working in health, law and administration, finance, or engineering and business services (only cells with at least 10 subscribers of known sector). Between consecutive volumes we recorded which quintile each cell moved from and to.',
 li=['<b>Much movement, no lasting direction.</b> In each period 26–35% of cells moved up and 29–34% moved down by at least one quintile; only 36–50% of the top quintile stayed there. Of the 9 top-quintile cells of 1906, one was in the top quintile in 1950. Most shifts reversed in the following period.',
     '<b>Two more lasting shifts.</b> Between 1906 and 1917 Lipótváros (district V) rose; between 1936 and 1947, when the two rankings were least alike, district I rose and districts VI and VII declined.',
     '<b>Neighbours do not drag a cell along.</b> In the raw data cells seem to move towards the level of their surroundings, but when the starting position and the change are measured on two separate halves of the residents, the effect disappears: it is measurement noise. Nor can decline be shown to spread from neighbour to neighbour.',
     '<b>Where telephones were dense hardly changed.</b> In the ranking by subscriber density, 91% of the top quintile stayed in place.'],
 k='Change in the status rank of cells by period, 1906–1950',
 alt='Five maps of Budapest in 500 m cells and a bar chart: which cells moved up or down between consecutive volumes',
 a='500 m cells with at least 10 personal subscribers of known sector in both volumes; ranks (quintiles) were computed among the cells ranked in both volumes. Orange: up at least one quintile; grey: same quintile; purple: down at least one quintile; bottom right: shares by period. District boundaries: 1929. Source: Budapest telephone directories (Hungaricana); own processing. © 2026 László Ferenczi, CC BY 4.0.',
 m='The rank measures the composition of telephone subscribers, not of the whole population; in the early volumes few cells are ranked, and these are in the inner city. District figures rest on 5–19 cells. The result is descriptive and does not examine the causes of the shifts. Aggregates only; no names or individual residences.'),
'de': dict(
 doboz='Aufstieg und Abstieg der Stadtviertel',
 ures='Derzeit gibt es keine solchen Analysen: Die bisherigen Vorhaben sind abgeschlossen, ihre Ergebnisse stehen in den jeweiligen Reitern.',
 utan='Zehn Zeitschichten zusammen (1906–1950): Achsen, Typen, Grenzen, Knoten',
 cim='Aufstieg und Abstieg der Stadtviertel, 1906–1950',
 p1='Hat sich der soziale Rang der Budapester Viertel zwischen 1906 und 1950 verändert, und zieht eine absteigende Umgebung das benachbarte Gebiet mit nach unten? Wir haben die Stadt in 500-m-Zellen eingeteilt und in sechs Bänden (1906, 1917, 1929, 1936, 1947, 1950) jede Zelle danach eingestuft, welcher Anteil ihrer privaten Teilnehmer im Gesundheitswesen, in Recht und Verwaltung, im Finanzwesen oder in technischen und unternehmensnahen Dienstleistungen tätig war (nur Zellen mit mindestens 10 Teilnehmern bekannter Branche). Zwischen aufeinanderfolgenden Bänden haben wir erfasst, aus welchem in welches Quintil eine Zelle wechselte.',
 li=['<b>Viel Bewegung, keine dauerhafte Richtung.</b> In jedem Zeitraum stiegen 26–35 % der Zellen um mindestens ein Quintil auf und 29–34 % ab; vom obersten Quintil blieben nur 36–50 % dort. Von den 9 Zellen des obersten Quintils 1906 lag 1950 eine im obersten Quintil. Die meisten Verschiebungen kehrten sich im folgenden Zeitraum um.',
     '<b>Zwei dauerhaftere Verschiebungen.</b> Zwischen 1906 und 1917 stieg die Leopoldstadt (V. Bezirk) auf; zwischen 1936 und 1947, als sich die beiden Rangfolgen am wenigsten glichen, stieg der I. Bezirk auf, der VI. und der VII. stiegen ab.',
     '<b>Die Nachbarn ziehen eine Zelle nicht mit.</b> In den Rohdaten scheinen sich Zellen dem Niveau ihrer Umgebung anzunähern; misst man Ausgangslage und Veränderung jedoch an zwei getrennten Hälften der Bewohner, verschwindet der Effekt: Es ist Messrauschen. Auch eine Ausbreitung des Abstiegs von Nachbar zu Nachbar lässt sich nicht nachweisen.',
     '<b>Wo viele Telefone waren, änderte sich kaum etwas.</b> In der Rangfolge nach Teilnehmerdichte blieben 91 % des obersten Quintils an ihrem Platz.'],
 k='Veränderung des Statusrangs der Zellen nach Zeitraum, 1906–1950',
 alt='Fünf Karten von Budapest in 500-m-Zellen und ein Balkendiagramm: welche Zellen zwischen aufeinanderfolgenden Bänden auf- oder abstiegen',
 a='500-m-Zellen mit mindestens 10 privaten Teilnehmern bekannter Branche in beiden Bänden; die Ränge (Quintile) wurden unter den in beiden Bänden eingestuften Zellen berechnet. Orange: mindestens ein Quintil höher; grau: im selben Quintil; violett: mindestens ein Quintil tiefer; unten rechts: Anteile je Zeitraum. Bezirksgrenzen: 1929. Quelle: Budapester Telefonbücher (Hungaricana); eigene Bearbeitung. © 2026 László Ferenczi, CC BY 4.0.',
 m='Der Rang misst die Zusammensetzung der Telefonteilnehmer, nicht der gesamten Bevölkerung; in den frühen Bänden werden nur wenige Zellen eingestuft, und diese liegen in der Innenstadt. Die Bezirkswerte beruhen auf 5–19 Zellen. Das Ergebnis ist beschreibend und untersucht nicht die Ursachen der Verschiebungen. Nur Aggregate; ohne Namen und einzelne Wohnorte.'),
'fr': dict(
 doboz='Ascension et déclin des quartiers',
 ures='Il n’y a actuellement aucune analyse de ce type : les projets précédents ont été réalisés, et leurs résultats figurent dans les onglets correspondants.',
 utan='Dix couches temporelles ensemble (1906–1950) : axes, types, limites, nœuds',
 cim='Ascension et déclin des quartiers, 1906–1950',
 p1='Le rang social des quartiers de Budapest a-t-il changé entre 1906 et 1950, et un environnement en déclin entraîne-t-il la zone voisine dans sa chute ? Nous avons découpé la ville en cellules de 500 m et, dans six volumes (1906, 1917, 1929, 1936, 1947, 1950), classé chacune selon la part de ses abonnés particuliers travaillant dans la santé, le droit et l’administration, la finance ou l’ingénierie et les services aux entreprises (seules les cellules comptant au moins 10 abonnés de secteur connu). Entre deux volumes successifs, nous avons noté de quel quintile à quel quintile chaque cellule est passée.',
 li=['<b>Beaucoup de mouvement, sans direction durable.</b> À chaque période, 26–35 % des cellules sont montées et 29–34 % sont descendues d’au moins un quintile ; seuls 36–50 % du quintile supérieur y sont restés. Des 9 cellules du quintile supérieur de 1906, une seule s’y trouvait en 1950. La plupart des déplacements se sont inversés à la période suivante.',
     '<b>Deux déplacements plus durables.</b> Entre 1906 et 1917, Lipótváros (Ve arrondissement) a progressé ; entre 1936 et 1947, quand les deux classements se ressemblent le moins, le Ier arrondissement a progressé, les VIe et VIIe ont reculé.',
     '<b>Les voisins n’entraînent pas la cellule.</b> Dans les données brutes, les cellules semblent se rapprocher du niveau de leur environnement ; mais si la position de départ et le changement sont mesurés sur deux moitiés distinctes des habitants, l’effet disparaît : c’est du bruit de mesure. La propagation du déclin de voisin en voisin n’est pas démontrable non plus.',
     '<b>Là où les téléphones étaient nombreux, presque rien n’a changé.</b> Dans le classement selon la densité d’abonnés, 91 % du quintile supérieur sont restés en place.'],
 k='Évolution du rang de statut des cellules par période, 1906–1950',
 alt='Cinq cartes de Budapest en cellules de 500 m et un diagramme en barres : quelles cellules sont montées ou descendues entre deux volumes successifs',
 a='Cellules de 500 m comptant au moins 10 abonnés particuliers de secteur connu dans les deux volumes ; les rangs (quintiles) ont été calculés parmi les cellules classées dans les deux volumes. Orange : au moins un quintile plus haut ; gris : même quintile ; violet : au moins un quintile plus bas ; en bas à droite : parts par période. Limites d’arrondissement : 1929. Source : annuaires téléphoniques de Budapest (Hungaricana) ; traitement propre. © 2026 László Ferenczi, CC BY 4.0.',
 m='Le rang mesure la composition des abonnés au téléphone, non celle de toute la population ; dans les premiers volumes, peu de cellules sont classées, et elles se trouvent au centre. Les valeurs par arrondissement reposent sur 5 à 19 cellules. Le résultat est descriptif et n’examine pas les causes des déplacements. Agrégats uniquement ; sans noms ni domiciles individuels.'),
}[lang]

# 1) az utolsó tervdoboz törlése a „Még rendszerezendő elemzések” lapról, helyén rövid megjegyzés
NYIT = '<div class="sect" style="margin:14px 0;padding:10px 12px;border-left:3px solid #9ECAE1"><h3 style="margin:0 0 6px">'
i = h.find('function viewTervezett(){'); j = h.find('\nfunction ', i + 10); assert i > 0 and j > i
b = h[i:j]; a1 = NYIT + T['doboz'] + '</h3>'
assert b.count(a1) == 1 and b.count(NYIT) == 1, (lang, b.count(a1), b.count(NYIT))
p = b.find(a1); q = b.find('<p class="muted">©', p + len(a1)); assert q > p
torolt = b[p:q]
assert torolt.count('<div') == torolt.count('</div>') == 1, (lang, torolt.count('<div'), torolt.count('</div>'))
b = b[:p] + f'<p class="muted" data-k273="1">{T["ures"]}</p> ' + b[q:]; h = h[:i] + b + h[j:]
# 2) az új szakasz a „Tíz idősík együtt” szakasz után (a 272-es K272 mintájára), cím a Részletesen csoportba
for s in [T['p1'], T['a'], T['m'], T['k'], T['alt'], T['cim'], T['utan'], T['ures']] + T['li']: assert '`' not in s and '${' not in s and "'" not in s, s[:40]
assert h.count('<h4>' + T['utan'] + '</h4>') == 1, (lang, 'horgony-szakasz')
assert f"NRM_R={{" in h and f'"{T["utan"]}": "reszl"' in h, (lang, 'NRM_R kulcs')
html = (f'<p{A}>{T["p1"]}</p><ul{A}>' + ''.join(f'<li>{x}</li>' for x in T['li']) + '</ul>'
        + f'<p class="abracim"{A}><b>{T["k"]}</b></p>' + IMG.format(alt=T['alt']) + f'<p class="abraal"{A}>{T["a"]}</p><p class="muted"{A}>{T["m"]}</p>')
blokk = ("/* 273: Városrészek felemelkedése és lecsúszása – az Ipartopográfia fül szakasza a „Tíz idősík együtt” után (csak összesítések, nevek nélkül) */\n"
         f"const K273={{cim:'{T['cim']}',utan:'{T['utan']}',html:`{html}`}};\nNRM_R[K273.cim]='reszl';\n"
         "function k273Inject(res){ if(VIEW!=='ipartopografia'||!res||res.querySelector('[data-k273]')) return false;\n"
         "  const t=document.createElement('template'); t.innerHTML='<h4 data-k273=\"1\"></h4>'+K273.html; t.content.firstChild.textContent=K273.cim;\n"
         "  const hs=[...res.children].filter(x=>x.tagName==='H4'), i=hs.findIndex(x=>(x.dataset.nrm||x.textContent).trim()===K273.utan), kov=i>=0?hs[i+1]:null;\n"
         "  if(kov) kov.before(t.content); else res.append(t.content); return true; }\n")
assert 'K273' not in h
horgony = '/* 257: '; assert h.count(horgony) == 1, (lang, h.count(horgony))
h = h.replace(horgony, blokk + horgony)
hivas = 'if(k272Inject(res)) full=true;'; assert h.count(hivas) == 1
h = h.replace(hivas, hivas + ' if(k273Inject(res)) full=true;')
open(ki, 'w', encoding='utf-8').write(h)
print('ok', lang, '| törölve', len(torolt), 'karakter, maradt doboz:', b.count(NYIT), '| szakasz +', len(blokk), 'karakter')
