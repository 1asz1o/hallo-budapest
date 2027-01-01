# 249 – a hibalista jóváhagyott javításai (1, 2, 3, 4, 9, 10, 11, 12, 13, 14, 16, 18 és a belső munkaszámok).
# Futtatás: python3 -I honlap_fix249.py <pub_mappa>   (a honlap_edit249.py után)
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hazforrasbev_forditas as HFBM
PUB = sys.argv[1].rstrip('/') + '/'
LOG = []

def rep(s, old, new, n=1, tag=''):
    c = s.count(old)
    assert c == n, f'{tag}: {c} találat (várt {n}): {old[:80]!r}'
    LOG.append(tag); return s.replace(old, new)

def opt(s, old, new, tag=''):
    if old in s: LOG.append(tag + ' (opc.)'); return s.replace(old, new)
    return s

# ---------- 1. Ipar: változások – az alap évenként eltér ----------
IVBONT = "const IVBONT={1917:[10713,5347,892],1929:[20324,0,0],1936:[9471,10582,1828],1947:[3838,8007,540],1948:[3041,11116,781],1949:[2637,11277,985]};\n"
T1 = {
 'hu': dict(old1="`${A}: ${ta.toLocaleString('hu-HU')}, ${B}: ${tb.toLocaleString('hu-HU')} térképre tett, ágazatba sorolt szaknévsori tétel.`,'Mindkét évben ugyanaz az alap: a betűrendes névsorhoz kapcsolt szaknévsori tételek (1929-ben is), ezért az 1929-es érték itt eltérhet az Ipartopográfia fül 1929-es, teljes táblán alapuló típustérképétől.'",
            new1="`${A}: ${ta.toLocaleString('hu-HU')}, ${B}: ${tb.toLocaleString('hu-HU')} térképre tett, ágazatba sorolt előfizető.`,ivAlap(A,B,x=>String(x).replace(/\\B(?=(\\d{3})+(?!\\d))/g,'\\u00a0'),H)",
            fn="function ivAlap(A,B,f,H){ const ok=y=>IVBONT[y]&&IVBONT[y].reduce((a,b)=>a+b,0)===H.varos[y].reduce((a,b)=>a+b,0); if(!ok(A)||!ok(B)) return 'Az ágazat forrása évenként eltérhet: a szaknévsori rovatból vagy a foglalkozásból, illetve a cégnévből becsülve.'; const L=y=>{ const b=IVBONT[y]; return b[1]+b[2]===0?`${y}: mind a ${f(b[0])} előfizető a szaknévsorhoz kötött, ágazata a szaknévsori rovatból`:`${y}: ${f(b[0])} ágazata a szaknévsori rovatból, ${f(b[1])} a foglalkozásból vagy a cégnévből becsült, ${f(b[2])} „lakásnak becsült” (Magánszemélyek és egyéb)`; }; return 'Az ágazat forrása évenként eltér – '+L(A)+'; '+L(B)+'.'+((A==1929||B==1929)?' 1929-ben nincs becsült és „lakásnak becsült” tétel, ezért a két év közti aránykülönbség egy része forráshatás, főként a Magánszemélyek és egyéb csoportban; az 1929-es érték itt az Ipartopográfia fül 1929-es, a teljes szaknévsoron alapuló típustérképétől is eltérhet.':''); }\n"),
 'en': dict(old1="`${A}: ${ta.toLocaleString('hu-HU')}, ${B}: ${tb.toLocaleString('hu-HU')} mapped classified-directory entries with a sector.`,'The same basis in both years: classified-directory entries linked to the alphabetical directory (in 1929 as well), so the 1929 values here may differ from the 1929 type map of the Industrial topography tab, which is based on the full table.'",
            new1="`${A}: ${ta.toLocaleString('en-US')}, ${B}: ${tb.toLocaleString('en-US')} mapped subscribers with a sector.`,ivAlap(A,B,x=>x.toLocaleString('en-US'),H)",
            fn="function ivAlap(A,B,f,H){ const ok=y=>IVBONT[y]&&IVBONT[y].reduce((a,b)=>a+b,0)===H.varos[y].reduce((a,b)=>a+b,0); if(!ok(A)||!ok(B)) return 'The source of the sector may differ by year: the classified-directory heading, or an estimate from the occupation or firm name.'; const L=y=>{ const b=IVBONT[y]; return b[1]+b[2]===0?`${y}: all ${f(b[0])} subscribers are linked to the classified directory, sector from the heading`:`${y}: ${f(b[0])} with the sector from the classified-directory heading, ${f(b[1])} estimated from the occupation or firm name, ${f(b[2])} “estimated as home” (Private persons and other)`; }; return 'The source of the sector differs by year – '+L(A)+'; '+L(B)+'.'+((A==1929||B==1929)?' In 1929 there are no estimated or “estimated as home” entries, so part of the difference in shares between the two years is a source effect, mainly in the Private persons and other group; the 1929 values here may also differ from the 1929 type map of the Industrial topography tab, which is based on the full classified directory.':''); }\n"),
 'de': dict(old1="`${A}: ${ta.toLocaleString('hu-HU')}, ${B}: ${tb.toLocaleString('hu-HU')} kartierte Einträge des Branchenverzeichnisses mit Branchenzuordnung.`,'In beiden Jahren dieselbe Grundlage: die mit dem alphabetischen Verzeichnis verknüpften Einträge des Branchenverzeichnisses (auch 1929); die Werte für 1929 können daher von der Typenkarte 1929 der Registerkarte Industrietopografie abweichen, die auf der vollständigen Tabelle beruht.'",
            new1="`${A}: ${ta.toLocaleString('de-DE')}, ${B}: ${tb.toLocaleString('de-DE')} kartierte Teilnehmer mit Branchenzuordnung.`,ivAlap(A,B,x=>x.toLocaleString('de-DE'),H)",
            fn="function ivAlap(A,B,f,H){ const ok=y=>IVBONT[y]&&IVBONT[y].reduce((a,b)=>a+b,0)===H.varos[y].reduce((a,b)=>a+b,0); if(!ok(A)||!ok(B)) return 'Die Herkunft der Branche kann je Jahr abweichen: Rubrik des Branchenverzeichnisses oder Schätzung aus Beruf bzw. Firmenname.'; const L=y=>{ const b=IVBONT[y]; return b[1]+b[2]===0?`${y}: alle ${f(b[0])} Teilnehmer mit dem Branchenverzeichnis verknüpft, Branche aus der Rubrik`:`${y}: ${f(b[0])} mit Branche aus der Rubrik des Branchenverzeichnisses, ${f(b[1])} aus Beruf oder Firmenname geschätzt, ${f(b[2])} „als Wohnung geschätzt“ (Privatpersonen und Sonstige)`; }; return 'Die Herkunft der Branche unterscheidet sich je Jahr – '+L(A)+'; '+L(B)+'.'+((A==1929||B==1929)?' 1929 gibt es keine geschätzten und keine „als Wohnung geschätzten“ Einträge; ein Teil des Unterschieds der Anteile zwischen den beiden Jahren ist daher ein Quelleneffekt, vor allem in der Gruppe Privatpersonen und Sonstige; die Werte für 1929 können hier auch von der Typenkarte 1929 der Registerkarte Industrietopografie abweichen, die auf dem vollständigen Branchenverzeichnis beruht.':''); }\n"),
 'fr': dict(old1="`${A}: ${ta.toLocaleString('hu-HU')}, ${B}: ${tb.toLocaleString('hu-HU')} entrées de l’annuaire professionnel cartographiées et classées par secteur.`,'Même base les deux années : les entrées de l’annuaire professionnel reliées à l’annuaire alphabétique (en 1929 aussi) ; les valeurs de 1929 peuvent donc différer ici de la carte des types de 1929 de l’onglet Topographie industrielle, fondée sur la table complète.'",
            new1="`${A} : ${ta.toLocaleString('fr-FR')}, ${B} : ${tb.toLocaleString('fr-FR')} abonnés cartographiés et classés par secteur.`,ivAlap(A,B,x=>x.toLocaleString('fr-FR'),H)",
            fn="function ivAlap(A,B,f,H){ const ok=y=>IVBONT[y]&&IVBONT[y].reduce((a,b)=>a+b,0)===H.varos[y].reduce((a,b)=>a+b,0); if(!ok(A)||!ok(B)) return 'L’origine du secteur peut varier selon l’année : rubrique de l’annuaire professionnel ou estimation d’après la profession ou la raison sociale.'; const L=y=>{ const b=IVBONT[y]; return b[1]+b[2]===0?`${y} : les ${f(b[0])} abonnés sont tous reliés à l’annuaire professionnel, secteur tiré de la rubrique`:`${y} : ${f(b[0])} avec le secteur tiré de la rubrique de l’annuaire professionnel, ${f(b[1])} estimés d’après la profession ou la raison sociale, ${f(b[2])} « estimés comme logement » (Particuliers et autres)`; }; return 'L’origine du secteur diffère selon l’année – '+L(A)+' ; '+L(B)+'.'+((A==1929||B==1929)?' En 1929, il n’y a pas d’entrées estimées ni « estimées comme logement » : une partie de l’écart de parts entre les deux années est donc un effet de source, surtout dans le groupe Particuliers et autres ; les valeurs de 1929 peuvent aussi différer ici de la carte des types de 1929 de l’onglet Topographie industrielle, fondée sur l’annuaire professionnel complet.':''); }\n"),
}

# ---------- 2. Források: telefonkönyv-tábla az élő adatból ----------
TAB_OLD = [('9 857', '9 073 (92%)', '67%'), ('21 711', '18 763 (86%)', '69%'), (None, '36 991', '≈78%'), ('35 191', '32 440 (92%)', '75%'),
           ('7 250', '6 828 (94%)', '81%'), ('11 795', '11 033 (94%)', '79%'), ('18 480', '17 311 (94%)', '78%'), ('24 767', '21 490 (87%)', '66%'),
           ('28 118', '24 632 (88%)', '68%'), ('40 814', '34 623 (85%)', '70%')]
MAP = [(9132, 6751, 9857), (19087, 15380, 21711), (37484, 35588, None), (33297, 27396, 35191), (6998, 6042, 7250), (11308, 9618, 11795),
       (17752, 15059, 18480), (22768, 17751, 24767), (26163, 20860, 28118), (38351, 32266, 40814)]
def fmt(x, L):
    s = f'{x:,}'
    return {'hu': s.replace(',', '\u00a0'), 'fr': s.replace(',', '\u00a0'), 'de': s.replace(',', '.'), 'en': s}[L]
def pct(a, b, L):
    v = int(a * 100 / b + 0.5); return f'{v}%' if L in ('hu', 'en') else f'{v}\u00a0%'

# ---------- 4. Cégállomány 1921/1941: a térkép a cégek számát mutatja ----------
T4 = {
 'hu': ("<p>A cégek telephelyeit rácscellákba összesítve. A fő mutató",
        "${(CEGEV==1921||CEGEV==1941)?`<p>A cégek telephelyeit rácscellákba összesítve: a térkép a <b>cégek számát</b> mutatja cellánként. Viszonylagos cégsűrűség ebben az évben nem számolható, mert előfizetői alap nincs (${CEGEV==1921?'a Cégmutató csak cégeket sorol fel':'a cégtelefonkönyv válogatott, díjköteles jegyzék'}). A változásokat a Változások alfül értékeli külön.</p>`:`<p>A cégek telephelyeit rácscellákba összesítve. A fő mutató",
        "A változásokat a Változások alfül értékeli külön.</p>\n   <img src=\"img/194_terkep_cegek_${CEGEV}.png\""),
 'en': ("<p>Firm premises aggregated into grid cells. The main indicator",
        "${(CEGEV==1921||CEGEV==1941)?`<p>Firm premises aggregated into grid cells: the map shows the <b>number of firms</b> per cell. Relative firm density cannot be calculated for this year because there is no subscriber base (${CEGEV==1921?'the Cégmutató lists firms only':'the business telephone directory is a selective, paid list'}). Changes are assessed separately in the Changes sub-tab.</p>`:`<p>Firm premises aggregated into grid cells. The main indicator",
        "Changes are assessed separately in the Changes sub-tab.</p>\n   <img src=\"../img/194_terkep_cegek_${CEGEV}.png\""),
 'de': ("<p>Die Firmenstandorte in Rasterzellen zusammengefasst. Der Hauptindikator",
        "${(CEGEV==1921||CEGEV==1941)?`<p>Die Firmenstandorte in Rasterzellen zusammengefasst: die Karte zeigt die <b>Zahl der Firmen</b> je Zelle. Eine relative Firmendichte lässt sich für dieses Jahr nicht berechnen, weil keine Teilnehmerbasis vorliegt (${CEGEV==1921?'der Cégmutató verzeichnet nur Firmen':'das Firmentelefonbuch ist ein ausgewähltes, kostenpflichtiges Verzeichnis'}). Veränderungen werden gesondert im Unterreiter Veränderungen bewertet.</p>`:`<p>Die Firmenstandorte in Rasterzellen zusammengefasst. Der Hauptindikator",
        "Veränderungen werden gesondert im Unterreiter Veränderungen bewertet.</p>\n   <img src=\"../img/194_terkep_cegek_${CEGEV}.png\""),
 'fr': ("<p>Les établissements des entreprises agrégés en cellules de grille. L’indicateur principal",
        "${(CEGEV==1921||CEGEV==1941)?`<p>Les établissements des entreprises agrégés en cellules de grille : la carte montre le <b>nombre d’entreprises</b> par cellule. La densité relative ne peut être calculée pour cette année, faute de base d’abonnés (${CEGEV==1921?'le Cégmutató ne recense que des entreprises':'l’annuaire téléphonique des entreprises est une liste sélective et payante'}). Les changements sont évalués à part dans l’onglet Changements.</p>`:`<p>Les établissements des entreprises agrégés en cellules de grille. L’indicateur principal",
        "Les changements sont évalués à part dans l’onglet Changements.</p>\n   <img src=\"../img/194_terkep_cegek_${CEGEV}.png\""),
}
# ---------- 9. jelmagyarázat: „ágazat nélküli” minden évre igaz ----------
T9 = {'hu': ("{nev:'Szaknévsorban nem szereplő előfizetők (főként lakások)'", "{nev:'Ágazat nélküli előfizetők (főként lakások)'", '<td>Szaknévsorban nem szereplő előfizetők</td>', '<td>Ágazat nélküli előfizetők</td>'),
      'en': ("{nev:'Subscribers not in the classified directory (mainly homes)'", "{nev:'Subscribers without a sector (mainly homes)'", '<td>Subscribers not in the classified directory</td>', '<td>Subscribers without a sector</td>'),
      'de': ("{nev:'Teilnehmer, die nicht im Branchenverzeichnis stehen (überwiegend Wohnungen)'", "{nev:'Teilnehmer ohne Branche (überwiegend Wohnungen)'", None, None),
      'fr': ("{nev:'Abonnés absents de l’annuaire professionnel (surtout logements)'", "{nev:'Abonnés sans secteur (surtout logements)'", '<td>Abonnés absents de l’annuaire professionnel</td>', '<td>Abonnés sans secteur</td>')}
# ---------- 10. Háztulajdon 1933: „tervezett” → „további” ----------
T10 = {'hu': ('Ugyanebben a témában tervezett idősíkok:', 'Ugyanebben a témában további idősíkok:'), 'en': ('Planned time slices in this theme:', 'Further time slices in this theme:'),
       'de': ('Geplante Zeitschnitte in diesem Thema:', 'Weitere Zeitschnitte in diesem Thema:'), 'fr': ('Périodes prévues dans ce thème :', 'Autres périodes dans ce thème :')}
# ---------- 12. Céghálók: mit mutat a térkép alapnézetben ----------
T12 = {'hu': ('<p>A BFL közjegyzői cégjegyzési okirataiból', '<p>Alapnézetben a térképen csak a kerülethatárok látszanak; a cégek a térképes elrendezésben jelennek meg, a székhelyükön. A BFL közjegyzői cégjegyzési okirataiból'),
       'en': ('<p>Company, signatory and home-ownership networks compiled from', '<p>In the default view the map shows only the district boundaries; the firms appear in the map layout, at their head offices. Company, signatory and home-ownership networks compiled from'),
       'de': ('<p>Firmen-, Zeichnungsberechtigten- und Hauseigentumsnetze aus', '<p>In der Grundansicht zeigt die Karte nur die Bezirksgrenzen; die Firmen erscheinen in der Kartenanordnung an ihrem Sitz. Firmen-, Zeichnungsberechtigten- und Hauseigentumsnetze aus'),
       'fr': ('<p>Réseaux d’entreprises, de signataires et de propriété immobilière établis à partir', '<p>Dans la vue par défaut, la carte ne montre que les limites d’arrondissement ; les entreprises apparaissent dans la disposition cartographique, à leur siège. Réseaux d’entreprises, de signataires et de propriété immobilière établis à partir')}
# ---------- 16. besorolatlan arány a mostani adat szerint ----------
T16 = {'hu': [('40,8%-ról 34,4%-ra', '40,8%-ról 34,3%-ra'), ('34,5%-ról 30,6%-ra', '34,5%-ról 30,2%-ra'), ('38,0%-ról 34,5%-ra', '38,0%-ról 34,4%-ra')],
       'en': [('40.8% to 34.4%', '40.8% to 34.3%'), ('34.5% to 30.6%', '34.5% to 30.2%'), ('38.0% to 34.5%', '38.0% to 34.4%')],
       'de': [('40,8 % auf 34,4 %', '40,8 % auf 34,3 %'), ('34,5 % auf 30,6 %', '34,5 % auf 30,2 %'), ('38,0 % auf 34,5 %', '38,0 % auf 34,4 %')],
       'fr': [('40,8 % à 34,4 %', '40,8 % à 34,3 %'), ('34,5 % à 30,6 %', '34,5 % à 30,2 %'), ('38,0 % à 34,5 %', '38,0 % à 34,4 %')]}
# ---------- 18. büntetőperek a térképen ----------
T18 = {'hu': ('24 134 budapesti lakcím', '24\u00a0747 budapesti lakcím'), 'en': ('24,134 Budapest addresses', '24,747 Budapest addresses'),
       'de': ('24.134 Budapester Anschriften', '24.747 Budapester Anschriften'), 'fr': ('24 134 adresses budapestoises', '24\u00a0747 adresses budapestoises')}
# ---------- belső munkaszámok ----------
TID = {'hu': [('; 177)', ')')], 'en': [('; 177)', ')'), ('(107; see Method)', '(see Method)')],
       'de': [('; 177)', ')'), ('(107; siehe Methode)', '(siehe Methode)'), (' Einzelheiten: 051–054.', '')],
       'fr': [(' ; 177)', ')'), ('(estimation ; 180)', '(estimation)')]}


# ---------- 7. Ipartopográfia: rácseltolásos próba és ábra a térképi 106 cellán (újraszámolva, 249_racseltolas_ujraszamolva.json, 249_tengelyek_106.json) ----------
T7 = {
 'hu': [('Ha az 500 m-es rácsot 250 m-rel eltoljuk, és ugyanazt az eljárást megismételjük, a tételeknek csak 32–68%-a kerül azonos típusba.', 'Ha az 500 m-es rácsot 250 m-rel eltoljuk, és az osztályozást megismételjük, a tételeknek csak 36–79%-a kerül azonos típusba; a térképen használt rögzített típusközéppontokkal 81–89%-uk.'),
        ('A periférikus típusok 5–10 cellából és 200–570 tételből állnak', 'A periférikus típusok 5–12 cellából és 200–678 tételből állnak'),
        ('(a pontszámok korrelációja 0,91–0,92)', '(a pontszámok korrelációja 0,92–0,93)'),
        ('A rácseltolásos próba a honlapon közölt tételekből (20 132 besorolt tétel, 93 cella) készült, ezért alapja nem teljesen azonos az eredeti 104 cellával.', 'A rácseltolásos próba és az alábbi ábra a térképen látható 1929-es cellákból készült (106 cella, 23 005 szaknévsori tétel); a Jaccard-index és a sziluettérték az eredeti osztályozás 104 celláján.'),
        ('500 m-es cellák legalább 30 tétellel (104 cella).', '500 m-es cellák legalább 30 tétellel (106 cella).'),
        ('0,6 alatt a típus nem tekinthető megbízhatónak. Forrás: budapesti telefonkönyv 1929', '0,6 alatt a típus nem tekinthető megbízhatónak (az eredeti osztályozás 104 celláján). Forrás: budapesti telefonkönyv 1929')],
 'en': [('If the 500 m grid is shifted by 250 m and the same procedure repeated, only 32–68% of entries fall into the same type.', 'If the 500 m grid is shifted by 250 m and the classification repeated, only 36–79% of entries fall into the same type; with the fixed type centroids used on the map, 81–89%.'),
        ('consist of 5–10 cells and 200–570 entries', 'consist of 5–12 cells and 200–678 entries'),
        ('(score correlation 0.91–0.92)', '(score correlation 0.92–0.93)'),
        ('The grid-shift test was run on the entries published on the site (20,132 classified entries, 93 cells), so its basis is not fully identical with the original 104 cells.', 'The grid-shift test and the figure below use the 1929 cells shown on the map (106 cells, 23,005 classified-directory entries); the Jaccard index and the silhouette refer to the original classification of 104 cells.'),
        ('500 m cells with at least 30 entries (104 cells).', '500 m cells with at least 30 entries (106 cells).'),
        ('below 0.6 the type is not considered reliable. Source: Budapest telephone directory 1929', 'below 0.6 the type is not considered reliable (original classification, 104 cells). Source: Budapest telephone directory 1929')],
 'de': [('Wird das 500-m-Raster um 250 m verschoben und dasselbe Verfahren wiederholt, fallen nur 32–68 % der Einträge in denselben Typ.', 'Wird das 500-m-Raster um 250 m verschoben und die Klassifikation wiederholt, fallen nur 36–79 % der Einträge in denselben Typ; mit den auf der Karte verwendeten festen Typzentren 81–89 %.'),
        ('bestehen aus 5–10 Zellen und 200–570 Einträgen', 'bestehen aus 5–12 Zellen und 200–678 Einträgen'),
        ('(Korrelation der Werte 0,91–0,92)', '(Korrelation der Werte 0,92–0,93)'),
        ('Der Rasterverschiebungstest beruht auf den auf der Website veröffentlichten Einträgen (20.132 klassifizierte Einträge, 93 Zellen) und ist daher nicht völlig identisch mit den ursprünglichen 104 Zellen.', 'Der Rasterverschiebungstest und die Abbildung unten beruhen auf den auf der Karte gezeigten Zellen von 1929 (106 Zellen, 23.005 Einträge des Branchenverzeichnisses); Jaccard-Index und Silhouette beziehen sich auf die ursprüngliche Klassifikation von 104 Zellen.'),
        ('500-m-Zellen mit mindestens 30 Einträgen (104 Zellen).', '500-m-Zellen mit mindestens 30 Einträgen (106 Zellen).'),
        ('unter 0,6 gilt der Typ als nicht verlässlich. Quelle: Budapester Telefonbuch 1929', 'unter 0,6 gilt der Typ als nicht verlässlich (ursprüngliche Klassifikation, 104 Zellen). Quelle: Budapester Telefonbuch 1929')],
 'fr': [('Si l’on décale la grille de 500 m de 250 m et que l’on répète la même procédure, seules 32–68 % des entrées tombent dans le même type.', 'Si l’on décale la grille de 500 m de 250 m et que l’on répète la classification, seules 36–79 % des entrées tombent dans le même type ; avec les centres de types fixes utilisés sur la carte, 81–89 %.'),
        ('comptent 5–10 cellules et 200–570 entrées', 'comptent 5–12 cellules et 200–678 entrées'),
        ('(corrélation des scores 0,91–0,92)', '(corrélation des scores 0,92–0,93)'),
        ('Le test de décalage de grille a été réalisé sur les entrées publiées sur le site (20 132 entrées classées, 93 cellules) ; sa base n’est donc pas tout à fait identique aux 104 cellules d’origine.', 'Le test de décalage de grille et la figure ci-dessous reposent sur les cellules de 1929 affichées sur la carte (106 cellules, 23 005 entrées de l’annuaire professionnel) ; l’indice de Jaccard et la silhouette portent sur la classification d’origine de 104 cellules.'),
        ('Cellules de 500 m d’au moins 30 entrées (104 cellules).', 'Cellules de 500 m d’au moins 30 entrées (106 cellules).'),
        ('en dessous de 0,6, le type n’est pas considéré comme fiable. Source : annuaire téléphonique de Budapest 1929', 'en dessous de 0,6, le type n’est pas considéré comme fiable (classification d’origine, 104 cellules). Source : annuaire téléphonique de Budapest 1929')],
}

def fix(path, L):
    s = open(path, encoding='utf-8').read(); n0 = len(s)
    # 1
    s = rep(s, T1[L]['old1'], T1[L]['new1'], tag='1 fejléc')
    s = rep(s, 'let IVPAR=[1929,1936],', IVBONT + T1[L]['fn'] + 'let IVPAR=[1929,1936],', tag='1 függvény')
    # 2
    for (b, m, h), (a, hh, bud) in zip(TAB_OLD, MAP):
        old = f'<td>{m}</td><td>{h}</td>'
        new = f'<td>{fmt(a, L)}' + (f' ({pct(a, bud, L)})' if bud else '') + f'</td><td>{pct(hh, a, L)}</td>'
        s = rep(s, old, new, tag='2 tábla ' + m)
    # 3
    s = rep(s, "CEGMUT='lq', CEGVA=", "CEGMUT='lq', CEGMUTP='lq', CEGVA=", tag='3 változó')
    s = rep(s, "if(!van.has(CEGKOR+CEGMUT)) CEGMUT=Object.keys(CEGM).find(k=>van.has(CEGKOR+k))||'n';",
            "CEGMUT=van.has(CEGKOR+CEGMUTP)?CEGMUTP:(Object.keys(CEGM).find(k=>van.has(CEGKOR+k))||'n');", tag='3 visszaállás')
    s = rep(s, "i.onchange=()=>{ CEGMUT=i.value; h42Paint(", "i.onchange=()=>{ CEGMUT=CEGMUTP=i.value; h42Paint(", tag='3 választás')
    # 4
    a, b, end = T4[L]
    s = rep(s, a, b, tag='4 eleje'); s = rep(s, end, end.replace('</p>\n', '</p>`}\n', 1), tag='4 vége')
    # 9
    a, b, c, d = T9[L]; s = rep(s, a, b, tag='9 jelmagyarázat')
    if c: s = opt(s, c, d, tag='9 módszer-tábla')
    # 10
    s = rep(s, *T10[L], tag='10')
    # 11: a jelmagyarázatból a háztulajdon-nézetekben ne vesszen el az évszám
    s = rep(s, "function nrmLeg(){\n", "function nrmLeg(){\n  if(VIEW==='haztulajdon'||VIEW==='ingatlan-valtozasok') return;\n", tag='11')
    # 6: a Háztulajdon forrásblokkja angolul, németül, franciául
    if L != 'hu': s = HFBM.apply(s, L); LOG.append('6')
    # 12
    s = rep(s, *T12[L], tag='12')
    # 14
    if L == 'hu': s = rep(s, '${o.x.toFixed(1)}%</td><td>${o.y.toFixed(1)}%', "${o.x.toFixed(1).replace('.',',')}%</td><td>${o.y.toFixed(1).replace('.',',')}%", tag='14a')
    if L in ('de', 'fr'): s = rep(s, '${o.x.toFixed(1)}%</td><td>${o.y.toFixed(1)}%', "${o.x.toFixed(1).replace('.',',')}\u00a0%</td><td>${o.y.toFixed(1).replace('.',',')}\u00a0%", tag='14a')
    if L != 'hu':
        loc = {'en': 'en-US', 'de': 'de-DE', 'fr': 'fr-FR'}[L]
        c = s.count("toLocaleString('hu-HU')"); s = s.replace("toLocaleString('hu-HU')", f"toLocaleString('{loc}')"); LOG.append(f'14 locale {c}')
    if L in ('de', 'en'):
        sep = '.' if L == 'de' else ','
        def tx(m):  # csak HTML-szövegben (címkék között), SVG-n kívül
            t = m.group(1)
            t2 = re.sub(r'(?<![\d.,:/\-])(\d{1,3})((?:[ \u00a0]\d{3})+)(?![\d])', lambda k: k.group(1) + re.sub(r'[ \u00a0]', sep, k.group(2)), t)
            return '>' + t2 + '<'
        parts = re.split(r'(<svg[\s\S]*?</svg>)', s)
        s = ''.join(p if p.startswith('<svg') else re.sub(r'>([^<>]*)<', tx, p) for p in parts)
        if L == 'en': s = s.replace('~1:14 000', '~1:14,000')
    # 7
    for o, nw in T7[L]: s = rep(s, o, nw, tag='7')
    # 16, 18, belső számok
    for o, nw in T16[L]: s = rep(s, o, nw, tag='16')
    s = rep(s, *T18[L], tag='18')
    for o, nw in TID[L]: s = rep(s, o, nw, tag='munkaszám')
    open(path, 'w', encoding='utf-8').write(s); print(path, n0, '->', len(s))

for p, l in [('index.html', 'hu'), ('en/index.html', 'en'), ('de/index.html', 'de'), ('fr/index.html', 'fr')]:
    LOG.clear(); fix(PUB + p, l); print('  ', l, sorted(set(LOG)))
