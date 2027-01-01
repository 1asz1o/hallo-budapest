"""B020 – A „Bűnös” város fül jobb panelje, 1945–1949: a megfigyelés a lakosságarányos kerületi eredményhez igazítva (4 nyelv)."""
import os, sys
ROOT = sys.argv[1]
R = {
 'hu': ("A térképre tett vádlottak lakóhelye egyenletesebben oszlik el a városban, és a budai kerületek (Lágymányos, Pasarét, a XI–XII. kerület) aránya feltűnően nagyobb, mint a korábbi időszakokban.",
        "A térképre tett vádlottak lakóhelye egyenletesebben oszlik el a városban, mint korábban. Lakosságarányosan (kerületi arány nézet) a Belvárosban, a II. és az I. kerületben a legtöbb a vádlott (9–10,5 ezer lakosra), a budai villanegyedekben (XI–XII.) is átlag feletti, a munkáskerületekben (X., XIII.) a legkevesebb (2–3,5). Minél nagyobb volt 1930-ban egy kerületben a tisztviselők, szabadfoglalkozásúak és házicselédek aránya, annál több a vádlott; az ipari munkások arányával fordított az összefüggés."),
 'en': ("Mapped defendants are spread more evenly across the city, and the Buda districts (Lágymányos, Pasarét, districts XI–XII) have a markedly larger share than in earlier periods.",
        "Mapped defendants are spread more evenly across the city than before. Relative to population (district rate view), the Inner City and districts II and I have the most defendants (9–10.5 per 1,000 inhabitants); the Buda villa districts (XI–XII) are also above average, and the working-class districts (X, XIII) the lowest (2–3.5). The larger the share of officials, professionals and domestic servants in a district in 1930, the more defendants; the relationship with the share of industrial workers is the reverse."),
 'de': ("Die kartierten Angeklagten verteilen sich gleichmäßiger über die Stadt, und die Budaer Bezirke (Lágymányos, Pasarét, XI.–XII. Bezirk) haben einen deutlich größeren Anteil als zuvor.",
        "Die kartierten Angeklagten verteilen sich gleichmäßiger über die Stadt als zuvor. Bezogen auf die Bevölkerung (Ansicht Bezirksrate) gibt es in der Innenstadt sowie im II. und I. Bezirk die meisten Angeklagten (9–10,5 je 1.000 Einwohner); auch die Budaer Villenbezirke (XI.–XII.) liegen über dem Durchschnitt, die Arbeiterbezirke (X., XIII.) am niedrigsten (2–3,5). Je höher 1930 der Anteil der Beamten, Freiberufler und Hausangestellten in einem Bezirk war, desto mehr Angeklagte; mit dem Anteil der Industriearbeiter ist der Zusammenhang umgekehrt."),
 'fr': ("Les accusés cartographiés se répartissent plus uniformément dans la ville, et les arrondissements de Buda (Lágymányos, Pasarét, XIe–XIIe) y pèsent nettement plus qu’auparavant.",
        "Les accusés cartographiés se répartissent plus uniformément dans la ville qu’auparavant. Rapporté à la population (vue taux par arrondissement), le centre-ville et les IIe et Ier arrondissements comptent le plus d’accusés (9 à 10,5 pour 1 000 habitants) ; les quartiers résidentiels de Buda (XIe–XIIe) sont aussi au-dessus de la moyenne, les arrondissements ouvriers (Xe, XIIIe) au plus bas (2 à 3,5). Plus la part des fonctionnaires, professions libérales et domestiques était élevée en 1930 dans un arrondissement, plus les accusés sont nombreux ; la relation avec la part des ouvriers d’industrie est inverse."),
}
for root in ('hallo-budapest', 'hallo-budapest_belso'):
    for lang, (a, b) in R.items():
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        s = open(p, encoding='utf-8').read()
        if b in s: print('már kész', p); continue
        if s.count(a) != 1: raise SystemExit(f'horgony {s.count(a)}x {p}')
        open(p, 'w', encoding='utf-8').write(s.replace(a, b)); print('ok', p)
