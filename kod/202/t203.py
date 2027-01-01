# 203 – DBSCAN térképi mód: fordítások
import json
T = [
("Sűrűségi foltok (DBSCAN)", "Density patches (DBSCAN)", "Taches de densité (DBSCAN)", "Dichteflecken (DBSCAN)"),
("Ágazatcsoport", "Sector group", "Groupe de secteurs", "Branchengruppe"),
("Ruházat, kiskereskedelem", "Clothing, retail", "Habillement, commerce de détail", "Bekleidung, Einzelhandel"),
("Iroda, pénzügy, jog", "Office, finance, law", "Bureaux, finance, droit", "Büro, Finanzen, Recht"),
("Gép, jármű, villamos ipar", "Engineering, vehicles, electrical", "Mécanique, véhicules, électricité", "Maschinen, Fahrzeuge, Elektro"),
("Fa-, építő- és vegyipar", "Wood, building, chemicals", "Bois, bâtiment, chimie", "Holz, Bau, Chemie"),
("Élelmiszer, vendéglátás", "Food, hospitality", "Alimentation, hôtellerie-restauration", "Lebensmittel, Gastgewerbe"),
("Keresési sugár", "Search radius", "Rayon de recherche", "Suchradius"),
("Rács nélkül, közvetlenül a tételek pontjain", "Without a grid, directly on the entry points: a concentration is wherever at least 10 entries of the same group lie within the chosen radius. The flaw here is the arbitrary radius: at 100 m the picture falls apart, from 150 m the inner city merges into one giant patch. Try changing the radius.", "Sans grille, directement sur les points des entrées : il y a concentration là où au moins 10 entrées du même groupe se trouvent dans le rayon choisi. Le défaut est ici l’arbitraire du rayon : à 100 m l’image se fragmente, à partir de 150 m le centre fusionne en une seule tache géante. Essayez de changer le rayon.", "Ohne Raster, direkt auf den Punkten der Einträge: Eine Verdichtung liegt dort vor, wo mindestens 10 Einträge derselben Gruppe im gewählten Radius liegen. Die Schwäche ist hier die Willkür des Radius: Bei 100 m zerfällt das Bild, ab 150 m verschmilzt die Innenstadt zu einem Riesenfleck. Probieren Sie andere Radien aus."),
("· sugár", "· radius", "· rayon", "· Radius"),
("m · szaknévsor 1929", "m · classified directory 1929", "m · annuaire professionnel 1929", "m · Branchenverzeichnis 1929"),
("legnagyobb folt", "largest patch", "plus grande tache", "größter Fleck"),
("további foltok", "further patches", "autres taches", "weitere Flecken"),
("zaj (egyik foltba sem tartozik)", "noise (in no patch)", "bruit (hors de toute tache)", "Rauschen (in keinem Fleck)"),
("folt · zaj", "patches · noise", "taches · bruit", "Flecken · Rauschen"),
("% · legnagyobb folt:", "% · largest patch:", "% · plus grande tache :", "% · größter Fleck:"),
("Figyelem: a kép a választott sugártól függ.", "Note: the picture depends on the chosen radius. At 100 m it falls apart, from 150 m it merges into one giant patch; no setting is “the” right one.", "Attention : l’image dépend du rayon choisi. À 100 m elle se fragmente, à partir de 150 m elle fusionne en une seule tache géante ; aucun réglage n’est « le » bon.", "Achtung: Das Bild hängt vom gewählten Radius ab. Bei 100 m zerfällt es, ab 150 m verschmilzt es zu einem Riesenfleck; keine Einstellung ist „die“ richtige."),
("A DBSCAN nem cellákat", "DBSCAN groups the entry points themselves rather than cells: it treats as a concentration any place with at least 10 entries of the same sector group within a given radius. This removes the error caused by grid placement, but the method has its own arbitrary parameter, the search radius. At 100 m every sector group breaks into 14–38 small pieces and 21–49% of entries belong to no group; from 150 m the continuous built-up inner city merges into one giant cluster that absorbs 62–88% of entries. HDBSCAN, which handles varying density, splits the office, commercial and food groups into 32–68 small pieces but merges the industrial groups almost into a single block. The result can also be viewed on the map in the third position of the “Representation” switch on the left: changing the group and the radius makes the method’s flaw directly visible.", "DBSCAN regroupe directement les points des entrées et non des cellules : il considère comme concentration tout lieu comptant au moins 10 entrées du même groupe sectoriel dans un rayon donné. L’erreur liée à la position de la grille disparaît, mais la méthode a son propre paramètre arbitraire, le rayon de recherche. À 100 m, chaque groupe se fragmente en 14–38 petits morceaux et 21–49 % des entrées n’appartiennent à aucun groupe ; à partir de 150 m, le bâti continu du centre fusionne en un seul amas géant qui absorbe 62–88 % des entrées. HDBSCAN, qui gère les densités variables, découpe les groupes bureaux, commerce et alimentation en 32–68 petits morceaux, mais fond les groupes industriels presque en un seul bloc. Le résultat est aussi visible sur la carte, dans la troisième position du sélecteur « Représentation » à gauche : en changeant le groupe et le rayon, le défaut de la méthode devient directement visible.", "DBSCAN gruppiert direkt die Punkte der Einträge statt Zellen: Als Verdichtung gilt jeder Ort mit mindestens 10 Einträgen derselben Branchengruppe innerhalb eines bestimmten Radius. Damit entfällt der Fehler durch die Rasterlage, doch die Methode hat einen eigenen willkürlichen Parameter, den Suchradius. Bei 100 m zerfällt jede Branchengruppe in 14–38 kleine Teile, und 21–49 % der Einträge gehören keiner Gruppe an; ab 150 m verschmilzt die zusammenhängende Bebauung der Innenstadt zu einem Riesencluster, der 62–88 % der Einträge aufnimmt. HDBSCAN, das wechselnde Dichten berücksichtigt, zerlegt die Büro-, Handels- und Lebensmittelgruppen in 32–68 kleine Teile, fasst die Industriegruppen aber fast zu einem Block zusammen. Das Ergebnis ist auch auf der Karte in der dritten Stellung des Schalters „Darstellung“ links zu sehen: Durch Ändern von Gruppe und Radius wird die Schwäche der Methode unmittelbar sichtbar."),
]
import re
exec(open('kinyer.py').read().split("# a <style> blokkokat kihagyjuk")[0].replace("s = open(SRC", "s = ''#"))
s = open('/home/claude/work/site/index.html', encoding='utf-8').read(); R = set(m.group(0).strip() for m in RUN.finditer(s))
hiba = 0
for i, l in enumerate(['en', 'fr', 'de'], 1):
    M = json.load(open(f'{l}.json'))
    for t in T:
        hits = [r for r in R if r == t[0]] or [r for r in R if r.startswith(t[0]) and r not in M]
        if len(hits) != 1: print('HIBA', l, t[0][:40], len(hits)); hiba += 1; continue
        M[hits[0]] = t[i]
    json.dump(M, open(f'{l}.json', 'w'), ensure_ascii=False, indent=0)
print('hiba', hiba)
