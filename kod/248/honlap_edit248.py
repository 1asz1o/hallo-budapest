# 248 – Ipartopográfia: évenkénti adatlépcső-táblázat, évfüggő „Mit mutat” szöveg,
# javított fejléc (cella- és utcaszám a jelenlegi rétegekből), utcamódú súgószöveg;
# szerkesztő: a mentett HTML-ben a keretdomain-es abszolút URL-ek relatívvá alakítása, képnagyítás.
# Futtatás: python3 honlap_edit248.py <pub_mappa>
import sys, re, json
PUB = sys.argv[1].rstrip('/') + '/'

# Adatlépcsők (a 248-as számításból: szaknévsor-CSV-k, elofizetok_EV.json, élő racs-rétegek)
T = {
 1917: dict(sz=15525, hsz=15525, sag=14730, kot=12929, kotag=12272, geo=None,  bt=19087, agsz=10713, agb=5347,  agl=892,  nincs=2135,  c=81,  ct=15063, u=398, ut=14679),
 1929: dict(sz=29087, hsz=25376, sag=28401, kot=24207, kotag=23654, geo=25306, bt=37484, agsz=20324, agb=None,  agl=None, nincs=17160, c=106, ct=23005, u=496, ut=18759),
 1936: dict(sz=37591, hsz=27325, sag=35704, kot=10739, kotag=10284, geo=None,  bt=33297, agsz=9471,  agb=10582, agl=1828, nincs=11416, c=108, ct=19289, u=541, ut=19029),
 1947: dict(sz=16794, hsz=11671, sag=11546, kot=5691,  kotag=3875,  geo=None,  bt=17752, agsz=3838,  agb=8007,  agl=540,  nincs=5367,  c=62,  ct=10300, u=359, ut=9981),
 1948: dict(sz=32415, hsz=19488, sag=19848, kot=5291,  kotag=3090,  geo=None,  bt=22768, agsz=3041,  agb=11116, agl=781,  nincs=7830,  c=86,  ct=12344, u=403, ut=11623),
 1949: dict(sz=27320, hsz=18287, sag=15377, kot=5112,  kotag=2804,  geo=None,  bt=26163, agsz=2637,  agb=11277, agl=985,  nincs=11264, c=95,  ct=12364, u=436, ut=11552),
}
for y, t in T.items():  # belső ellenőrzés: a betűrendes sorok összege = összes
    assert t['agsz'] + (t['agb'] or 0) + (t['agl'] or 0) + t['nincs'] == t['bt'], y
TJS = 'const IPAR_T=' + json.dumps({str(k): v for k, v in T.items()}, separators=(',', ':')) + ';'

CSS = ('.tolcserw{overflow-x:auto;margin:6px 0 2px}.tolcser{border-collapse:collapse;width:100%;font-size:11px;font-variant-numeric:tabular-nums}'
       '.tolcser caption{text-align:left;font-weight:600;padding:0 0 3px}.tolcser th,.tolcser td{padding:2px 3px;text-align:right;border-top:1px solid rgba(128,128,128,.25);white-space:nowrap}'
       '.tolcser th{font-weight:600}.tolcser td:first-child{text-align:left;white-space:normal;min-width:7em}.tolcser .on{background:rgba(192,112,63,.14);font-weight:600}'
       '.tolcser tr.cs td{font-weight:600;background:rgba(128,128,128,.08);padding-top:4px}#res p.tolcserm{font-size:11.5px;margin-top:2px}')

NF = {'hu': r"n=>String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0')",
      'fr': r"n=>String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0')",
      'de': r"n=>String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'.')",
      'en': r"n=>String(n).replace(/\B(?=(\d{3})+(?!\d))/g,',')"}
PC = {'hu': "p=>p+'%'", 'en': "p=>p+'%'", 'de': "p=>p+'\\u00a0%'", 'fr': "p=>p+'\\u00a0%'"}

L = {}
L['hu'] = dict(
 rows=[('h', 'Szaknévsor (tétel)'), ('sz', 'összesen'), ('hsz', 'hívószámmal'), ('sag', 'ágazatba sorolt rovatban'), ('kot', 'betűrendes névsorhoz kötve'),
       ('kotag', 'kötve és ágazatba sorolt rovatban'), ('geo', 'térképre tehető (csak 1929)'),
       ('h', 'Betűrendes névsor, térképen (előfizető)'), ('bt', 'összesen'), ('agsz', 'ágazat a szaknévsori rovatból'), ('agb', 'ágazat becsülve (foglalkozás, cégnév)'),
       ('agl', '„lakásnak becsült”'), ('nincs', 'ágazat nélkül'),
       ('h', 'A térképen (500 m-es cella ≥ 30, utca ≥ 5)'), ('c', 'cellák'), ('ct', 'a cellákban'), ('u', 'utcák'), ('ut', 'az utcákon')],
 cap='Adatlépcsők évenként (a kiválasztott év kiemelve)',
 foot="A szaknévsori sorok tételt, a többi sor előfizetőt számol; kivétel az 1929-es cellák (*), amelyek szaknévsori tételekből készülnek, így egy cég annyiszor számít, ahány rovatban szerepel. – = nincs ilyen lépés. A betűrendes névsorhoz a tétel a hívószám egyezésével kötődik (1929-ben a név és a cím is számít); hiányzó vagy hibásan beolvasott hívószámnál a tétel kötetlen marad. Egy előfizető több rovatban is szerepelhet, ezért a kötött tételek száma nagyobb, mint a kötött előfizetőké.",
 m1929="<p><b>1929.</b> A szaknévsor 29 087 tétele 1 069 rovatban és 20 ágazatban; 24 207 tétel (83%) a betűrendes névsorhoz köthető, 25 306 (87%) térképre tehető (a kötött betűrendes tétel vagy a saját cím alapján). 1929-ben a <b>cellák közvetlenül a szaknévsori tételekből</b> készülnek, ezért egy cég annyiszor számít, ahány rovatban szerepel. Az <b>utcák</b> a betűrendes névsor szaknévsorhoz kötött előfizetőiből készülnek, mindegyik egyszer számít; foglalkozás szerinti becslés 1929-ben nincs. A legalább 30 tételes 500 m-es cellák (${f(t.c)}) ${f(t.ct)} szaknévsori tételt, a legalább 5 előfizetős utcák (${f(t.u)}) ${f(t.ut)} előfizetőt tartalmaznak.</p>",
 mev="<p><b>${EV}.</b> A szaknévsor ${f(t.sz)} tételéből ${f(t.hsz)} hívószámos, ${f(t.sag)} ágazatba sorolt rovatban áll; a betűrendes névsorhoz ${f(t.kot)} tétel (${pc(p)}) köthető, ebből ${f(t.kotag)} ágazatba sorolt rovatban. A cellák és az utcák a betűrendes névsor ${f(t.bt)} térképre tett előfizetőjéből készülnek, mindegyik egyszer számít. Ágazatot ${f(ag)} előfizető kapott: ${f(t.agsz)} a szaknévsori rovatból, ${f(t.agb)} a foglalkozásmegjelölésből vagy a cégnévből becsülve (pl. orvos, ügyvéd, bank), ${f(t.agl)} „lakásnak becsülve” (${esc(tA('Magánszemélyek és egyéb'))}); ${f(t.nincs)} előfizető ágazat nélkül maradt. Az ágazatot kapott előfizetők ${pc(q)}-ánál az ágazat a szaknévsorból jön, a többinél becslés. A legalább 30 előfizetős 500 m-es cellák (${f(t.c)}) ${f(t.ct)}, a legalább 5 előfizetős utcák (${f(t.u)}) ${f(t.ut)} előfizetőt tartalmaznak; a többi kisebb cellába vagy utcába esik, vagy nincs utcához rendelve, ezért ezen a térképen nem látszik.</p>",
 ref="Az alábbi megfigyelések és ábrák – ahol másként nem jelöljük – az 1929-es kötetre vonatkoznak${EV!==1929?`, nem a kiválasztott ${({1917:'1917-es',1936:'1936-os',1947:'1947-es',1948:'1948-as',1949:'1949-es'})[EV]||EV} évre`:''}.",
 old_p='<p>Az 1929-es szaknévsor 29 087 tétele 1 069 rovatban és 20 ágazatban; 83%-uk a betűrendes névsorhoz, 87%-uk a térképhez köthető. Az alábbi megfigyelések és ábrák – ahol másként nem jelöljük – az 1929-es kötetre vonatkoznak.</p>',
 ids_a='Telefonkönyv és szaknévsor, ${EV}: ', ids_b='\n   <br>Letöltés:',
 ids_new="Telefonkönyv és szaknévsor, ${EV}: ${iparNf(_ia.c||0)} darab 500 m-es cella (legalább 30 ${EV===1929?'szaknévsori tétel':'előfizető'} cellánként), ${iparNf(_ia.u||0)} utca (legalább 5 előfizető utcánként); a teljes adatlépcső lent, a táblázatban. A térkép a fenti évgombokkal a hat szaknévsoros év (1917, 1929, 1936, 1947, 1948, 1949) bármelyikére átállítható; a többi kötetnek nincs szaknévsora.",
 ctrl_old=[("a rajtuk lévő szaknévsori tételek ágazati profilja szerint; legalább 5 tétel utcánként. A vonal vastagsága a tételszámmal nő.",
            "a rajtuk lévő ${EV===1929?'szaknévsorhoz kötött':'ágazatot kapott'} előfizetők ágazati profilja szerint; legalább 5 előfizető utcánként. A vonal vastagsága az előfizetők számával nő."),
           ("minden legalább 10 tételes cella", "minden legalább 10 ${EV===1929?'tételes':'előfizetős'} cella"),
           ("'Az eredeti klaszterezés felbontása; legalább 30 tétel cellánként.'", "`Az eredeti klaszterezés felbontása; legalább 30 ${EV===1929?'szaknévsori tétel':'előfizető'} cellánként.`")])
L['en'] = dict(
 rows=[('h', 'Classified directory (entries)'), ('sz', 'total'), ('hsz', 'with phone number'), ('sag', 'under a heading with a sector'), ('kot', 'linked to the alphabetical directory'),
       ('kotag', 'linked and under a heading with a sector'), ('geo', 'mappable (1929 only)'),
       ('h', 'Alphabetical directory, mapped (subscribers)'), ('bt', 'total'), ('agsz', 'sector from the classified heading'), ('agb', 'sector estimated (occupation, firm name)'),
       ('agl', '“estimated as residence”'), ('nincs', 'no sector'),
       ('h', 'On the map (500 m cell ≥ 30, street ≥ 5)'), ('c', 'cells'), ('ct', 'in the cells'), ('u', 'streets'), ('ut', 'on the streets')],
 cap='Data steps by year (selected year highlighted)',
 foot="Classified-directory rows count entries, all other rows count subscribers; the exception is the 1929 cells (*), built from classified entries, so a firm counts once for each heading it appears under. – = no such step. An entry is linked to the alphabetical directory by matching phone number (in 1929 the name and address also count); with a missing or misread number the entry stays unlinked. A subscriber may appear under several headings, so there are more linked entries than linked subscribers.",
 m1929="<p><b>1929.</b> The 29,087 entries of the classified directory fall into 1,069 headings and 20 sectors; 24,207 entries (83%) can be linked to the alphabetical directory and 25,306 (87%) can be mapped (through the linked alphabetical entry or their own address). In 1929 the <b>cells are built directly from the classified entries</b>, so a firm counts once for each heading it appears under. The <b>streets</b> are built from the subscribers of the alphabetical directory linked to the classified directory, each counted once; there is no estimate from occupations in 1929. The 500 m cells with at least 30 entries (${f(t.c)}) hold ${f(t.ct)} classified entries, the streets with at least 5 subscribers (${f(t.u)}) hold ${f(t.ut)} subscribers.</p>",
 mev="<p><b>${EV}.</b> Of the ${f(t.sz)} entries of the classified directory, ${f(t.hsz)} have a phone number and ${f(t.sag)} stand under a heading with a sector; ${f(t.kot)} entries (${pc(p)}) can be linked to the alphabetical directory, ${f(t.kotag)} of them under a heading with a sector. Cells and streets are built from the ${f(t.bt)} mapped subscribers of the alphabetical directory, each counted once. ${f(ag)} subscribers have a sector: ${f(t.agsz)} from the classified heading, ${f(t.agb)} estimated from the occupation or firm name (e.g. doctor, lawyer, bank), ${f(t.agl)} “estimated as residence” (${esc(tA('Magánszemélyek és egyéb'))}); ${f(t.nincs)} subscribers have no sector. For ${pc(q)} of the subscribers with a sector the sector comes from the classified directory; for the rest it is an estimate. The 500 m cells with at least 30 subscribers (${f(t.c)}) hold ${f(t.ct)} subscribers, the streets with at least 5 (${f(t.u)}) hold ${f(t.ut)}; the rest fall into smaller cells or streets or have no street assigned, so they do not show on this map.</p>",
 ref="Unless stated otherwise, the observations and figures below refer to the 1929 volume${EV!==1929?`, not to the selected year ${EV}`:''}.",
 old_p='<p>The 29,087 entries of the 1929 classified directory fall into 1,069 headings and 20 sectors; 83% can be linked to the alphabetical directory and 87% to the map. Unless stated otherwise, the observations and figures below refer to the 1929 volume.</p>',
 ids_a='Telephone directory and classified directory, ${EV}: ', ids_b='\n   <br>Download:',
 ids_new="Telephone directory and classified directory, ${EV}: ${iparNf(_ia.c||0)} 500 m cells (at least 30 ${EV===1929?'classified entries':'subscribers'} per cell), ${iparNf(_ia.u||0)} streets (at least 5 subscribers per street); the full data steps are in the table below. With the year buttons above, the map can be switched to any of the six years with a classified directory (1917, 1929, 1936, 1947, 1948, 1949); the other volumes have no classified directory.",
 ctrl_old=[("by the sector profile of the classified-directory entries on them; at least 5 entries per street. Line width grows with the number of entries.",
            "by the sector profile of the ${EV===1929?'subscribers linked to the classified directory':'subscribers with a sector'} on them; at least 5 subscribers per street. Line width grows with the number of subscribers."),
           ("every cell with at least 10 entries", "every cell with at least 10 ${EV===1929?'entries':'subscribers'}"),
           ("'Resolution of the original clustering; at least 30 entries per cell.'", "`Resolution of the original clustering; at least 30 ${EV===1929?'classified entries':'subscribers'} per cell.`")])
L['de'] = dict(
 rows=[('h', 'Branchenverzeichnis (Einträge)'), ('sz', 'insgesamt'), ('hsz', 'mit Rufnummer'), ('sag', 'in einer Rubrik mit Branche'), ('kot', 'mit dem alphabetischen Verzeichnis verknüpft'),
       ('kotag', 'verknüpft und in einer Rubrik mit Branche'), ('geo', 'kartierbar (nur 1929)'),
       ('h', 'Alphabetisches Verzeichnis, kartiert (Teilnehmer)'), ('bt', 'insgesamt'), ('agsz', 'Branche aus der Rubrik'), ('agb', 'Branche geschätzt (Beruf, Firmenname)'),
       ('agl', '„als Wohnung geschätzt“'), ('nincs', 'ohne Branche'),
       ('h', 'Auf der Karte (500-m-Zelle ≥ 30, Straße ≥ 5)'), ('c', 'Zellen'), ('ct', 'in den Zellen'), ('u', 'Straßen'), ('ut', 'auf den Straßen')],
 cap='Datenstufen nach Jahr (gewähltes Jahr hervorgehoben)',
 foot="Die Zeilen des Branchenverzeichnisses zählen Einträge, alle übrigen Teilnehmer; Ausnahme sind die Zellen von 1929 (*), die aus Einträgen des Branchenverzeichnisses gebildet werden, sodass eine Firma so oft zählt, wie sie in Rubriken vorkommt. – = kein solcher Schritt. Mit dem alphabetischen Verzeichnis wird ein Eintrag über die gleiche Rufnummer verknüpft (1929 zählen auch Name und Adresse); bei fehlender oder falsch gelesener Nummer bleibt er unverknüpft. Ein Teilnehmer kann in mehreren Rubriken stehen, daher gibt es mehr verknüpfte Einträge als verknüpfte Teilnehmer.",
 m1929="<p><b>1929.</b> Die 29.087 Einträge des Branchenverzeichnisses verteilen sich auf 1.069 Rubriken und 20 Branchen; 24.207 Einträge (83\u00a0%) lassen sich mit dem alphabetischen Verzeichnis verknüpfen, 25.306 (87\u00a0%) sind kartierbar (über den verknüpften alphabetischen Eintrag oder die eigene Adresse). 1929 werden die <b>Zellen direkt aus den Einträgen des Branchenverzeichnisses</b> gebildet; eine Firma zählt daher so oft, wie sie in Rubriken vorkommt. Die <b>Straßen</b> beruhen auf den mit dem Branchenverzeichnis verknüpften Teilnehmern des alphabetischen Verzeichnisses, jeder einmal gezählt; eine Schätzung aus Berufsangaben gibt es 1929 nicht. Die 500-m-Zellen mit mindestens 30 Einträgen (${f(t.c)}) enthalten ${f(t.ct)} Einträge, die Straßen mit mindestens 5 Teilnehmern (${f(t.u)}) ${f(t.ut)} Teilnehmer.</p>",
 mev="<p><b>${EV}.</b> Von den ${f(t.sz)} Einträgen des Branchenverzeichnisses haben ${f(t.hsz)} eine Rufnummer, ${f(t.sag)} stehen in einer Rubrik mit Branche; ${f(t.kot)} Einträge (${pc(p)}) lassen sich mit dem alphabetischen Verzeichnis verknüpfen, davon ${f(t.kotag)} in einer Rubrik mit Branche. Zellen und Straßen beruhen auf den ${f(t.bt)} kartierten Teilnehmern des alphabetischen Verzeichnisses, jeder einmal gezählt. Eine Branche haben ${f(ag)} Teilnehmer: ${f(t.agsz)} aus der Rubrik des Branchenverzeichnisses, ${f(t.agb)} aus Berufsangabe oder Firmenname geschätzt (z.\u00a0B. Arzt, Rechtsanwalt, Bank), ${f(t.agl)} „als Wohnung geschätzt“ (${esc(tA('Magánszemélyek és egyéb'))}); ${f(t.nincs)} Teilnehmer blieben ohne Branche. Bei ${pc(q)} der Teilnehmer mit Branche stammt diese aus dem Branchenverzeichnis, bei den übrigen ist sie geschätzt. Die 500-m-Zellen mit mindestens 30 Teilnehmern (${f(t.c)}) enthalten ${f(t.ct)}, die Straßen mit mindestens 5 (${f(t.u)}) ${f(t.ut)} Teilnehmer; die übrigen liegen in kleineren Zellen oder Straßen oder sind keiner Straße zugeordnet und erscheinen daher auf dieser Karte nicht.</p>",
 ref="Sofern nicht anders angegeben, beziehen sich die folgenden Beobachtungen und Abbildungen auf den Band von 1929${EV!==1929?`, nicht auf das gewählte Jahr ${EV}`:''}.",
 old_p='<p>Die 29.087 Einträge des Branchenverzeichnisses 1929 verteilen sich auf 1.069 Rubriken und 20 Branchen; 83 % lassen sich mit dem alphabetischen Verzeichnis, 87 % mit der Karte verknüpfen. Sofern nicht anders angegeben, beziehen sich die folgenden Beobachtungen und Abbildungen auf den Band von 1929.</p>',
 ids_a='Telefonbuch und Branchenverzeichnis, ${EV}: ', ids_b='\n   <br>Download:',
 ids_new="Telefonbuch und Branchenverzeichnis, ${EV}: ${iparNf(_ia.c||0)} 500-m-Zellen (mindestens 30 ${EV===1929?'Einträge des Branchenverzeichnisses':'Teilnehmer'} je Zelle), ${iparNf(_ia.u||0)} Straßen (mindestens 5 Teilnehmer je Straße); alle Datenstufen in der Tabelle unten. Mit den Jahrestasten oben lässt sich die Karte auf jedes der sechs Jahre mit Branchenverzeichnis umstellen (1917, 1929, 1936, 1947, 1948, 1949); die übrigen Bände haben kein Branchenverzeichnis.",
 ctrl_old=[("nach dem Branchenprofil der Einträge des Branchenverzeichnisses auf ihnen; mindestens 5 Einträge je Straße. Die Linienstärke wächst mit der Zahl der Einträge.",
            "nach dem Branchenprofil der ${EV===1929?'mit dem Branchenverzeichnis verknüpften Teilnehmer':'Teilnehmer mit Branche'} auf ihnen; mindestens 5 Teilnehmer je Straße. Die Linienstärke wächst mit der Zahl der Teilnehmer."),
           ("jede Zelle mit mindestens 10 Einträgen", "jede Zelle mit mindestens 10 ${EV===1929?'Einträgen':'Teilnehmern'}"),
           ("'Auflösung der ursprünglichen Clusterung; mindestens 30 Einträge je Zelle.'", "`Auflösung der ursprünglichen Clusterung; mindestens 30 ${EV===1929?'Einträge des Branchenverzeichnisses':'Teilnehmer'} je Zelle.`")])
L['fr'] = dict(
 rows=[('h', 'Annuaire professionnel (entrées)'), ('sz', 'total'), ('hsz', 'avec numéro'), ('sag', 'dans une rubrique classée'), ('kot', 'reliées à l’annuaire alphabétique'),
       ('kotag', 'reliées et dans une rubrique classée'), ('geo', 'cartographiables (1929 seulement)'),
       ('h', 'Annuaire alphabétique, cartographié (abonnés)'), ('bt', 'total'), ('agsz', 'secteur tiré de la rubrique'), ('agb', 'secteur estimé (profession, raison sociale)'),
       ('agl', '« estimé comme logement »'), ('nincs', 'sans secteur'),
       ('h', 'Sur la carte (cellule de 500 m ≥ 30, rue ≥ 5)'), ('c', 'cellules'), ('ct', 'dans les cellules'), ('u', 'rues'), ('ut', 'dans les rues')],
 cap='Étapes des données par année (année sélectionnée en évidence)',
 foot="Les lignes de l’annuaire professionnel comptent des entrées, les autres des abonnés ; exception : les cellules de 1929 (*), construites à partir des entrées professionnelles, si bien qu’une entreprise compte autant de fois qu’elle figure dans des rubriques. – = pas de telle étape. Une entrée est reliée à l’annuaire alphabétique par l’identité du numéro (en 1929, le nom et l’adresse comptent aussi) ; si le numéro manque ou est mal lu, l’entrée reste non reliée. Un abonné peut figurer dans plusieurs rubriques : il y a donc plus d’entrées reliées que d’abonnés reliés.",
 m1929="<p><b>1929.</b> Les 29 087 entrées de l’annuaire professionnel se répartissent en 1 069 rubriques et 20 secteurs ; 24 207 entrées (83\u00a0%) peuvent être reliées à l’annuaire alphabétique, 25 306 (87\u00a0%) sont cartographiables (par l’entrée alphabétique reliée ou par leur propre adresse). En 1929, les <b>cellules sont construites directement à partir des entrées professionnelles</b> : une entreprise compte autant de fois qu’elle figure dans des rubriques. Les <b>rues</b> reposent sur les abonnés de l’annuaire alphabétique reliés à l’annuaire professionnel, comptés une fois chacun ; il n’y a pas d’estimation par la profession en 1929. Les cellules de 500 m d’au moins 30 entrées (${f(t.c)}) contiennent ${f(t.ct)} entrées, les rues d’au moins 5 abonnés (${f(t.u)}) ${f(t.ut)} abonnés.</p>",
 mev="<p><b>${EV}.</b> Sur les ${f(t.sz)} entrées de l’annuaire professionnel, ${f(t.hsz)} ont un numéro et ${f(t.sag)} figurent dans une rubrique classée par secteur ; ${f(t.kot)} entrées (${pc(p)}) peuvent être reliées à l’annuaire alphabétique, dont ${f(t.kotag)} dans une rubrique classée. Cellules et rues reposent sur les ${f(t.bt)} abonnés cartographiés de l’annuaire alphabétique, comptés une fois chacun. ${f(ag)} abonnés ont un secteur : ${f(t.agsz)} d’après la rubrique professionnelle, ${f(t.agb)} estimés d’après la profession ou la raison sociale (p. ex. médecin, avocat, banque), ${f(t.agl)} « estimés comme logement » (${esc(tA('Magánszemélyek és egyéb'))}) ; ${f(t.nincs)} abonnés restent sans secteur. Pour ${pc(q)} des abonnés dotés d’un secteur, celui-ci vient de l’annuaire professionnel ; pour les autres, c’est une estimation. Les cellules de 500 m d’au moins 30 abonnés (${f(t.c)}) en contiennent ${f(t.ct)}, les rues d’au moins 5 (${f(t.u)}) ${f(t.ut)} ; les autres tombent dans des cellules ou rues plus petites ou ne sont rattachés à aucune rue, et n’apparaissent donc pas sur cette carte.</p>",
 ref="Sauf mention contraire, les observations et figures ci-dessous concernent le volume de 1929${EV!==1929?`, et non l’année ${EV} sélectionnée`:''}.",
 old_p='<p>Les 29 087 entrées de l’annuaire professionnel de 1929 se répartissent en 1 069 rubriques et 20 secteurs ; 83 % peuvent être reliées à l’annuaire alphabétique, 87 % à la carte. Sauf mention contraire, les observations et figures ci-dessous concernent le volume de 1929.</p>',
 ids_a='Annuaire téléphonique et annuaire professionnel, ${EV}: ', ids_b='\n   <br>Téléchargement',
 ids_new="Annuaire téléphonique et annuaire professionnel, ${EV} : ${iparNf(_ia.c||0)} cellules de 500 m (au moins 30 ${EV===1929?'entrées professionnelles':'abonnés'} par cellule), ${iparNf(_ia.u||0)} rues (au moins 5 abonnés par rue) ; toutes les étapes des données dans le tableau ci-dessous. Avec les boutons d’année ci-dessus, la carte peut être basculée sur l’une des six années dotées d’un annuaire professionnel (1917, 1929, 1936, 1947, 1948, 1949) ; les autres volumes n’en ont pas.",
 ctrl_old=[("selon le profil sectoriel des entrées de l’annuaire professionnel qui s’y trouvent ; au moins 5 entrées par rue. L’épaisseur du trait croît avec le nombre d’entrées.",
            "selon le profil sectoriel des ${EV===1929?'abonnés reliés à l’annuaire professionnel':'abonnés dotés d’un secteur'} qui s’y trouvent ; au moins 5 abonnés par rue. L’épaisseur du trait croît avec le nombre d’abonnés."),
           ("chaque cellule d’au moins 10 entrées", "chaque cellule d’au moins 10 ${EV===1929?'entrées':'abonnés'}"),
           ("'Résolution de la classification d’origine ; au moins 30 entrées par cellule.'", "`Résolution de la classification d’origine ; au moins 30 ${EV===1929?'entrées professionnelles':'abonnés'} par cellule.`")])

def jsstr(s):  # JS-sablonszöveg (backtick) biztonságosan: a sablonok saját ${…} kifejezéseit megtartjuk
    return s.replace('\\', '\\\\')

def funcs(lang):
    d = L[lang]
    rows = json.dumps(d['rows'], ensure_ascii=False)
    return (TJS +
      f"\nconst iparNf={NF[lang]}, iparPc={PC[lang]};"
      f"\nfunction iparMit(){{ const t=IPAR_T[EV]; if(!t) return ''; const f=iparNf, pc=iparPc;"
      f" if(EV===1929) return `{jsstr(d['m1929'])}`;"
      f" const ag=t.agsz+(t.agb||0)+(t.agl||0), p=Math.round(100*t.kot/t.sz), q=Math.round(100*t.agsz/ag);"
      f" return `{jsstr(d['mev'])}`; }}"
      f"\nfunction iparTabla(){{ const R={rows}, f=v=>v==null?'–':iparNf(v);"
      f" const th=IPAR_EVEK.map(y=>`<th class=\"${{y===EV?'on':''}}\">${{y}}</th>`).join('');"
      f" const tb=R.map(([k,l])=>k==='h'?`<tr class=\"cs\"><td colspan=\"${{IPAR_EVEK.length+1}}\">${{l}}</td></tr>`:"
      f"`<tr><td>${{l}}</td>${{IPAR_EVEK.map(y=>`<td class=\"${{y===EV?'on':''}}\">${{f(IPAR_T[y][k])}}${{k==='ct'&&y===1929?'*':''}}</td>`).join('')}}</tr>`).join('');"
      f" return `<div class=\"tolcserw\"><table class=\"tolcser\"><caption>{d['cap']}</caption><thead><tr><th></th>${{th}}</tr></thead><tbody>${{tb}}</tbody></table></div>"
      f"<p class=\"muted tolcserm\">{jsstr(d['foot'])}</p><p>{jsstr(d['ref'])}</p>`; }}")

REL = {'hu': "''", 'en': "'../'", 'de': "'../'", 'fr': "'../'"}

def edit(path, lang):
    s = open(path, encoding='utf-8').read(); d = L[lang]; n0 = len(s)
    # 1) adat + függvények az IPAR_ALAP helyén
    m = re.search(r'const IPAR_ALAP=\{.*?\}\};', s); assert m, 'IPAR_ALAP'
    s = s[:m.start()] + funcs(lang) + s[m.end():]
    assert s.count('IPAR_ALAP[EV]') == 1; s = s.replace('IPAR_ALAP[EV]', 'IPAR_T[EV]')
    # 2) fejléc (idosik) szövege
    i = s.find(d['ids_a']); assert i > 0, 'ids_a'; j = s.find(d['ids_b'], i); assert j > i, 'ids_b'
    s = s[:i] + d['ids_new'] + s[j:]
    # 3) a rögzített 1929-es bekezdés helyett évfüggő szöveg + táblázat + hivatkozó mondat
    assert s.count(d['old_p']) == 1, 'old_p'; s = s.replace(d['old_p'], '${iparMit()}${iparTabla()}')
    # 4) vezérlőpanel súgószövegei
    for a, b in d['ctrl_old']:
        assert s.count(a) == 1, ('ctrl', a[:40]); s = s.replace(a, b)
    # az utcamódú súgó egyszeres idézőjeles szövegéből sablonszöveg lesz, hogy a ${…} kiértékelődjön
    a = "IPMOD==='utca'?'" + {'hu': 'Utcánként:', 'en': 'By street:', 'de': 'Je Straße:', 'fr': 'Par rue :'}[lang]
    assert s.count(a) == 1, 'utca-nyito'; s = s.replace(a, a.replace("?'", "?`"))
    a = "':RACS<500?`"; assert s.count(a) == 1, 'utca-zaro'; s = s.replace(a, "`:RACS<500?`")
    # 5) CSS
    a = '.idosik{'; i = s.find(a); assert i > 0; k = s.find('}', i) + 1; s = s[:k] + CSS + s[k:]
    # 6) szerkesztő: abszolút keret-URL → relatív; mentett képek nagyíthatók
    a = "function tiszta(h){ if(PUR) return PUR.sanitize(h,{FORBID_TAGS:['style','form','input','button','select','textarea','script','iframe'],FORBID_ATTR:['style']});"
    assert s.count(a) == 1, 'tiszta'
    s = s.replace(a, "const relUrl=h=>String(h).replace(/https?:\\/\\/[a-z0-9.-]+\\.claudeusercontent\\.com\\/_f\\/[^\\/\"'\\s]+\\//gi," + REL[lang] + ");\n"
                  "function tiszta(h){ if(PUR) return relUrl(PUR.sanitize(h,{FORBID_TAGS:['style','form','input','button','select','textarea','script','iframe'],FORBID_ATTR:['style']}));")
    a = "w.innerHTML=tiszta(r.uj||'');"; assert s.count(a) == 1, 'apply'
    s = s.replace(a, a + " w.querySelectorAll('img').forEach(im=>im.addEventListener('click',()=>{ if(!document.body.classList.contains('ed-szerk')&&typeof hbZoom==='function') hbZoom(im.src); }));")
    open(path, 'w', encoding='utf-8').write(s)
    print(path, n0, '->', len(s))

for p, l in [('index.html', 'hu'), ('en/index.html', 'en'), ('de/index.html', 'de'), ('fr/index.html', 'fr')]:
    edit(PUB + p, l)
