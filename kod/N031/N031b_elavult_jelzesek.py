# N031b – az elavult „nincs feldolgozva” jelzések javítása:
# (1) a térkép évenkénti kötetleírásai (data/idoretegek.json, retegek[].megj): 1917, 1936, 1948, 1949 szaknévsor;
# (2) Források oldal: a büntetőperek átkerülnek a „Feldolgozásra váró” listából a „Feldolgozott források” közé (új 6. pont), a térképi segédletek 7. pont lesz.
import json, re, shutil, os
# ---------- (1) idoretegek.json – nyers szövegcsere, hogy a fájl többi része bájtra azonos maradjon
src = '/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/idoretegek.json'
t = open(src, encoding='utf-8').read()
CS = [
 ('A szaknévsor (576–861. o.) még nincs feldolgozva; az ágazat a névben szereplő foglalkozásból becsült.',
  'A szaknévsor (579–862. o.) feldolgozva: a betűrendes tételek 57%-a szaknévsori ágazatot kapott, a többié a névben szereplő foglalkozásból becsült.'),
 ('A szaknévsor (415–620. o.) még nincs feldolgozva.',
  'A szaknévsor (415–620. o.) feldolgozva; a térképi tételek 29%-a kapott szaknévsori ágazatot.'),
 ('A szaknévsor (331–561. o.) még nincs feldolgozva.',
  'A szaknévsor (331–561. o.) feldolgozva; a térképi tételek 13%-a kapott szaknévsori ágazatot.'),
 ('A 29–44. oldali pótlást és a szaknévsort (377–558. o.) nem dolgoztuk fel.',
  'A szaknévsor (377–558. o.) feldolgozva; a térképi tételek 10%-a kapott szaknévsori ágazatot. A 29–44. oldali pótlást nem dolgoztuk fel.'),
]
for a, b in CS:
    assert t.count(a) == 1, a; t = t.replace(a, b)
json.loads(t)
os.makedirs('/home/claude/N031/site/data', exist_ok=True)
open('/home/claude/N031/site/data/idoretegek.json', 'w', encoding='utf-8').write(t)
print('idoretegek.json kész')
# ---------- (2) Források oldal
A = {
 'hu': ('<dt>Büntetőperek (BFL, Hungaricana)</dt><dd>ügyészségi és bírósági büntetőperek rekordjai; bűnözéstörténeti réteghez, kizárólag összesítve</dd>',
        '''<div class="src"><h3>6. Büntetőperek, 1890–1949</h3>
   <div class="meta">Budapest Főváros Levéltára · <a href="https://archives.hungaricana.hu/hu/" target="_blank" rel="noopener">Hungaricana: levéltári adatbázisok</a> · <span class="tag p">összesítve</span></div>
   <p>Az ügyészségek és bíróságok büntetőpereinek levéltári rekordjai: a vádlott neve, foglalkozása, lakcíme, a vád és az ügy éve.</p>
   <dl><dt>Terjedelem</dt><dd>178 542 vádlott öt idősávban (1890–1918, 1919–1920, 1921–1927, 1928–1944, 1945–1949); ebből 24 134 budapesti lakcím van a térképen</dd>
   <dt>Feldolgozás</dt><dd>a levéltári rekordokból: ügytípus a vád és az ügyleírás kulcsszavai alapján, a lakcím geokódolása, összekötés a telefonkönyvekkel és a háztulajdonosi jegyzékekkel, kerületi arány a népszámlálások alapján</dd>
   <dt>A honlapon</dt><dd>„Bűnös város” fül: a vádlottak lakcím szerinti térképe ügytípusonként, kerületi arány 1000 lakosra</dd>
   <dt>Korlát</dt><dd>a térkép a büntetőeljárást mutatja, nem a bűnözést; a levéltár egyes időszakokban válogatva, főként a politikai pereket dolgozta fel</dd></dl></div>
   '''),
 'en': ('<dt>Criminal cases (BFL, Hungaricana)</dt><dd>records of prosecution and court criminal cases; for a crime-history layer, aggregated only</dd>',
        '''<div class="src"><h3>6. Criminal cases, 1890–1949</h3>
   <div class="meta">Budapest City Archives · <a href="https://archives.hungaricana.hu/en/" target="_blank" rel="noopener">Hungaricana: archival databases</a> · <span class="tag p">aggregated</span></div>
   <p>Archival records of criminal cases of the prosecution and the courts: the defendant’s name, occupation and address, the charge and the year of the case.</p>
   <dl><dt>Extent</dt><dd>178,542 defendants in five periods (1890–1918, 1919–1920, 1921–1927, 1928–1944, 1945–1949); 24,134 Budapest addresses of these are on the map</dd>
   <dt>Processing</dt><dd>from the archival records: case type from keywords of the charge and the case description, geocoding of the address, linking with the phone books and the house-owner registers, district rates based on the censuses</dd>
   <dt>On the site</dt><dd>“Sinful city” tab: map of defendants by address and case type, district rate per 1,000 inhabitants</dd>
   <dt>Limitation</dt><dd>the map shows criminal prosecution, not crime; for some periods the archives indexed the material selectively, mainly political trials</dd></dl></div>
   '''),
 'de': ('<dt>Strafprozesse (BFL, Hungaricana)</dt><dd>Datensätze staatsanwaltschaftlicher und gerichtlicher Strafprozesse; für eine kriminalitätsgeschichtliche Ebene, nur aggregiert</dd>',
        '''<div class="src"><h3>6. Strafprozesse, 1890–1949</h3>
   <div class="meta">Budapester Stadtarchiv · <a href="https://archives.hungaricana.hu/de/" target="_blank" rel="noopener">Hungaricana: Archivdatenbanken</a> · <span class="tag p">aggregiert</span></div>
   <p>Archivdatensätze staatsanwaltschaftlicher und gerichtlicher Strafprozesse: Name, Beruf und Anschrift der Angeklagten, Anklage und Jahr des Verfahrens.</p>
   <dl><dt>Umfang</dt><dd>178.542 Angeklagte in fünf Zeitabschnitten (1890–1918, 1919–1920, 1921–1927, 1928–1944, 1945–1949); davon 24.134 Budapester Anschriften auf der Karte</dd>
   <dt>Bearbeitung</dt><dd>aus den Archivdatensätzen: Verfahrenstyp nach Stichwörtern der Anklage und der Fallbeschreibung, Geokodierung der Anschrift, Verknüpfung mit den Telefonbüchern und Hauseigentümerverzeichnissen, Bezirksraten auf Grundlage der Volkszählungen</dd>
   <dt>Auf der Website</dt><dd>Reiter „Sündige Stadt“: Karte der Angeklagten nach Anschrift und Verfahrenstyp, Bezirksrate je 1.000 Einwohner</dd>
   <dt>Einschränkung</dt><dd>die Karte zeigt Strafverfolgung, nicht Kriminalität; für einige Zeitabschnitte hat das Archiv das Material ausgewählt erschlossen, vor allem politische Prozesse</dd></dl></div>
   '''),
 'fr': ('<dt>Procès pénaux (BFL, Hungaricana)</dt><dd>notices de procès pénaux du parquet et des tribunaux ; pour une couche d’histoire de la criminalité, uniquement agrégée</dd>',
        '''<div class="src"><h3>6. Procès pénaux, 1890–1949</h3>
   <div class="meta">Archives de la ville de Budapest · <a href="https://archives.hungaricana.hu/fr/" target="_blank" rel="noopener">Hungaricana : bases de données d’archives</a> · <span class="tag p">agrégé</span></div>
   <p>Notices d’archives des procès pénaux du parquet et des tribunaux : nom, profession et adresse de l’accusé, chef d’accusation et année de l’affaire.</p>
   <dl><dt>Étendue</dt><dd>178 542 accusés en cinq périodes (1890–1918, 1919–1920, 1921–1927, 1928–1944, 1945–1949) ; 24 134 adresses budapestoises figurent sur la carte</dd>
   <dt>Traitement</dt><dd>à partir des notices d’archives : type d’affaire d’après les mots-clés de l’accusation et de la description, géocodage de l’adresse, liaison avec les annuaires téléphoniques et les répertoires de propriétaires, taux par arrondissement d’après les recensements</dd>
   <dt>Sur le site</dt><dd>onglet « Ville coupable » : carte des accusés par adresse et type d’affaire, taux par arrondissement pour 1 000 habitants</dd>
   <dt>Limite</dt><dd>la carte montre la procédure pénale, non la criminalité ; pour certaines périodes, les archives n’ont indexé qu’une sélection, surtout les procès politiques</dd></dl></div>
   '''),
}
def forrasok(s, ny):
    regi, blokk = A[ny]
    assert s.count(regi) == 1, (ny, 'B-sor'); s = s.replace(regi, '')
    i = s.index('function viewForrasok'); j = s.index('<div class="src"><h3>6. ', i)
    s = s[:j] + blokk + '<div class="src"><h3>7. ' + s[j + len('<div class="src"><h3>6. '):]
    return s
for v in ['hallo-budapest', 'hallo-budapest_belso']:
    for l, ny in [('', 'hu'), ('en/', 'en'), ('de/', 'de'), ('fr/', 'fr')]:
        p = f'/home/claude/N031/site/{v}/{l}index.html'; s = open(p, encoding='utf-8').read()
        if v == 'hallo-budapest_belso' and A[ny][0] not in s: print(v, ny, 'B-sor nincs – kihagyva'); continue
        s = forrasok(s, ny); open(p, 'w', encoding='utf-8').write(s); print(v, ny, 'kész')
