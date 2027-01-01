# honlap_fix284.py – 284: a Céghálók fül „A tényezők súlya korszakonként” ábrájának képaláírásában a próbákról szóló
# homályos mondat („… lényegében ugyanez a sorrend”) helyett a mért eredmény (271_rem_vegleges.csv). Négy nyelv, más nem változik.
# A „HÉV” helyi érdekű vasút, nem elővárosi vasút: az angol, német, francia szöveg ezt is javítja.
# Használat: python3 honlap_fix284.py <forrás lapok mappa> <cél mappa>
import sys, os, shutil
SRC, DST = sys.argv[1:3]
CSERE = {
 'index.html': ('50 kontrollpárral, másik véletlenmaggal és a HÉV-cégek nélkül is lényegében ugyanez a sorrend.',
  'ellenőrzésként három további futás készült: eseményenként 50 kontrollpárral (20 helyett); a kontrollpárok másik véletlen kiválasztásával (más véletlenmaggal); a 82 vasúti és helyi érdekű vasúti (HÉV) cég kihagyásával, ami 1930–1937-ben az események negyedét érinti (756 helyett 572 marad). A tényezők súly szerinti sorrendje mindhárom futásban megegyezik a fő modellével, két eltéréssel: 1930–1937-ben két futásban az új cég és a cégek mérete helyet cserél az első két helyen; a HÉV-cégek nélkül 1930–1937-ben a jegyzők azonos lakókerülete megelőzi a korábbi kapcsolatok számát, de ekkor mindkettő a szignifikancia küszöbe alatt marad (2,4, ill. 1,4).'),
 'en/index.html': ('with 50 control pairs, another random seed and without the suburban railway (HÉV) firms the order stays essentially the same.',
  'as a check, the model was run three more times: with 50 control pairs per event (instead of 20); with a different random selection of the control pairs (another random seed); and without the 82 railway and local railway (HÉV) firms, which in 1930–1937 removes a quarter of the events (572 remain instead of 756). In all three runs the factors rank by weight as in the main model, with two deviations: in 1930–1937, new firm and firm size swap the first two places in two of the runs; without the HÉV firms, in 1930–1937 signatories living in the same district rank above the number of earlier ties, but both then stay below the significance threshold (2.4 and 1.4).'),
 'de/index.html': ('mit 50 Kontrollpaaren, einem anderen Zufallsstartwert und ohne die Vorortbahn-(HÉV-)Firmen bleibt die Reihenfolge im Wesentlichen gleich.',
  'zur Kontrolle wurde das Modell dreimal zusätzlich berechnet: mit 50 Kontrollpaaren je Ereignis (statt 20); mit einer anderen zufälligen Auswahl der Kontrollpaare (anderer Zufallsstartwert); und ohne die 82 Eisenbahn- und Lokalbahnfirmen (HÉV), wodurch 1930–1937 ein Viertel der Ereignisse wegfällt (572 statt 756). In allen drei Läufen ist die Rangfolge der Faktoren nach ihrem Gewicht dieselbe wie im Hauptmodell, mit zwei Abweichungen: 1930–1937 tauschen neue Firma und Firmengröße in zwei Läufen die ersten beiden Plätze; ohne die HÉV-Firmen liegt 1930–1937 der gemeinsame Wohnbezirk der Zeichner vor der Zahl früherer Verbindungen, beide bleiben dann aber unter der Signifikanzschwelle (2,4 bzw. 1,4).'),
 'fr/index.html': ('avec 50 paires témoins, une autre graine aléatoire et sans les entreprises du chemin de fer de banlieue (HÉV), l’ordre reste pour l’essentiel le même.',
  'à titre de contrôle, le modèle a été estimé trois fois de plus : avec 50 paires témoins par événement (au lieu de 20) ; avec un autre tirage aléatoire des paires témoins (autre graine aléatoire) ; et sans les 82 entreprises ferroviaires et de chemins de fer d’intérêt local (HÉV), ce qui retire un quart des événements de 1930–1937 (572 au lieu de 756). Dans les trois cas, le classement des facteurs selon leur poids est celui du modèle principal, à deux écarts près : en 1930–1937, l’entreprise nouvelle et la taille des entreprises échangent les deux premières places dans deux des estimations ; sans les entreprises HÉV, en 1930–1937, le même arrondissement de résidence des signataires passe devant le nombre de liens antérieurs, mais tous deux restent alors sous le seuil de signification (2,4 et 1,4).'),
}
if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, symlinks=False)
for f, (regi, uj) in CSERE.items():
    p = os.path.join(DST, f); t = open(p, encoding='utf-8').read()
    assert t.count(regi) == 1, (f, t.count(regi))
    t = t.replace(regi, uj); open(p, 'w', encoding='utf-8').write(t); print(f, 'csere 1')
