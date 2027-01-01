# B004 – „Bűnös város” tematikus fül a Halló, Budapest! honlapon (nyilvános + belső, hu/en/de/fr)
# Használat: python B004_honlap_bunos_varos.py <08_honlap mappa>
import json, sys, os

ROOT = sys.argv[1]

# ---------------------------------------------------------------- szövegek
T = {
 'hu': dict(
  tema='Bűnös város <span>büntetőperek 1890–1949</span>',
  menu='Vádlottak térképe<small>politikai perek, sajtóperek, népbíróság</small>',
  kat=['1919-es cselekmények (Tanácsköztársaság)', 'egyéb politikai (izgatás, felforgatás stb.)', 'sajtó és becsület', 'gazdasági (csalás, sikkasztás, csőd)',
       'vagyon elleni', 'személy elleni', 'népbíróság, népügyészség, igazolás', 'egyéb', 'jogcím nélkül'],
  pont=['házszám szerinti hely', 'közeli házszám', 'csak utcaszintű hely'],
  ev='Év', jog='Jogcím', fog='Foglalkozás', link='Levéltári rekord (BFL, Hungaricana) ↗',
  leg='Vádlottak lakóhelye', legk='kattints a ki-/bekapcsoláshoz', halv='halványabb pont: csak utcaszintű hely',
  ctrl_h='Megjelenítés', pontok='Pontok, ügytípus szerint', hok='Sűrűség (hőtérkép)',
  ctrl_p='Kattints egy pontra az ügy adataiért. A vádlottak neve a honlapon nem jelenik meg; a levéltári rekord a forrás teljes adatait mutatja.',
  h2='Bűnös város', forras='Budapest Főváros Levéltára: Büntetőügyek adatbázis (Hungaricana)',
  sor=lambda: "`${nev}: ${D.osszes[nev].toLocaleString('hu-HU')} vádlott; budapesti, térképre tehető lakcím: ${(D.geo[nev]||0).toLocaleString('hu-HU')}`",
  mit_h='Mit mutat a térkép?',
  mit='Budapest Főváros Levéltára mintegy 236 ezer büntetőügyet tett kereshetővé; ebből kb. 133 ezer esik 1950 elé. A rekordok a <b>vádlottakat</b> rögzítik – nevet, foglalkozást, életkort, lakcímet és a vád jogcímét. A pontok tehát a vádlottak <b>lakóhelyét</b> mutatják, nem a cselekmény helyszínét. A lakcímeket a honlap telefonkönyvi címtárával (1906, 1917, 1929, 1947 – mindig az ügy évéhez legközelebbi kötettel) tettük térképre.',
  osszet_h='A vádlottak ügytípus szerint (az időszak összes vádlottja)',
  megf_h='Megfigyelések',
  megf={'1890–1918': 'A Büntetőtörvényszék sorozata 1917-ig főleg köztörvényes ügyeket tartalmaz, de a vádlottaknál általában csak annyi áll: „Budapest”. Ezért alig van térképre tehető cím. A háborús évek (1917–1918) vagyon elleni és gazdasági ügyei alkotják az időszak legnagyobb csoportját.',
        '1919–1920': 'A Tanácsköztársaság utáni felelősségre vonás évei, az adatbázis legsűrűbb időszaka. A vádlottak lakóhelye a pesti belső és középső kerületekben – Terézvárosban, Erzsébetvárosban, Józsefvárosban – sűrűsödik: a térképre tett vádlottak több mint fele itt lakott. Foglalkozásuk szerint főleg gyári munkások, iparossegédek, tanítók és magánhivatalnokok; a telefonkönyvben közülük alig találni valakit.',
        '1921–1927': 'A sajtó- és becsületsértési perek évei (csúcspont: 1925–1927). A vádlottak újságírók, szerkesztők, nyomdatulajdonosok és ügyvédek, sokan a Lipótvárosban és a belső Pesten laktak. Közülük sokan a telefonkönyvben is szerepelnek – ugyanazon a címen.',
        '1928–1944': 'Kevés, válogatott anyag: a levéltár ebből az időszakból főleg a munkásmozgalmi és politikai pereket tette kereshetővé, a köztörvényes ügyek töredékesek.',
        '1945–1949': 'Népbírósági eljárások, népügyészségi feljelentések és igazolási ügyek. Lakcím csak az ügyek kisebb részénél szerepel. A térképre tett vádlottak lakóhelye egyenletesebben oszlik el a városban, és a budai kerületek (Lágymányos, Pasarét, a XI–XII. kerület) aránya feltűnően nagyobb, mint a korábbi időszakokban.'},
  korl_h='Korlátok',
  korl=['Nem a bűnözést, hanem a <b>büntetőeljárást</b> mutatja, és azt is válogatva: a levéltár a politikai és munkásmozgalmi pereket kiemelten dolgozta fel.',
        'A cím a vádlott lakóhelye; a cselekmény helye csak elvétve szerepel az ügyleírásban.',
        'Az ügytípus a jogcím és az ügyleírás kulcsszavaiból adódik; az 1919–1921-es, jogcím nélküli ügyek többsége valószínűleg politikai, de nincs besorolva.',
        'Térképre csak a budapesti, utcát és házszámot megadó lakcímek kerültek; az azóta eltűnt utcák és a helynevek (telepek, erdősorok) kimaradtak.',
        'Az 1930 előtti és utáni kerületbeosztás eltér, ezért a kerületek közvetlenül nem vethetők össze.'],
  adatv='<b>Adatvédelem.</b> A vádlottak nevét a honlap nem közli; a pont a levéltári rekordra mutat, ahol a forrás teljes adatai olvashatók. A levéltár által védettnek jelölt adatokat nem vettük át.',
  belso=' (B001–B003; honlap: B004)',
  evek=['1890–1918', '1919–1920', '1921–1927', '1928–1944', '1945–1949'],
  evc={'1890–1918': 'BFL Büntetőügyek, 1890–1918 (főleg Büntetőtörvényszék és Királyi Ügyészség)', '1919–1920': 'BFL Büntetőügyek, 1919–1920 (Királyi Ügyészség, Forradalmi Törvényszék, Büntetőtörvényszék)',
       '1921–1927': 'BFL Büntetőügyek, 1921–1927 (Királyi Ügyészség, Büntetőtörvényszék)', '1928–1944': 'BFL Büntetőügyek, 1928–1944 (válogatott: munkásmozgalmi és politikai perek)',
       '1945–1949': 'BFL Büntetőügyek, 1945–1949 (Népbíróság, Népügyészség, igazolási eljárás, Törvényszék)'},
  loc='hu-HU'),
 'en': dict(
  tema='Sinful city <span>criminal cases 1890–1949</span>',
  menu='Map of defendants<small>political trials, press trials, people’s courts</small>',
  kat=['1919 acts (Hungarian Soviet Republic)', 'other political (incitement, subversion etc.)', 'press and libel', 'economic (fraud, embezzlement, bankruptcy)',
       'against property', 'against the person', 'people’s court, people’s prosecution, screening', 'other', 'no charge recorded'],
  pont=['house-number location', 'nearby house number', 'street-level location only'],
  ev='Year', jog='Charge', fog='Occupation', link='Archival record (BFL, Hungaricana) ↗',
  leg='Defendants’ residences', legk='click to toggle', halv='paler dot: street-level location only',
  ctrl_h='Display', pontok='Points, by type of case', hok='Density (heat map)',
  ctrl_p='Click a point for the case details. Defendants’ names are not shown on this site; the archival record holds the full data of the source.',
  h2='Sinful city', forras='Budapest City Archives: Criminal cases database (Hungaricana)',
  sor=lambda: "`${nev}: ${D.osszes[nev].toLocaleString('en-GB')} defendants; Budapest addresses that can be mapped: ${(D.geo[nev]||0).toLocaleString('en-GB')}`",
  mit_h='What does the map show?',
  mit='The Budapest City Archives has made some 236,000 criminal cases searchable, about 133,000 of them before 1950. The records describe the <b>defendants</b> – name, occupation, age, address and the legal charge. The points therefore show where defendants <b>lived</b>, not where the act took place. Addresses were mapped with this site’s directory gazetteer (1906, 1917, 1929, 1947 – always the volume closest to the year of the case).',
  osszet_h='Defendants by type of case (all defendants of the period)',
  megf_h='Observations',
  megf={'1890–1918': 'Until 1917 the Criminal Court series contains mainly ordinary criminal cases, but defendants are usually recorded only as living in “Budapest”, so very few addresses can be mapped. Property and economic offences of the war years (1917–1918) form the largest group.',
        '1919–1920': 'The years of reckoning after the Hungarian Soviet Republic – the densest period of the database. Defendants lived mostly in the inner and middle districts of Pest – Terézváros, Erzsébetváros, Józsefváros – where more than half of the mapped defendants resided. By occupation they were chiefly factory workers, journeymen, teachers and clerks; hardly any of them appear in the telephone directory.',
        '1921–1927': 'The years of press and libel trials (peaking in 1925–1927). Defendants were journalists, editors, printers and lawyers, many living in Lipótváros and inner Pest. Many of them also appear in the telephone directory – at the same address.',
        '1928–1944': 'Little and selective material: for this period the archives mainly indexed labour-movement and political trials; ordinary criminal cases are fragmentary.',
        '1945–1949': 'People’s court proceedings, people’s prosecution reports and screening (vetting) cases. An address is given only in a minority of cases. Mapped defendants are spread more evenly across the city, and the Buda districts (Lágymányos, Pasarét, districts XI–XII) have a markedly larger share than in earlier periods.'},
  korl_h='Limitations',
  korl=['It shows <b>criminal proceedings</b>, not crime itself – and selectively: the archives indexed political and labour-movement trials with priority.',
        'The address is the defendant’s residence; the place of the act is mentioned only occasionally in the case description.',
        'The type of case is derived from keywords of the charge and description; most cases of 1919–1921 without a charge are probably political but remain unclassified.',
        'Only Budapest addresses with street and house number are mapped; streets that have since disappeared and place names (settlements, “erdősor” rows) are missing.',
        'District boundaries before and after 1930 differ, so districts cannot be compared directly.'],
  adatv='<b>Data protection.</b> This site does not publish defendants’ names; each point links to the archival record, where the full data of the source can be read. Data marked as protected by the archives have not been taken over.',
  belso=' (B001–B003; website: B004)',
  evc={'1890–1918': 'BFL criminal cases, 1890–1918 (mainly Criminal Court and Royal Prosecutor’s Office)', '1919–1920': 'BFL criminal cases, 1919–1920 (Royal Prosecutor’s Office, Revolutionary Tribunal, Criminal Court)',
       '1921–1927': 'BFL criminal cases, 1921–1927 (Royal Prosecutor’s Office, Criminal Court)', '1928–1944': 'BFL criminal cases, 1928–1944 (selective: labour-movement and political trials)',
       '1945–1949': 'BFL criminal cases, 1945–1949 (People’s Court, People’s Prosecution, screening, Court)'},
  loc='en-GB'),
 'de': dict(
  tema='Sündige Stadt <span>Strafsachen 1890–1949</span>',
  menu='Karte der Angeklagten<small>politische Prozesse, Presseprozesse, Volksgerichte</small>',
  kat=['Taten von 1919 (Räterepublik)', 'sonstige politische (Aufwiegelung, Umsturz u. a.)', 'Presse und Ehrverletzung', 'Wirtschaft (Betrug, Unterschlagung, Bankrott)',
       'gegen das Eigentum', 'gegen die Person', 'Volksgericht, Volksstaatsanwaltschaft, Überprüfung', 'sonstige', 'ohne Rechtstitel'],
  pont=['Lage nach Hausnummer', 'nahe Hausnummer', 'nur Straßenebene'],
  ev='Jahr', jog='Rechtstitel', fog='Beruf', link='Archivdatensatz (BFL, Hungaricana) ↗',
  leg='Wohnorte der Angeklagten', legk='zum Ein-/Ausblenden klicken', halv='blasserer Punkt: nur Straßenebene',
  ctrl_h='Darstellung', pontok='Punkte nach Art des Verfahrens', hok='Dichte (Heatmap)',
  ctrl_p='Klicken Sie auf einen Punkt für die Angaben zum Verfahren. Die Namen der Angeklagten werden auf dieser Website nicht gezeigt; der Archivdatensatz enthält die vollständigen Angaben der Quelle.',
  h2='Sündige Stadt', forras='Hauptstädtisches Archiv Budapest (BFL): Datenbank der Strafsachen (Hungaricana)',
  sor=lambda: "`${nev}: ${D.osszes[nev].toLocaleString('de-DE')} Angeklagte; kartierbare Budapester Adressen: ${(D.geo[nev]||0).toLocaleString('de-DE')}`",
  mit_h='Was zeigt die Karte?',
  mit='Das Hauptstädtische Archiv Budapest hat rund 236 000 Strafsachen recherchierbar gemacht, davon etwa 133 000 aus der Zeit vor 1950. Die Datensätze beschreiben die <b>Angeklagten</b> – Name, Beruf, Alter, Adresse und den Rechtstitel der Anklage. Die Punkte zeigen daher den <b>Wohnort</b> der Angeklagten, nicht den Tatort. Die Adressen wurden mit dem Adressverzeichnis dieser Website verortet (1906, 1917, 1929, 1947 – jeweils der dem Jahr des Verfahrens nächste Band).',
  osszet_h='Angeklagte nach Art des Verfahrens (alle Angeklagten des Zeitraums)',
  megf_h='Beobachtungen',
  megf={'1890–1918': 'Die Serie des Strafgerichts enthält bis 1917 vor allem gewöhnliche Strafsachen, doch bei den Angeklagten steht meist nur „Budapest“; kartierbare Adressen gibt es daher kaum. Eigentums- und Wirtschaftsdelikte der Kriegsjahre (1917–1918) bilden die größte Gruppe.',
        '1919–1920': 'Die Jahre der Abrechnung nach der Räterepublik – der dichteste Zeitraum der Datenbank. Die Angeklagten wohnten vor allem in den inneren und mittleren Pester Bezirken – Theresienstadt, Elisabethstadt, Josefstadt –, wo mehr als die Hälfte der kartierten Angeklagten lebte. Nach ihrem Beruf waren es vor allem Fabrikarbeiter, Gesellen, Lehrer und Angestellte; im Telefonbuch findet sich kaum einer von ihnen.',
        '1921–1927': 'Die Jahre der Presse- und Ehrverletzungsprozesse (Höhepunkt 1925–1927). Angeklagt waren Journalisten, Redakteure, Druckereibesitzer und Anwälte, viele wohnhaft in der Leopoldstadt und im inneren Pest. Viele von ihnen stehen auch im Telefonbuch – unter derselben Adresse.',
        '1928–1944': 'Wenig und ausgewähltes Material: Für diesen Zeitraum hat das Archiv vor allem Prozesse der Arbeiterbewegung und politische Prozesse erschlossen; gewöhnliche Strafsachen sind lückenhaft.',
        '1945–1949': 'Volksgerichtsverfahren, Anzeigen der Volksstaatsanwaltschaft und Überprüfungsverfahren. Eine Adresse ist nur bei einem kleineren Teil der Fälle angegeben. Die kartierten Angeklagten verteilen sich gleichmäßiger über die Stadt, und die Budaer Bezirke (Lágymányos, Pasarét, XI.–XII. Bezirk) haben einen deutlich größeren Anteil als zuvor.'},
  korl_h='Grenzen',
  korl=['Gezeigt wird nicht die Kriminalität, sondern das <b>Strafverfahren</b> – und auch das ausgewählt: Das Archiv hat politische Prozesse und solche der Arbeiterbewegung bevorzugt erschlossen.',
        'Die Adresse ist der Wohnort des Angeklagten; der Tatort erscheint nur vereinzelt in der Fallbeschreibung.',
        'Die Art des Verfahrens ergibt sich aus Schlüsselwörtern von Rechtstitel und Beschreibung; die meisten Verfahren von 1919–1921 ohne Rechtstitel sind vermutlich politisch, bleiben aber unklassifiziert.',
        'Kartiert sind nur Budapester Adressen mit Straße und Hausnummer; inzwischen verschwundene Straßen und Ortsbezeichnungen (Siedlungen, „erdősor“-Zeilen) fehlen.',
        'Die Bezirksgrenzen vor und nach 1930 unterscheiden sich; die Bezirke sind daher nicht direkt vergleichbar.'],
  adatv='<b>Datenschutz.</b> Die Website veröffentlicht die Namen der Angeklagten nicht; jeder Punkt verweist auf den Archivdatensatz, in dem die vollständigen Angaben der Quelle zu lesen sind. Vom Archiv als geschützt markierte Angaben wurden nicht übernommen.',
  belso=' (B001–B003; Website: B004)',
  evc={'1890–1918': 'BFL Strafsachen, 1890–1918 (vor allem Strafgericht und Königliche Staatsanwaltschaft)', '1919–1920': 'BFL Strafsachen, 1919–1920 (Königliche Staatsanwaltschaft, Revolutionstribunal, Strafgericht)',
       '1921–1927': 'BFL Strafsachen, 1921–1927 (Königliche Staatsanwaltschaft, Strafgericht)', '1928–1944': 'BFL Strafsachen, 1928–1944 (ausgewählt: Prozesse der Arbeiterbewegung und politische Prozesse)',
       '1945–1949': 'BFL Strafsachen, 1945–1949 (Volksgericht, Volksstaatsanwaltschaft, Überprüfung, Gericht)'},
  loc='de-DE'),
 'fr': dict(
  tema='Ville coupable <span>affaires pénales 1890–1949</span>',
  menu='Carte des accusés<small>procès politiques, procès de presse, tribunaux populaires</small>',
  kat=['actes de 1919 (République des conseils)', 'autres politiques (incitation, subversion, etc.)', 'presse et diffamation', 'économiques (escroquerie, détournement, faillite)',
       'contre les biens', 'contre les personnes', 'tribunal populaire, parquet populaire, vérification', 'autres', 'sans chef d’accusation'],
  pont=['localisation au numéro', 'numéro voisin', 'localisation à la rue seulement'],
  ev='Année', jog='Chef d’accusation', fog='Profession', link='Notice d’archives (BFL, Hungaricana) ↗',
  leg='Domicile des accusés', legk='cliquer pour afficher/masquer', halv='point plus pâle : localisation à la rue seulement',
  ctrl_h='Affichage', pontok='Points, par type d’affaire', hok='Densité (carte de chaleur)',
  ctrl_p='Cliquez sur un point pour les données de l’affaire. Les noms des accusés ne sont pas affichés sur ce site ; la notice d’archives donne les données complètes de la source.',
  h2='Ville coupable', forras='Archives de la Ville de Budapest (BFL) : base des affaires pénales (Hungaricana)',
  sor=lambda: "`${nev} : ${D.osszes[nev].toLocaleString('fr-FR')} accusés ; adresses budapestoises cartographiables : ${(D.geo[nev]||0).toLocaleString('fr-FR')}`",
  mit_h='Que montre la carte ?',
  mit='Les Archives de la Ville de Budapest ont rendu consultables quelque 236 000 affaires pénales, dont environ 133 000 antérieures à 1950. Les notices décrivent les <b>accusés</b> – nom, profession, âge, adresse et chef d’accusation. Les points montrent donc le <b>domicile</b> des accusés, non le lieu des faits. Les adresses ont été localisées à l’aide du répertoire d’adresses de ce site (1906, 1917, 1929, 1947 – toujours le volume le plus proche de l’année de l’affaire).',
  osszet_h='Accusés par type d’affaire (tous les accusés de la période)',
  megf_h='Observations',
  megf={'1890–1918': 'Jusqu’en 1917, la série du Tribunal criminel contient surtout des affaires de droit commun, mais les accusés n’y sont le plus souvent domiciliés qu’à « Budapest » ; très peu d’adresses sont donc cartographiables. Les infractions contre les biens et économiques des années de guerre (1917–1918) forment le groupe le plus important.',
        '1919–1920': 'Les années de répression après la République des conseils – la période la plus dense de la base. Les accusés habitaient surtout les arrondissements centraux et intermédiaires de Pest – Terézváros, Erzsébetváros, Józsefváros –, où vivait plus de la moitié des accusés cartographiés. Par profession, ce sont surtout des ouvriers d’usine, des compagnons, des instituteurs et des employés ; presque aucun ne figure dans l’annuaire téléphonique.',
        '1921–1927': 'Les années des procès de presse et de diffamation (sommet en 1925–1927). Les accusés sont des journalistes, rédacteurs, imprimeurs et avocats, nombreux à Lipótváros et dans le centre de Pest. Beaucoup figurent aussi dans l’annuaire téléphonique – à la même adresse.',
        '1928–1944': 'Matériel peu abondant et sélectif : pour cette période, les archives ont surtout indexé les procès du mouvement ouvrier et les procès politiques ; les affaires de droit commun sont lacunaires.',
        '1945–1949': 'Procédures des tribunaux populaires, dénonciations du parquet populaire et procédures de vérification. Une adresse n’est indiquée que pour une minorité des affaires. Les accusés cartographiés se répartissent plus uniformément dans la ville, et les arrondissements de Buda (Lágymányos, Pasarét, XIe–XIIe) y pèsent nettement plus qu’auparavant.'},
  korl_h='Limites',
  korl=['La carte montre la <b>procédure pénale</b>, non la criminalité – et de façon sélective : les archives ont indexé en priorité les procès politiques et ceux du mouvement ouvrier.',
        'L’adresse est le domicile de l’accusé ; le lieu des faits n’apparaît qu’exceptionnellement dans la description de l’affaire.',
        'Le type d’affaire est déduit de mots-clés du chef d’accusation et de la description ; la plupart des affaires de 1919–1921 sans chef d’accusation sont probablement politiques mais restent non classées.',
        'Seules les adresses budapestoises avec rue et numéro sont cartographiées ; les rues disparues et les lieux-dits (lotissements, rangées « erdősor ») manquent.',
        'Les limites d’arrondissement diffèrent avant et après 1930 ; les arrondissements ne sont donc pas directement comparables.'],
  adatv='<b>Protection des données.</b> Le site ne publie pas les noms des accusés ; chaque point renvoie à la notice d’archives, où les données complètes de la source peuvent être consultées. Les données signalées comme protégées par les archives n’ont pas été reprises.',
  belso=' (B001–B003 ; site : B004)',
  evc={'1890–1918': 'BFL affaires pénales, 1890–1918 (surtout Tribunal criminel et Parquet royal)', '1919–1920': 'BFL affaires pénales, 1919–1920 (Parquet royal, Tribunal révolutionnaire, Tribunal criminel)',
       '1921–1927': 'BFL affaires pénales, 1921–1927 (Parquet royal, Tribunal criminel)', '1928–1944': 'BFL affaires pénales, 1928–1944 (sélectif : procès du mouvement ouvrier et politiques)',
       '1945–1949': 'BFL affaires pénales, 1945–1949 (Tribunal populaire, Parquet populaire, vérification, Tribunal)'},
  loc='fr-FR'),
}
EVEK = ['1890–1918', '1919–1920', '1921–1927', '1928–1944', '1945–1949']


def js_view(t, belso, pref):
    J = lambda x: json.dumps(x, ensure_ascii=False)
    BVT = dict(kat=t['kat'], pont=t['pont'], ev=t['ev'], jog=t['jog'], fog=t['fog'], link=t['link'], leg=t['leg'], legk=t['legk'], halv=t['halv'],
               ctrl_h=t['ctrl_h'], pontok=t['pontok'], hok=t['hok'], ctrl_p=t['ctrl_p'], h2=t['h2'], forras=t['forras'] + (t['belso'] if belso else ''),
               mit_h=t['mit_h'], mit=t['mit'], osszet_h=t['osszet_h'], megf_h=t['megf_h'], megf=t['megf'], korl_h=t['korl_h'], korl=t['korl'], adatv=t['adatv'])
    return """/* ---------- Bűnös város: a BFL büntetőügy-adatbázis vádlottjainak lakóhelye ---------- */
const BVT=""" + J(BVT) + """;
const BVSZIN=['#b2182b','#f4a582','#2166ac','#e6ab02','#4d4d4d','#1b9e77','#7b3294','#a6a6a6','#c9b8a8'];
let BV=null, BUNEV='1919–1920', BVMOD='pont'; const BVKI=new Set();
async function bvLoad(){ if(!BV) BV=await fetch('""" + pref + """data/bunos_varos.json').then(r=>r.json()); return BV; }
async function viewBunos(){
  base(true); setVis(['pts','pts-glow','pts-hl','utca-hit','utca-hl','utca-hl-glow','utca-sel','cell','cell-line','cell-shadow','utca-base'],false); alapMutat(true);
  const D=await bvLoad(); if(VIEW!=='bunos-varos') return;
  const sz=D.szeletek.find(x=>x[0]===BUNEV)||D.szeletek[1]; const nev=sz[0], a=sz[1], b=sz[2];
  const fp={type:'FeatureCollection',features:[]}; D.p.forEach((p,i)=>{ if(p[2]>=a&&p[2]<=b) fp.features.push({type:'Feature',geometry:{type:'Point',coordinates:[p[0],p[1]]},properties:{i,k:p[3],q:p[4]}}); });
  if(!map.getSource('bv')){ map.addSource('bv',{type:'geojson',data:fp});
    map.addLayer({id:'bv-heat',type:'heatmap',source:'bv',maxzoom:17,paint:{'heatmap-weight':1,'heatmap-intensity':['interpolate',['linear'],['zoom'],10,.25,15,.9],
      'heatmap-radius':['interpolate',['linear'],['zoom'],10,4,13,10,16,22],'heatmap-opacity':.8,
      'heatmap-color':['interpolate',['linear'],['heatmap-density'],0,'rgba(255,255,255,0)',.15,'#fde0c5',.35,'#f6a77c',.6,'#d9534f',.85,'#a01c2c',1,'#5c0a1a']}});
    map.addLayer({id:'bv',type:'circle',source:'bv',paint:{'circle-radius':['interpolate',['linear'],['zoom'],11,1.8,14,3.8,17,7],
      'circle-color':['match',['get','k'],...BVSZIN.flatMap((c,k)=>[k,c]),'#999'],'circle-stroke-color':'#fff','circle-stroke-width':['interpolate',['linear'],['zoom'],12,0,15,.8],
      'circle-opacity':['match',['get','q'],2,.45,.85]}});
    map.on('click','bv',e=>{ if(VIEW!=='bunos-varos') return; const p=BV.p[e.features[0].properties.i];
      popup.setLngLat([p[0],p[1]]).setHTML(`<div class="pp"><b>${esc(BVT.kat[p[3]])}</b><div><span class="k">${BVT.ev}:</span> ${p[2]}</div>${BV.jog[p[5]]?`<div><span class="k">${BVT.jog}:</span> ${esc(BV.jog[p[5]])}</div>`:''}${BV.fog[p[6]]?`<div><span class="k">${BVT.fog}:</span> ${esc(BV.fog[p[6]])}</div>`:''}<div class="k" style="font-size:11px">${esc(BVT.pont[p[4]])} · ${esc(BV.jelzet[p[8]])}</div><div style="margin-top:3px"><a href="https://archives.hungaricana.hu/hu/lear/Bunteto/${p[7]}/" target="_blank" rel="noopener">${BVT.link}</a></div></div>`).addTo(map); });
    map.on('mousemove','bv',()=>{ if(VIEW==='bunos-varos') map.getCanvas().style.cursor='pointer'; }); map.on('mouseleave','bv',()=>{ map.getCanvas().style.cursor=''; });
  } else map.getSource('bv').setData(fp);
  const flt=()=>{ map.setFilter('bv',['!',['in',['get','k'],['literal',[...BVKI]]]]); map.setFilter('bv-heat',['!',['in',['get','k'],['literal',[...BVKI]]]]); setVis(['bv'],BVMOD==='pont'); setVis(['bv-heat'],BVMOD==='hok'); };
  flt();
  const db={}; fp.features.forEach(f=>db[f.properties.k]=(db[f.properties.k]||0)+1);
  const l=document.getElementById('mleg'); l.style.display='block';
  l.innerHTML=`<b>${BVT.leg}, ${nev}</b><div class="muted" style="margin-bottom:3px">${BVT.legk}</div>`+BVT.kat.map((x,k)=>db[k]?`<div class="chk mlt" data-bk="${k}" style="cursor:pointer;${BVKI.has(k)?'opacity:.35;text-decoration:line-through':''}"><span style="display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px;vertical-align:-1px;background:${BVSZIN[k]}"></span>${esc(x)} <span class="muted">${db[k].toLocaleString('""" + t['loc'] + """')}</span></div>`:'').join('')+`<div class="muted" style="margin-top:4px">${BVT.halv}</div>`;
  l.querySelectorAll('[data-bk]').forEach(e=>e.onclick=()=>{ const k=+e.dataset.bk; BVKI.has(k)?BVKI.delete(k):BVKI.add(k); viewBunos(); });
  document.getElementById('ctrl').innerHTML=`<div class="sect"><h3>${BVT.ctrl_h}</h3><label class="chk"><input type="radio" name="bvm" value="pont" ${BVMOD==='pont'?'checked':''}> ${BVT.pontok}</label><label class="chk"><input type="radio" name="bvm" value="hok" ${BVMOD==='hok'?'checked':''}> ${BVT.hok}</label><p class="muted">${BVT.ctrl_p}</p></div>`;
  document.querySelectorAll('input[name=bvm]').forEach(i=>i.onchange=()=>{ BVMOD=i.value; flt(); });
  const ok=D.osszes_kat[nev]||{}; const N=D.osszes[nev]||1; const mx=Math.max(...Object.values(ok));
  const bars=D.kat.map((key,k)=>ok[key]?`<div class="bar"><span style="width:230px">${esc(BVT.kat[k])}</span><i style="width:${Math.round(150*ok[key]/mx)}px;background:${BVSZIN[k]}"></i><span class="n">${ok[key].toLocaleString('""" + t['loc'] + """')} (${Math.round(100*ok[key]/N)}%)</span></div>`:'').join('');
  const r=document.getElementById('res'); r.style.display='block';
  r.innerHTML=`<h2>${BVT.h2} <span class="evbadge">${nev}</span></h2>`+idosikBlokk(BVT.forras,[""" + t['sor']() + """])+
    `<h4>${BVT.mit_h}</h4><p>${BVT.mit}</p><h4>${BVT.megf_h}</h4><p>${BVT.megf[nev]||''}</p><h4>${BVT.osszet_h}</h4>${bars}`+
    `<h4>${BVT.korl_h}</h4><ul>${BVT.korl.map(x=>`<li>${x}</li>`).join('')}</ul><p class="muted">${BVT.adatv}</p>`;
  map.getContainer().style.right='var(--rw)'; map.resize(); rszUpd();
}
"""


def patch(path, lang, belso):
    t = T[lang]; pref = '' if lang == 'hu' else '../'
    s = open(path, encoding='utf-8').read()
    if 'viewBunos' in s:
        print('már javítva:', path); return
    R = [
        ('<div class="tema" data-tema="kozos">',
         f'<div class="tema" data-tema="bunos">{t["tema"]}</div>\n    <a href="#bunos-varos" data-v="bunos-varos"><span class="ico b">⚖</span><span>{t["menu"]}</span></a>\n    <div class="tema" data-tema="kozos">'),
        (".ico.k{background:#e5dcef;color:#4a2f6b}", ".ico.k{background:#e5dcef;color:#4a2f6b}.ico.b{background:#ecc9c9;color:#7a1f2b}"),
        ("'cegek-valtozasok'].includes(v)", "'cegek-valtozasok','bunos-varos'].includes(v)"),
        ("'cegek-valtozasok':viewCegValt})[view]();", "'cegek-valtozasok':viewCegValt,'bunos-varos':viewBunos})[view]();"),
        ("cegek:'halozat'};", "cegek:'halozat','bunos-varos':'bunos'};"),
        ('const TEMA_EVEK={', 'const TEMA_EVEK={\n  bunos:' + json.dumps([{'ev': e, 'c': t['evc'][e] if 'evc' in t else T['hu']['evc'][e], 'k': 1} for e in EVEK], ensure_ascii=False) + ','),
        ("s.querySelectorAll('button').forEach(b=>b.onclick=()=>{ const x=L.find(y=>y.ev===b.dataset.tev); if(!x.k) return;",
         "s.querySelectorAll('button').forEach(b=>b.onclick=()=>{ const x=L.find(y=>y.ev===b.dataset.tev); if(!x.k) return;\n    if(tema==='bunos'){ BUNEV=x.ev; viewBunos(); brandUpd(); return; }"),
        ("const akt=tema==='cegek'?", "const akt=tema==='bunos'?BUNEV:tema==='cegek'?"),
        (":(TEMA_EVEK[tema]||[]).find(y=>y.k);", ":tema==='bunos'?TEMA_EVEK.bunos.find(y=>y.ev===BUNEV):(TEMA_EVEK[tema]||[]).find(y=>y.k);"),
        ("if(map.getLayer('th')) setVis(['th'],false);", "if(map.getLayer('th')) setVis(['th'],false);\n  if(map.getLayer('bv')) setVis(['bv','bv-heat'],false);"),
        ('async function viewCegTerkep(){', js_view(t, belso, pref) + 'async function viewCegTerkep(){'),
    ]
    for a, b in R:
        c = s.count(a)
        if c != 1: sys.exit(f'HIBA {path}: „{a[:60]}” {c}×')
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)


for root, belso in (('hallo-budapest', False), ('hallo-budapest_belso', True)):
    for lang in ('hu', 'en', 'de', 'fr'):
        patch(os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html'), lang, belso)
