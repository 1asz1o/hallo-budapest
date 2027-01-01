# N033z – a honlap szövegeinek frissítése az N033 újraszámolás után (4 nyelv), az élő 1796744578-4086 változat oldalain.
# Számcserék nyelvfüggetlen horgonyokkal: a horgony után, ablakon belül, sorrendben cseréli a számokat, a nyelv saját számírásával
# (ezres tagoló és tizedesjel az eredeti tokenből). Minden cserét ellenőriz (pontosan a várt helyen). Szövegcserék nyelvenként.
import re, sys, json
SRC='/home/claude/N033/elo_1796744578/'; DST=sys.argv[1] if len(sys.argv)>1 else '/home/claude/N033/honlap/'
L={'hu':'index.html','en':'en/index.html','de':'de/index.html','fr':'fr/index.html'}
DEFSEP={'hu':' ','en':',','de':'.','fr':' '}
NAPLO=[]
def tok(old):
    d=old.replace('−','').replace('-','')
    if ',' in d or '.' in d and len(d.split('.')[-1])!=3:
        a,b=re.split(r'[.,]',d); return re.escape(a)+r'[.,]'+re.escape(b)
    g=d.replace(' ','').replace(' ','')
    if len(g)>3: return g[:-3]+r'[   .,]?'+g[-3:]
    return g
def fmt(new,orig,lang):
    if ',' in new:            # tizedes
        return new.replace(',', '.' if '.' in orig else ',')
    g=new.replace(' ','')
    if len(g)>3:
        m=re.search(r'\d([   .,])\d{3}$',orig); sep=m.group(1) if m else DEFSEP[lang]
        return g[:-3]+sep+g[-3:]
    return g
def blokk(s,lang,horgony,parok,ablak=600,nev='',opt=False):
    m=re.search(horgony,s)
    if not m and opt: NAPLO.append((lang,nev,'(nincs ilyen mondat ezen a nyelven)','')); return s
    if not m: raise SystemExit(f'{lang} {nev}: nincs horgony {horgony!r}')
    pos=m.start()
    for old,new in parok:
        r=re.compile(r'(?<!\d[   .,])(?<![\d.,])'+tok(old)+r'(?!\d)')
        mm=r.search(s,pos,pos+ablak)
        if not mm: raise SystemExit(f'{lang} {nev}: {old!r} nincs meg a horgony után')
        uj=fmt(new,mm.group(0),lang)
        NAPLO.append((lang,nev,mm.group(0),uj)); s=s[:mm.start()]+uj+s[mm.end():]; pos=mm.start()+len(uj)
    return s
def mind(s,lang,old,new,vart=None,nev=''):
    r=re.compile(r'(?<!\d[   .,])(?<![\d.,])'+tok(old)+r'(?!\d)')
    ms=list(r.finditer(s))
    if vart is not None and len(ms)!=vart: raise SystemExit(f'{lang} {nev}: {old!r} {len(ms)} előfordulás, várt {vart}')
    for mm in reversed(ms):
        uj=fmt(new,mm.group(0),lang); NAPLO.append((lang,nev,mm.group(0),uj)); s=s[:mm.start()]+uj+s[mm.end():]
    return s
def csere(s,lang,a,b,nev=''):
    if s.count(a)!=1: raise SystemExit(f'{lang} {nev}: {s.count(a)} előfordulás: {a[:80]!r}')
    NAPLO.append((lang,nev,a[:60],b[:60])); return s.replace(a,b)
T={  # nyelvenkénti szövegcserék
'98':{'hu':('1926-ban és 1931-ben 98%-ban 200 m-en belül','1926-ban 97, 1931-ben 96%-ban 200 m-en belül'),
      'en':('in 98% of cases in 1926 and 1931','in 97% of cases in 1926 and 96% in 1931'),
      'de':('1926 und 1931 in 98 % der Fälle','1926 in 97 %, 1931 in 96 % der Fälle'),
      'fr':('dans 98 % des cas en 1926 et 1931','dans 97 % des cas en 1926 et 96 % en 1931')},
'bfl':{'hu':('(1906, 1917, 1929, 1947 – mindig az ügy évéhez legközelebbi kötettel) tettük térképre.','(mind a tíz kötettel, 1906–1950, mindig az ügy évéhez legközelebbi kötettel; 2026 decembere óta az ellenőrzött telefonkönyvi helyekkel, a korábbi címtári hely csak kiegészítő) tettük térképre.'),
       'en':('(1906, 1917, 1929, 1947 – always the volume closest to the year of the case).','(all ten volumes, 1906–1950, always the volume closest to the year of the case; since December 2026 with the validated phonebook locations, the earlier gazetteer location only as a supplement).'),
       'de':('(1906, 1917, 1929, 1947 – jeweils der dem Jahr des Verfahrens nächste Band).','(alle zehn Bände, 1906–1950, jeweils der dem Jahr des Verfahrens nächste Band; seit Dezember 2026 mit den geprüften Telefonbuch-Orten, der frühere Verzeichnisort nur ergänzend).'),
       'fr':('(1906, 1917, 1929, 1947 – toujours le volume le plus proche de l’année de l’affaire).','(les dix volumes, 1906–1950, toujours le volume le plus proche de l’année de l’affaire ; depuis décembre 2026 avec les emplacements vérifiés des annuaires, l’ancien emplacement du répertoire seulement en complément).')},
'elv':{'hu':('Ugyanez az elv vonatkozik a többi forrásra is; a Bűnös város fül (eddig négy kötet) és az 1921-es cégmutató átállása folyamatban van.','Ugyanez az elv vonatkozik a többi forrásra is: a Bűnös város fül lakcímei mind a tíz telefonkönyvvel, az 1921-es Cégmutató címei elsőként az 1917-es kötettel kerülnek térképre.'),
       'en':('The same principle applies to the other sources; the switch of the Guilty City tab (so far four volumes) and of the 1921 company directory is under way.','The same principle applies to the other sources: the addresses of the Guilty City tab are mapped with all ten phonebooks, those of the 1921 Cégmutató first with the 1917 volume.'),
       'de':('Derselbe Grundsatz gilt für die übrigen Quellen; die Umstellung des Reiters „Sündige Stadt“ (bisher vier Bände) und des Firmenverzeichnisses 1921 ist im Gange.','Derselbe Grundsatz gilt für die übrigen Quellen: Die Adressen des Reiters „Sündige Stadt“ werden mit allen zehn Telefonbüchern verortet, die des Cégmutató 1921 zuerst mit dem Band 1917.'),
       'fr':('Le même principe vaut pour les autres sources ; le passage de l’onglet « Ville coupable » (jusqu’ici quatre volumes) et du répertoire des entreprises de 1921 est en cours.','Le même principe vaut pour les autres sources : les adresses de l’onglet « Ville coupable » sont localisées avec les dix annuaires, celles du Cégmutató de 1921 d’abord avec le volume de 1917.')},
'kolt':{'hu':('a költözők pedig ugyanannyian kerültek drágább, mint olcsóbb házba (39–39%).','a költözők pedig nagyjából ugyanannyian kerültek drágább, mint olcsóbb házba (38, illetve 40%).'),
        'en':('movers went to more and to less expensive houses in equal numbers (39% each).','movers went to more and to less expensive houses in about equal numbers (38% and 40%).'),
        'de':('Umziehende kamen gleich oft in teurere wie in billigere Häuser (je 39 %).','Umziehende kamen etwa gleich oft in teurere wie in billigere Häuser (38 % bzw. 40 %).'),
        'fr':('ceux qui ont déménagé sont allés autant vers des immeubles plus chers que moins chers (39 % chacun).','ceux qui ont déménagé sont allés à peu près autant vers des immeubles plus chers que moins chers (38 % et 40 %).')},
}
UJ_LI={
'hu':'<li>Helyellenőrzés (2026. december): a fenti áthelyezéseket és új pontokat egyenként ellenőriztük – a pont a nyomtatott kerületben (ugyanazon kötet környező tételei szerint) és a nyomtatott utcán vagy annak igazolt mai nevén (60 m-en belül) legyen; ami nem ment át, a korábbi helyén maradt, ill. nem kapott pontot (a kontrollként vizsgált, el nem mozdult pontok 93–98%-a átmegy). Ezután 2 092 olyan I–XIV. kerületi pont került elő, amely 1950 előtt még nem budapesti településre (pl. Újpest, Kispest, Csepel, Budafok) vagy a városon kívülre esett, mert ott azonos nevű utca van: 911 a legközelebbi telefonkönyv vagy a régi városi címpont szerint a helyére került, 1 181 lekerült a térképről, mert megbízható helye nem állapítható meg. Minden ebből levezetett réteget újraszámoltunk: időrétegek, ipartopográfia, cégek, utcajelleg, ház- és tulajdonosjegyzékek, céghálók, lakók és házak, Bűnös város, 1921-es Cégmutató. Az 1929-es övezettípusok rögzített referenciaprofilok: a Ward-klaszterezés a javított helyeken újrafuttatva a cellák csak mintegy negyedét sorolná azonos típusba, ezért a típusokat nem klaszterezzük újra, a cellák a legközelebbi típusközépponthoz kerülnek.</li>\n  ',
'en':'<li>Location check (December 2026): the moves and new points above were checked one by one – a point must lie in the printed district (according to the surrounding entries of the same volume) and on the printed street or its verified present-day name (within 60 m); points that failed stayed at their earlier location or received no point (93–98% of unmoved points examined as a control pass). Afterwards 2,092 points with a district I–XIV address were found in places that were not yet part of Budapest before 1950 (e.g. Újpest, Kispest, Csepel, Budafok) or outside the city, because a street of the same name exists there: 911 were placed correctly by the nearest phonebook or the old-city address point, 1,181 were removed from the map because no reliable location can be established. All layers derived from them were recomputed: time layers, industrial topography, companies, street character, house and owner directories, company networks, residents and houses, Guilty City, the 1921 Cégmutató. The 1929 zone types are fixed reference profiles: re-running the Ward clustering on the corrected locations would assign only about a quarter of the cells to the same type, so the types are not re-clustered; cells are assigned to the nearest type centroid.</li>\n  ',
'de':'<li>Ortsprüfung (Dezember 2026): Die obigen Verschiebungen und neuen Punkte wurden einzeln geprüft – ein Punkt muss im gedruckten Bezirk (nach den umgebenden Einträgen desselben Bandes) und an der gedruckten Straße oder deren belegtem heutigem Namen (innerhalb 60 m) liegen; was nicht bestand, blieb an seinem früheren Ort bzw. erhielt keinen Punkt (93–98 % der als Kontrolle geprüften, nicht verschobenen Punkte bestehen). Danach fanden sich 2.092 Punkte mit Adresse im I.–XIV. Bezirk an Orten, die vor 1950 noch nicht zu Budapest gehörten (z. B. Újpest, Kispest, Csepel, Budafok), oder außerhalb der Stadt, weil es dort eine gleichnamige Straße gibt: 911 wurden nach dem nächsten Telefonbuch oder dem Adresspunkt der alten Stadt richtig verortet, 1.181 wurden von der Karte genommen, weil sich kein verlässlicher Ort bestimmen lässt. Alle daraus abgeleiteten Schichten wurden neu berechnet: Zeitschichten, Industrietopographie, Firmen, Straßencharakter, Häuser- und Eigentümerverzeichnisse, Firmennetze, Bewohner und Häuser, Sündige Stadt, Cégmutató 1921. Die Zonentypen von 1929 sind feste Referenzprofile: Eine Wiederholung der Ward-Clusterung auf den korrigierten Orten würde nur etwa ein Viertel der Zellen demselben Typ zuordnen; die Typen werden daher nicht neu geclustert, die Zellen kommen zum nächsten Typschwerpunkt.</li>\n  ',
'fr':'<li>Contrôle des emplacements (décembre 2026) : les déplacements et nouveaux points ci-dessus ont été vérifiés un à un – un point doit se trouver dans l’arrondissement imprimé (d’après les entrées voisines du même volume) et sur la rue imprimée ou son nom actuel attesté (à moins de 60 m) ; ceux qui échouent restent à leur emplacement antérieur ou ne reçoivent pas de point (93–98 % des points non déplacés examinés comme contrôle réussissent). Ensuite, 2 092 points d’adresse des arrondissements I–XIV ont été trouvés dans des localités qui n’appartenaient pas encore à Budapest avant 1950 (p. ex. Újpest, Kispest, Csepel, Budafok) ou hors de la ville, parce qu’une rue du même nom y existe : 911 ont été replacés d’après l’annuaire le plus proche ou le point d’adresse de l’ancienne ville, 1 181 ont été retirés de la carte, faute d’emplacement fiable. Toutes les couches qui en dérivent ont été recalculées : couches temporelles, topographie industrielle, entreprises, caractère des rues, répertoires des maisons et des propriétaires, réseaux d’entreprises, habitants et immeubles, Ville coupable, Cégmutató de 1921. Les types de zones de 1929 sont des profils de référence fixes : relancer la classification de Ward sur les emplacements corrigés n’attribuerait le même type qu’à environ un quart des cellules ; les types ne sont donc pas reclassés, les cellules sont rattachées au centroïde de type le plus proche.</li>\n  '}
import os
for lang,f in L.items():
    s=open(SRC+f,encoding='utf-8').read()
    s=blokk(s,lang,r'(Helyjavítás és névpótlás|Location correction and name recovery|Ortskorrektur und Namensergänzung|Correction des emplacements)',[('7 337','5 409'),('10 673','6 605'),('2 960','2 928')],1500,'N031 Módszer')
    # új Módszer-pont a Helyjavítás pont után
    a=re.search(r'(Helyjavítás és névpótlás|Location correction and name recovery|Ortskorrektur und Namensergänzung|Correction des emplacements)',s).start()
    e=s.index('</li>',a)+len('</li>'); s=s[:e]+'\n  '+UJ_LI[lang].rstrip()+s[e:]; NAPLO.append((lang,'új Módszer-pont','',UJ_LI[lang][:50]))
    s=blokk(s,lang,r'1926\s?:\s?146',[('146','148'),('2 061','2 015'),('1 220','1 173'),('96','66'),('1 693','1 521'),('844','739')],400,'utcanév-javítás')
    for x in re.finditer(r'1926\s?:\s?96,',s): pass
    while re.search(r'1926\s?:\s?96,',s):
        s=blokk(s,lang,r'1926\s?:\s?96,',[('96','66'),('1 693','1 521'),('844','739')],200,'utcanév-javítás (a)')
    a,b=T['98'][lang]; s=csere(s,lang,a,b,'98%')
    a,b=T['bfl'][lang]; s=csere(s,lang,a,b,'BFL forrás')
    a,b=T['elv'][lang]; s=csere(s,lang,a,b,'elv más források')
    a,b=T['kolt'][lang]; s=csere(s,lang,a,b,'költözők')
    s=blokk(s,lang,r'1926\s?:\s?10[ ., ]?318',[('10 318','10 314'),('25 000','24 879'),('24 290','24 086'),('12 627','12 515')],300,'házszintű térképen most',opt=True)
    s=blokk(s,lang,r'30[ ., ]?418 \(\+8[ ., ]?963',[('25 000','24 879')],200,'1931 táblázat',opt=True)
    s=blokk(s,lang,r'(sarokház-hivatkozás; ebből|corner-house references;|Eckhaus-Verweise;|renvois de maisons d’angle ;)',[('25 000','24 879')],120,'1931 forrásleírás',opt=True)
    s=blokk(s,lang,r'(kapcsolva 1933-hoz; térképen|linked to 1933;|mit 1933 verknüpft;|reliées à 1933 ;)',[('25 000','24 879')],160,'1931 forrásleírás 2',opt=True)
    s=mind(s,lang,'10 318','10 314',nev='1926 térképen')
    s=mind(s,lang,'24 290','24 086',nev='1933 házszámra')
    s=mind(s,lang,'27 039','26 959',nev='1933 térképen')
    s=mind(s,lang,'12 627','12 515',nev='1942 térképen')
    s=mind(s,lang,'2 723','2 642',nev='1942 nem megerősíthető')
    s=blokk(s,lang,r'13[ ., ]?574',[('13 574','13 499'),('226','227')],300,'tördeltség n')
    s=blokk(s,lang,r'r ≈ −0[.,]33',[('0,33','0,32'),('0,36','0,35')],60,'tördeltség r')
    s=blokk(s,lang,r'12[ ., ]?700',[('12 700','10 200')],40,'tördeltség medián')
    s=blokk(s,lang,r'1[ ., ]?877',[('1 877','1 873'),('905','907'),('934','928')],400,'1942 korszerűsítés')
    s=blokk(s,lang,r'41\s?%\s?\(VIII',[('41','40')],10,'1942 kerületi sáv')
    s=blokk(s,lang,r'(?<![\d.,])269[\s,]',[('269','265'),('255','255'),('244','234')],300,'1942 típusváltás')
    s=blokk(s,lang,r'1[ ., ]?864',[('1 864','1 810'),('209','199'),('102','101')],200,'H003 házbirtokos cégek')
    s=blokk(s,lang,r'1[.,]5 km \(',[('1,5','1,6'),('2,0','2,0'),('34','33'),('19','18')],200,'H003 cégjegyző–cég')
    s=blokk(s,lang,r'1[.,]2 km \(',[('1,2','0,9'),('3,5','3,5'),('45','51')],200,'H003 cég–ház')
    s=blokk(s,lang,r'3[.,]3 km vs',[('3,3','3,4')],20,'H003 saját ház')
    s=blokk(s,lang,r'1[.,]7 km vs',[('1,7','1,6'),('1,8','1,7'),('46','45'),('30','31'),('25','26')],160,'H003 cégpárok')
    s=blokk(s,lang,r'30\s?%\s?(helyi|local|lokal)',[('30','31'),('25','26'),('41','44'),('46','49'),('28','24'),('29','26'),('45','51'),('8','9'),('25','25'),('35','34'),('30','24'),('57','57')],420,'H003 rétegek')
    s=mind(s,lang,'567','548',vart=3,nev='H003 lokalizált cég')
    s=blokk(s,lang,r'ρ = 0[.,]84',[('0,84','0,82')],20,'N005 ρ')
    os.makedirs(os.path.dirname(DST+f) or DST,exist_ok=True); open(DST+f,'w',encoding='utf-8').write(s)
json.dump(NAPLO,open('/home/claude/N033/N033z_csere_naplo.json','w'),ensure_ascii=False,indent=0)
import collections; print(collections.Counter(l for l,*_ in NAPLO)); print(len(NAPLO),'csere')
