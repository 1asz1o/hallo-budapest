# 272 – Háztulajdon fül: új szakasz a Részletesen csoportban (bérszint és foglalkozás helyenként, 1929–1936), térképpel, 4 nyelven;
# valamint a „Még rendszerezendő elemzések” lapról a „Helyenként eltérő összefüggések” doboz törlése (az elemzés elkészült, lásd a 272-es jelentést).
# Csak összesítések, nevek és egyedi lakóhelyek nélkül. A szakasz a 256-os mintát követi (K256 / k256Inject / nrmRun).
# Használat: honlap_fix272.py be.html ki.html hu|en|de|fr abra_mappa
import sys, base64
be, ki, lang, ad = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
h = open(be, encoding='utf-8').read()
A = ' data-k272="1"'
b64 = base64.b64encode(open(f'{ad}/272_honlap_abra_{lang}.png', 'rb').read()).decode()
IMG = '<img' + A + ' src="data:image/png;base64,' + b64 + '" alt="{alt}" style="width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)">'

T = {
'hu': dict(
 doboz='Helyenként eltérő összefüggések',
 cim='Bérszint és foglalkozás helyenként, 1929–1936',
 p1='Drágább házban nagyobb eséllyel lakott orvos, jogász vagy köztisztviselő (az „Egészségügy” és a „Jog, közigazgatás, hatóság” ágazat). Mindenütt ugyanolyan erős volt ez az összefüggés? A ház 1933-as bérjövedelmét az 1929-es és az 1936-os telefonkönyv személyes előfizetőinek ágazatával vetettük össze (9 926, illetve 7 666 lakó).',
 li=['<b>Buda és Pest között nincs különbség.</b> Egy 2,7-szer nagyobb bérjövedelmű házra az esélyhányados 1929-ben Budán 1,36, Pesten 1,37 volt; 1936-ban az egész városban 1,22.',
     '<b>A különbség Pesten belül van.</b> Helyi számítással, amely minden ház körül csak a legközelebbi 500 lakót veszi figyelembe, az összefüggés a VI–IX. kerületben a legerősebb (a VIII. kerületben a helyi esélyhányados mediánja 1,76), a Belvárosban és a Lipótvárosban a leggyengébb (1,05, illetve 1,16). Ott szinte minden ház drága volt, így a bérszint kevéssé különítette el, hol laknak orvosok és jogászok; a VIII. kerületben viszont a drágább házakban tömörültek.',
     '<b>A helyi eltérések nem a véletlen művei.</b> Amikor a házak helyét 99-szer véletlenszerűen összekevertük, a helyi becslések egyszer sem szóródtak annyira, mint a valóságban. 1929-ben a szignifikáns foltok a VIII. kerületben és Buda I. kerületében vannak.',
     '<b>1936-ban ugyanez a sorrend, gyengébben.</b> Ekkor az összefüggést nagyrészt a ház nagysága (emeletszáma) magyarázza, és helyi szinten már csak a VIII. kerület egy kis foltja szignifikáns.'],
 k='A bérjövedelem és a foglalkozás összefüggésének helyi erőssége, 1929 és 1936',
 alt='Két térkép Budapestről 250 m-es négyzetekkel: az összefüggés helyi erőssége 1929-ben és 1936-ban',
 a='A szín az esélyhányados egy 2,7-szer nagyobb bérjövedelmű házra: narancs az erős, fehér a semleges, lila a negatív összefüggés. Teli szín és keret: a helyi próbák korrigált küszöbe szerint szignifikáns; halvány: nem szignifikáns. Helyi logisztikus regresszió (adaptív bisquare súlyozás, a legközelebbi 500 lakó, AICc szerint választva), 250 m-es négyzetek középpontjában. Bérjövedelem: a ház 1933-as adóköteles és adómentes bérjövedelme. Budapesti ingatlanok címtára, 1933 (FSZEK BEA); budapesti telefonkönyvek 1929, 1936 (Hungaricana); saját feldolgozás. © 2026 Ferenczi László, CC BY 4.0.',
 m='A bérjövedelem a ház egészére vonatkozik, nem egy-egy lakásra, és a minta csak telefon-előfizetőket tartalmaz. Az eredmény együttjárást mutat, nem okot. Csak összesítések; nevek és egyedi lakóhelyek nélkül.'),
'en': dict(
 doboz='Relationships that differ from place to place',
 cim='Rent level and occupation from place to place, 1929–1936',
 p1='Doctors, lawyers and officials (the “Health” and “Law, administration, authorities” sectors) were more likely to live in more expensive houses. Was this relationship equally strong everywhere? We compared each house’s 1933 rental income with the sector of the personal subscribers living there in the 1929 and 1936 telephone directories (9,926 and 7,666 residents).',
 li=['<b>Buda and Pest do not differ.</b> For a house with 2.7 times the rental income, the odds ratio in 1929 was 1.36 in Buda and 1.37 in Pest; in 1936 it was 1.22 for the whole city.',
     '<b>The difference lies within Pest.</b> In a local calculation that takes into account only the 500 nearest residents around each house, the relationship is strongest in districts VI–IX (in district VIII the median local odds ratio is 1.76) and weakest in the Inner City and Lipótváros (1.05 and 1.16). There almost every house was expensive, so the rent level did little to separate where doctors and lawyers lived; in district VIII, by contrast, they clustered in the more expensive houses.',
     '<b>The local differences are not due to chance.</b> When we shuffled the locations of the houses 99 times at random, the local estimates never varied as much as in reality. In 1929 the significant clusters lie in district VIII and in district I in Buda.',
     '<b>Same order in 1936, but weaker.</b> By then the relationship is largely explained by the size of the house (number of floors), and locally only a small cluster in district VIII remains significant.'],
 k='Local strength of the relationship between rental income and occupation, 1929 and 1936',
 alt='Two maps of Budapest in 250 m squares: the local strength of the relationship in 1929 and 1936',
 a='Colour shows the odds ratio for a house with 2.7 times the rental income: orange strong, white neutral, purple negative. Full colour with outline: significant at the adjusted threshold for local tests; faded: not significant. Local logistic regression (adaptive bisquare weighting, the 500 nearest residents, chosen by AICc), estimated at the centres of 250 m squares. Rental income: the house’s taxable and tax-exempt rental income in 1933. Budapest house-owner register 1933 (Budapesti ingatlanok címtára), FSZEK BEA; Budapest telephone directories 1929, 1936 (Hungaricana); own processing. © 2026 László Ferenczi, CC BY 4.0.',
 m='Rental income refers to the whole house, not to individual flats, and the sample includes only telephone subscribers. The result shows association, not cause. Aggregates only; no names or individual residences.'),
'de': dict(
 doboz='Zusammenhänge, die von Ort zu Ort verschieden sind',
 cim='Mietniveau und Beruf von Ort zu Ort, 1929–1936',
 p1='Ärzte, Juristen und Beamte (die Branchen „Gesundheit“ und „Recht, Verwaltung, Behörden“) wohnten mit höherer Chance in teureren Häusern. War dieser Zusammenhang überall gleich stark? Wir haben die Mieteinnahmen jedes Hauses von 1933 mit der Branche der dort wohnenden privaten Teilnehmer der Telefonbücher von 1929 und 1936 verglichen (9 926 bzw. 7 666 Bewohner).',
 li=['<b>Buda und Pest unterscheiden sich nicht.</b> Für ein Haus mit 2,7-fachen Mieteinnahmen betrug die Odds Ratio 1929 in Buda 1,36 und in Pest 1,37; 1936 in der ganzen Stadt 1,22.',
     '<b>Der Unterschied liegt innerhalb von Pest.</b> In einer lokalen Berechnung, die um jedes Haus nur die 500 nächsten Bewohner berücksichtigt, ist der Zusammenhang in den Bezirken VI–IX am stärksten (im VIII. Bezirk liegt der Median der lokalen Odds Ratio bei 1,76) und in der Innenstadt und der Leopoldstadt am schwächsten (1,05 bzw. 1,16). Dort war fast jedes Haus teuer, sodass das Mietniveau kaum trennte, wo Ärzte und Juristen wohnten; im VIII. Bezirk dagegen konzentrierten sie sich in den teureren Häusern.',
     '<b>Die lokalen Unterschiede sind kein Zufall.</b> Als wir die Lage der Häuser 99-mal zufällig vertauschten, streuten die lokalen Schätzungen kein einziges Mal so stark wie in Wirklichkeit. 1929 liegen die signifikanten Cluster im VIII. Bezirk und im I. Bezirk in Buda.',
     '<b>1936 dieselbe Reihenfolge, aber schwächer.</b> Nun erklärt vor allem die Größe des Hauses (Zahl der Stockwerke) den Zusammenhang, und lokal ist nur noch ein kleiner Cluster im VIII. Bezirk signifikant.'],
 k='Lokale Stärke des Zusammenhangs zwischen Mieteinnahmen und Beruf, 1929 und 1936',
 alt='Zwei Karten von Budapest in 250-m-Quadraten: die lokale Stärke des Zusammenhangs 1929 und 1936',
 a='Die Farbe zeigt die Odds Ratio für ein Haus mit 2,7-fachen Mieteinnahmen: orange stark, weiß neutral, violett negativ. Volle Farbe mit Rand: signifikant nach der korrigierten Schwelle für lokale Tests; blass: nicht signifikant. Lokale logistische Regression (adaptive Bisquare-Gewichtung, die 500 nächsten Bewohner, nach AICc gewählt), geschätzt in den Mittelpunkten von 250-m-Quadraten. Mieteinnahmen: steuerpflichtige und steuerfreie Mieteinnahmen des Hauses 1933. Budapester Hauseigentümerverzeichnis 1933 (Budapesti ingatlanok címtára), FSZEK BEA; Budapester Telefonbücher 1929, 1936 (Hungaricana); eigene Auswertung. © 2026 László Ferenczi, CC BY 4.0.',
 m='Die Mieteinnahmen beziehen sich auf das ganze Haus, nicht auf einzelne Wohnungen, und die Stichprobe umfasst nur Telefonteilnehmer. Das Ergebnis zeigt einen Zusammenhang, keine Ursache. Nur Aggregate; ohne Namen und einzelne Wohnorte.'),
'fr': dict(
 doboz='Des relations qui varient selon les lieux',
 cim='Niveau des loyers et profession selon les lieux, 1929–1936',
 p1='Médecins, juristes et fonctionnaires (secteurs « Santé » et « Droit, administration, autorités ») avaient plus de chances d’habiter des immeubles plus chers. Cette relation était-elle partout aussi forte ? Nous avons comparé le revenu locatif de chaque immeuble en 1933 avec le secteur des abonnés particuliers qui y habitaient dans les annuaires téléphoniques de 1929 et 1936 (9 926 et 7 666 habitants).',
 li=['<b>Buda et Pest ne diffèrent pas.</b> Pour un immeuble au revenu locatif 2,7 fois plus élevé, le rapport de cotes était en 1929 de 1,36 à Buda et de 1,37 à Pest ; en 1936, de 1,22 pour toute la ville.',
     '<b>La différence se situe à l’intérieur de Pest.</b> Dans un calcul local qui ne prend en compte, autour de chaque immeuble, que les 500 habitants les plus proches, la relation est la plus forte dans les arrondissements VI à IX (dans le VIIIe, la médiane du rapport de cotes local est de 1,76) et la plus faible dans le centre (Belváros) et à Lipótváros (1,05 et 1,16). Là, presque tous les immeubles étaient chers, si bien que le niveau des loyers distinguait peu où habitaient médecins et juristes ; dans le VIIIe, en revanche, ils se concentraient dans les immeubles les plus chers.',
     '<b>Les différences locales ne sont pas dues au hasard.</b> Lorsque nous avons permuté au hasard l’emplacement des immeubles 99 fois, les estimations locales n’ont jamais varié autant que dans la réalité. En 1929, les foyers significatifs se trouvent dans le VIIIe arrondissement et dans le Ier, à Buda.',
     '<b>Même ordre en 1936, mais plus faible.</b> La relation s’explique alors surtout par la taille de l’immeuble (nombre d’étages), et localement seul un petit foyer du VIIIe arrondissement reste significatif.'],
 k='Force locale de la relation entre revenu locatif et profession, 1929 et 1936',
 alt='Deux cartes de Budapest en carrés de 250 m : la force locale de la relation en 1929 et 1936',
 a='La couleur indique le rapport de cotes pour un immeuble au revenu locatif 2,7 fois plus élevé : orange fort, blanc neutre, violet négatif. Couleur pleine avec contour : significatif selon le seuil corrigé des tests locaux ; pâle : non significatif. Régression logistique locale (pondération bisquare adaptative, les 500 habitants les plus proches, choisis par l’AICc), estimée au centre de carrés de 250 m. Revenu locatif : revenu locatif imposable et exonéré de l’immeuble en 1933. Registre des propriétaires de Budapest 1933 (Budapesti ingatlanok címtára), FSZEK BEA ; annuaires téléphoniques de Budapest 1929, 1936 (Hungaricana) ; traitement propre. © 2026 László Ferenczi, CC BY 4.0.',
 m='Le revenu locatif concerne l’immeuble entier, non des logements individuels, et l’échantillon ne comprend que des abonnés au téléphone. Le résultat montre une association, non une cause. Agrégats uniquement ; sans noms ni domiciles individuels.'),
}[lang]

# 1) a tervdoboz törlése a „Még rendszerezendő elemzések” lapról
NYIT = '<div class="sect" style="margin:14px 0;padding:10px 12px;border-left:3px solid #9ECAE1"><h3 style="margin:0 0 6px">'
i = h.find('function viewTervezett(){'); j = h.find('\nfunction ', i + 10); assert i > 0 and j > i
b = h[i:j]; a1 = NYIT + T['doboz'] + '</h3>'
assert b.count(a1) == 1, (lang, b.count(a1))
p = b.find(a1)
kov = [x for x in (b.find(NYIT, p + len(a1)), b.find('<p class="muted">©', p + len(a1))) if x > p]; q = min(kov)
torolt = b[p:q]
assert torolt.count('<div') == torolt.count('</div>') == 1, (lang, torolt.count('<div'), torolt.count('</div>'))
b = b[:p] + b[q:]; h = h[:i] + b + h[j:]
# 2) az új szakasz (a 256-os K256 mintájára), cím a Részletesen csoportba
for s in [T['p1'], T['a'], T['m'], T['k'], T['alt'], T['cim']] + T['li']: assert '`' not in s and '${' not in s and "'" not in s, s[:40]
html = (f'<p{A}>{T["p1"]}</p><ul{A}>' + ''.join(f'<li>{x}</li>' for x in T['li']) + '</ul>'
        + f'<p class="abracim"{A}><b>{T["k"]}</b></p>' + IMG.format(alt=T['alt']) + f'<p class="abraal"{A}>{T["a"]}</p><p class="muted"{A}>{T["m"]}</p>')
blokk = ("/* 272: Bérszint és foglalkozás helyenként – a Háztulajdon fül szakasza (csak összesítések, nevek nélkül) */\n"
         f"const K272={{cim:'{T['cim']}',html:`{html}`}};\nNRM_R[K272.cim]='reszl';\n"
         "function k272Inject(res){ if(VIEW!=='haztulajdon'||!res||res.querySelector('[data-k272]')) return false;\n"
         "  const t=document.createElement('template'); t.innerHTML='<h4 data-k272=\"1\"></h4>'+K272.html; t.content.firstChild.textContent=K272.cim; res.append(t.content); return true; }\n")
assert 'data-k272' not in h and 'K272' not in h
horgony = '/* 257: '; assert h.count(horgony) == 1, (lang, h.count(horgony))
h = h.replace(horgony, blokk + horgony)
hivas = 'if(k257Inject(res)) full=true;'; assert h.count(hivas) == 1
h = h.replace(hivas, hivas + ' if(k272Inject(res)) full=true;')
open(ki, 'w', encoding='utf-8').write(h)
print('ok', lang, '| törölve', len(torolt), 'karakter, maradt doboz:', b.count(NYIT), '| szakasz +', len(blokk), 'karakter')
