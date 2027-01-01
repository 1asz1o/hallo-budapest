# B005 – a „Bűnös város” felugró ablakában a vádlott neve is megjelenik; az adatvédelmi szövegek ennek megfelelően
# Használat: python B005_honlap_nevek.py <08_honlap mappa>
import sys, os, json
ROOT = sys.argv[1]
POP_OLD = '.setHTML(`<div class="pp"><b>${esc(BVT.kat[p[3]])}</b>'
POP_NEW = '.setHTML(`<div class="pp">${BV.nev&&BV.nev[p[9]]?`<div style="font-weight:700;font-size:14px;margin-bottom:2px">${esc(BV.nev[p[9]])}</div>`:\'\'}<b>${esc(BVT.kat[p[3]])}</b>'
TX = {
 'hu': [("Kattints egy pontra az ügy adataiért. A vádlottak neve a honlapon nem jelenik meg; a levéltári rekord a forrás teljes adatait mutatja.",
         "Kattints egy pontra a vádlott nevéért és az ügy adataiért; a levéltári rekord a forrás teljes adatait mutatja."),
        ("<b>Adatvédelem.</b> A vádlottak nevét a honlap nem közli; a pont a levéltári rekordra mutat, ahol a forrás teljes adatai olvashatók. A levéltár által védettnek jelölt adatokat nem vettük át.",
         "<b>Adatvédelem.</b> A nevek és adatok a levéltár nyilvános, kereshető adatbázisából származnak, változtatás nélkül; minden pont a levéltári rekordra mutat. A levéltár által védettnek jelölt adatokat nem vettük át.")],
 'en': [("Click a point for the case details. Defendants’ names are not shown on this site; the archival record holds the full data of the source.",
         "Click a point for the defendant’s name and the case details; the archival record holds the full data of the source."),
        ("<b>Data protection.</b> This site does not publish defendants’ names; each point links to the archival record, where the full data of the source can be read. Data marked as protected by the archives have not been taken over.",
         "<b>Data protection.</b> Names and data come unchanged from the archives’ public, searchable database; each point links to the archival record. Data marked as protected by the archives have not been taken over.")],
 'de': [("Klicken Sie auf einen Punkt für die Angaben zum Verfahren. Die Namen der Angeklagten werden auf dieser Website nicht gezeigt; der Archivdatensatz enthält die vollständigen Angaben der Quelle.",
         "Klicken Sie auf einen Punkt für den Namen des Angeklagten und die Angaben zum Verfahren; der Archivdatensatz enthält die vollständigen Angaben der Quelle."),
        ("<b>Datenschutz.</b> Die Website veröffentlicht die Namen der Angeklagten nicht; jeder Punkt verweist auf den Archivdatensatz, in dem die vollständigen Angaben der Quelle zu lesen sind. Vom Archiv als geschützt markierte Angaben wurden nicht übernommen.",
         "<b>Datenschutz.</b> Namen und Angaben stammen unverändert aus der öffentlichen, recherchierbaren Datenbank des Archivs; jeder Punkt verweist auf den Archivdatensatz. Vom Archiv als geschützt markierte Angaben wurden nicht übernommen.")],
 'fr': [("Cliquez sur un point pour les données de l’affaire. Les noms des accusés ne sont pas affichés sur ce site ; la notice d’archives donne les données complètes de la source.",
         "Cliquez sur un point pour le nom de l’accusé et les données de l’affaire ; la notice d’archives donne les données complètes de la source."),
        ("<b>Protection des données.</b> Le site ne publie pas les noms des accusés ; chaque point renvoie à la notice d’archives, où les données complètes de la source peuvent être consultées. Les données signalées comme protégées par les archives n’ont pas été reprises.",
         "<b>Protection des données.</b> Les noms et les données proviennent sans modification de la base publique et consultable des archives ; chaque point renvoie à la notice d’archives. Les données signalées comme protégées par les archives n’ont pas été reprises.")],
}
def patch(path, lang):
    s = open(path, encoding='utf-8').read()
    if 'BV.nev' in s: print('már javítva', path); return
    R = [(POP_OLD, POP_NEW)] + [(json.dumps(a, ensure_ascii=False)[1:-1], json.dumps(b, ensure_ascii=False)[1:-1]) for a, b in TX[lang]]
    for a, b in R:
        c = s.count(a)
        if c != 1: sys.exit(f'HIBA {path}: {a[:50]} {c}x')
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)
for root in [r for r in ('hallo-budapest', 'hallo-budapest_belso') if os.path.isdir(os.path.join(ROOT, r))]:
    for lang in ('hu', 'en', 'de', 'fr'):
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        if os.path.exists(p): patch(p, lang)
