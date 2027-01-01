# Halló, Budapest! – fejlesztési és feldolgozási folyamat

*A repó kísérő dokumentuma: hogyan készült az adatbázis és a honlap, milyen döntések és szabályok alapján, milyen szoftverekkel. A munkamenetek szó szerinti szövege nem része a repónak.*

Szerző és felelős: Ferenczi László (Univerzita Karlova, Filozofická fakulta, Ústav pro archeologii; ORCID 0009-0000-0341-1997). Támogatás: PRIMUS/24/SSH/012.
Időszak: 2026. november 16. – · Változatok: 1.0.0 (2026. november 20., csak GitHub), 2.0.0 (2027. január 1.).

---

## 1. Munkamódszer és a mesterséges intelligencia szerepe

A feldolgozás MI-asszisztenssel (Anthropic Claude, claude.ai, Claude Opus modellcsalád) folytatott iteratív munkával készült.

**A szerző** határozta meg:
- a kutatási kérdéseket és a felhasznált forrásokat;
- a feldolgozási sorrendet;
- az elfogadási küszöböket és az adatvédelmi szabályokat;
- a honlap szerkezetét;
- minden közzétételi döntést.

**Az asszisztens:**
- megírta és futtatta a feldolgozó kódot (Python, JavaScript);
- látásmodellként javította a gyenge OCR-tételeket a lapképek alapján (1929-es kötet, 010–030);
- javaslatokat tett módszerekre, és ellenőrző méréseket végzett;
- szövegtervezeteket írt a honlaphoz, és elkészítette az EN/FR/DE fordítást.

Minden lépés kimenetét a szerző ellenőrizte vagy mintavétellel értékelte. A hibás eredményeket visszajelzés alapján javította.

**A honlapon** (csak a claude.ai-változatban) egy beépített, opcionális „MI alapú adatértelmezés” modul is működik (Claude). Ez a látogató kérdésére a lap saját adataiból fogalmaz meg értelmezést; az adatbázist nem módosítja.

**A dokumentálás rendje a munka során:**
- Minden lépés sorszámot kapott (001, 002, …).
- A kódfájlok és a kimenetek ugyanezt a sorszámot viselik (pl. `102_utcanev_javitas.py`).
- A részletes munkanapló a szerzőnél van; ez a dokumentum annak tartalmi kivonata.

---

## 2. Szoftveres háttér

### Feldolgozás (Linux-munkakörnyezet, Python 3.13)

| Eszköz | Verzió | Felhasználás |
|---|---|---|
| Tesseract OCR (`hun` modell) + pytesseract | 5.3.4 / 0.3.13 | szövegfelismerés, hasáb- és sorpozíciókkal |
| OpenCV (cv2) | 5.0 | lapképek előkészítése, hasábvágás, vonaldetektálás |
| pdfplumber, Pillow | 0.11 / 12.3 | PDF-ből lapkép és szövegréteg kinyerése, kivágás |
| Claude (látásmodell) | – | gyenge OCR-tételek javítása lapkép alapján (1929) |
| RapidFuzz | 3.14 | szöveghasonlóság, utcanév- és névillesztés (Levenshtein) |
| SymSpellPy | – | javítási jelöltek keresése (107) |
| Hunspell + hu_HU szótár (LibreOffice) | 1.7.2 | magyar helyesírás-ellenőrzés (107) |
| Tesseract magyar szólista | – | kiegészítő lexikon (107) |
| NumPy, pandas, SciPy | 2.5 / 3.0 / 1.18 | táblakezelés, statisztika |
| scikit-learn | 1.9 | hierarchikus klaszterezés (dendrogramok) |
| NetworkX | 3.7 | cég- és családi hálózatok |
| Shapely, pyproj, GeoPandas | 2.2 / 3.8 / 1.2 | geometria, vetületek (EOV, EPSG:23700), rácsok |
| Matplotlib | 3.11 | statikus ábrák |
| Playwright (Chromium) | – | a honlap automatikus megjelenítési és konzolhiba-ellenőrzése |
| QGIS (a szerző gépén) | – | térképi ellenőrzés, adatmozgatás |

### Honlap

| Eszköz | Verzió | Felhasználás |
|---|---|---|
| MapLibre GL JS | 4.7.1 (BSD-3) | webes térkép |
| Egyetlen önálló HTML-fájl + JSON-adatok | – | build-lépés és szerveroldal nélkül |
| claude.ai artifact-futtatókörnyezet | – | a honlap fő változata; `db` (mentett panelszövegek, javítási napló, jóváhagyott javítások), `user`, `downloads`, `sample` képességek |
| GitHub + GitHub Pages | – | nyilvános tükörváltozat (2.0.0-tól); a claude.ai-adatbázis helyett a mentett panelszövegek és a jóváhagyott javítások csak olvasható másolata (`data/db_panelszoveg.json`, `data/db_jovahagyott.json`); javaslat e-mailben vagy GitHub-issue-val |

### Térképi és helynévi adatok

- **OpenStreetMap:** budapesti címpontok és utcák (ODbL).
- **Budapest Időgép:** utcanév-konkordancia.
- **GISta Hungarorum / MTA 1870–1910:** közigazgatási poligonok.
- **Történeti alaptérképek:** a Források fülön felsorolt intézményektől.

### Források

Lásd a honlap Források fülét. Kötetenként ott szerepel az eredeti cím és az elérhetőség (Hungaricana, FSZEK BEA).

---

## 3. Feldolgozási lánc

1. **Letöltés és leltár** (001; 062–071; 076): kötet-PDF-ek az FSZEK BEA-ból és a Hungaricanáról, forrásleltár.
2. **OCR** (002–009; 077): Tesseract, hasábonként és pozícióval; a késői köteteknél automatikus hasábfelismerés.
3. **Tételbontás** (003–015; 066; 074; 077):
   - behúzás és hívószám alapján;
   - a szabálykészlet v4–v4.5-ig fejlődött: folytatósorok, rövid számok, átvezetések.
4. **Látásmodell-javítás** (010–030): a gyenge tételek lapkép alapján javítva, adagonként.
5. **Összevonás, alaptábla** (013; 031): egyetlen tételtábla kötetenként, stabil tételazonosítóval (`ÉV-LAP-HASÁB-SOR`).
6. **Geokódolás** (034–035; 049; 068; 075):
   - OSM-illesztés házszámra, ennek hiányában utcára;
   - utcanév-konkordancia a mai nevekhez (Időgép és kézi kiegészítés);
   - a pontosság szintje tételenként rögzítve.
7. **Ágazati besorolás** (037; 069; 092):
   - 1929: a szaknévsor rovatai és a betűrendes rész összekötése;
   - a többi kötetben foglalkozásnév-alapú besorolás.
8. **Kiegészítő források** (044–056): 1933-as ingatlan-címtár, közjegyzői okiratok (cégjegyzők); hálózatok, kisvállalkozások.
9. **Idősíkok és változások** (062–077; 083–084; 097; 100): kötetek összekötése név alapján, lakó- és cégfolytonosság, bérszint-tördeltség, egységes EOV-rács (50/100/200/500 m).
10. **Kerülethatárok évenként** (093).
11. **Utcanév-javítás topográfiai összevetéssel** (102–103; 106; 110):
    - az OCR-hibás utcanév javítása, ha a pont a vele egybeeső mai utcára esik;
    - a rossz helyre geokódolt tételek áthelyezése;
    - kézi javítótábla (`102_kezi_javitasok.csv`);
    - az egy vonalba eső azonos nevű szegmensek összevonása;
    - csere a teljes szövegben, egész szavas illesztéssel, a kerületjelek megtartásával.
12. **Utcaszintű elemzés** (104–105): ipari összetétel utcánként; csomósodás, vegyesség, negyedesedés (permutációs teszt), Hellinger-változás.
13. **Nyelvi ellenőrzés** (107/112): a név- és foglalkozásmezők köznévi szavai, Hunspell + kötetszókincs alapján.
    - Javítás csak egyértelmű esetben; korabeli írásmódot nem modernizál.
    - A bizonytalan szavak „gyanús” jelölést kapnak.
14. **Honlap és fordítás** (038–039; 060–061; 108):
    - a honlap építése;
    - kulcsolt fordítószótárak (`i18n/en|fr|de.json`) és generátor (`fordit.py`).

**Futtatási sorrend az utcanév- vagy szövegjavítás után:**
`109 → 102 → 103 → 076` (a rácsokkal: `CELLA=50|100|200|500`) `→ 106 → 107 → 108 → 104 → 105 → i18n/fordit.py en|fr|de`.

- **109** – átnevezett utcák pótlása adatvezérelt konkordanciával (azonos előfizető, azonos házszám egy másik kötetben).
- **108** – a nem 1929-es kötetek tételeinek hozzárendelése az utcavonalakhoz (utcára kattintás minden idősíkban).
- **038b** – az övezettípus-dendrogram újrarajzolása spektrális színkulccsal.

Minden futtatás a mentett geokódolt alapállapotból indul, így a javítások nem halmozódnak.

---

## 4. Rögzített szabályok és szerzői döntések

### Adatvédelem és közzététel
- Személynév a céghálókban csak akkor jelenik meg, ha a cégjegyző név és cím alapján, legalább 0,95 bizonyossággal azonosítható a nyilvános 1929-es telefonkönyvben. Ilyenkor is a telefonkönyvi névalakkal.
- A levéltári forrásokból származó személyekhez lakóhely nem jelenik meg.
- Bűnözéstörténeti réteg csak összesítve.
- Eltávolítási kérés a GitHub-oldalon (Issues) nyújtható be.
- Az ingatlan-címtári kivágásokon a tulajdonosok és más személyek neve takarva van.
- Névből származásra vagy vallásra nem következtetünk.
- Belső munkaszámok (lépések sorszámai) a honlap szövegeiben, ábráin és PDF-jeiben nem szerepelnek.
- A honlap 2.0.0-tól nyilvános (claude.ai és GitHub Pages).

### Források és hozzáférés
- Csak nyilvánosan elérhető digitalizált köteteket használ; a kiadókat/őrzőket nem kerestük meg.
- A Budapest Főváros Levéltárát (BFL) egyelőre nem kerestük meg.
- CAPTCHA-t nem kerülünk meg.

### Javítások
- **OCR-hibák utcanevekben:** a mai utcával való topográfiai egybeesés alapján javítva.
  - A korabeli helyesírású alakok (Benczur, Szondy) a mai alakra egységesülnek.
  - Az OCR-hiba nélküli, korabeli valódi neveket meg kell tartani. Ellenőrzésre jelölve: Kazár → Lázár, László → Ulászló.
- **Közösségi javítás:**
  - Minden tételhez javaslat küldhető, GitHub-fiókkal vagy anélkül: a claude.ai-változatban a honlap javítási naplójába, a GitHub Pages-változatban e-mailben vagy GitHub-issue-val.
  - A javaslatok naplóba kerülnek; minden hónap elején, ha legalább 20 összegyűlt, csomagban kerülnek a szerző elé.
  - Csak a jóváhagyott javítás kerül az adatba; az eredeti OCR-alak megmarad.

### Honlap
- Név: „Halló, Budapest!”.
- Menüpontok (2.0.0): Térkép és kereső; Technikatörténet; Háztulajdon; Változások (1926 → 1942); Ipartopográfia; Változások (bármely két év); Cégállomány; Változások (cégek); Céghálók; Vádlottak térképe; Válságjelenségek; Alaptérképek; Feldolgozott források és irodalom; Módszer és licenc.
- Négy nyelv: HU (mester), EN, FR, DE. A korabeli kötetcímek és tulajdonnevek nem fordítódnak.
- Egységes, választható rács (50/100/200/500 m) minden cellás nézetben, „Rácsháló” néven.
- Licenc: a saját feldolgozások CC BY 4.0 (© Ferenczi László). A forrásdokumentumok jogai a forrásintézményeknél maradnak.
- Szövegszabály: pontatlan, rövidítő kifejezés (pl. „lényegében”) nem szerepel; a mért dolgot pontosan megnevezzük; előbb a köznapi leírás, utána zárójelben a szakszó.

### Repó
- A munkamenetek szó szerinti szövege nem kerül a repóba.
- A commitok nem tartalmaznak MI-társszerző-sort. Az MI-használatot ez a dokumentum és a honlap Módszer fülének nyilatkozata rögzíti.

---

## 5. Döntési napló (kivonat)

| Szakasz | Lépések | Fő döntések |
|---|---|---|
| Forrásgyűjtés, OCR-próbák | 001–009 | hagyományos OCR előbb, látásmodell utána; időrendi feldolgozás; 1929 a pilotkötet |
| Tételbontás és látásmodell-javítás | 010–031 | tételbontási szabályok v4–v4.5; 15 javítási adag; alaptábla |
| Geokódolás, besorolás, honlapváz | 032–041 | OSM-illesztés; szaknévsor-alapú ágazatok; „Éjszakai város”; dendrogramok |
| Szerzői adatok, kiegészítő források | 042–059 | szerző, ORCID; ingatlan-címtár 1933; cégjegyzők; hálózatok |
| MI-értelmezés, idősíkok | 060–077 | beépített értelmező modul; 1906, 1917, 1936, 1948–1950 kötetek idősíkként |
| Tematikus fülek bővítése | 078–092 | Céghálók dátumozás; Technikatörténet; folytonosság; bérszint-tördeltség; jelmagyarázatok |
| Térbeli finomítás | 093–101 | valódi kerülethatárok; további források; egységes rács; panelkezelés |
| Utcanév-javítás, utcaszintű elemzés | 102–107 | topográfiai javítás; szegmens-összevonás; utcajelleg; „Rácsháló” |
| Nyelvi változatok | 108–109 | EN/FR/DE teljes honlap |
| Adatminőség, közösségi javítás | 110–116 | maradék utcanévhibák; eredeti kötetcímek; nyelvi ellenőrzés; havi, jóváhagyás alapú javítás |
| Repó előkészítése | 117–118 | munkanapló nélkül, MI-társszerző-sor nélkül; ez a dokumentum |
| Zenodo-csomag, válságkutatás | 130; 178; V001–V015 | Zenodo-csomag előkészítése; telefon-megmaradás 1929–1936; cégek kivonulása 1931–1933; kontroll- és kerületi összevetés; Budapest–Prága összevetés; társtulajdon és helyben lakás |
| Szaknévsorok, újabb kötetek | 182–197 | szaknévsorok 1917, 1936, 1941, 1947, 1948–1949; cégek idősora; telefonkönyvek 1945–1947 |
| Városszerkezet | 200–202 | városszerkezeti összevetés; két ábrázolás, sűrűségalapú csoportosítás (DBSCAN) |
| Hibaellenőrzés | H001–H010 | cégnév-konkordancia; hálózat újraépítése; 1931-es tulajdonostípus; többszörös kapcsolatok (1942); megmaradás 1949–1950; összeolvadt tételek újrabontása |
| Bűnügyi adatsor (BFL) | B001–B020 | próba és teljes adatbázis; „Bűnös város” réteg; vádlottak a telefonkönyvben; vádlotttársak és házak; család, szerep, munkahely; cégelit a bíróság előtt; politikai ügyek és foglalkozás; kerületi arányok népszámlálási kerettel (1928–1949) |
| Hálózatkutatás, utcanevek | N001–N033 | módszerek; hálózatok időben; távolsági állítások ellenőrzése; közjegyzői háló 1920–1944; ágazati együtt-település; közös hívószám és utódlás; egységes entitásgráf; utcaátnevezések, házjegyzék-konkordancia; házkapcsolás, helyrajzi számos kapcsolás, geokód-javítás; utcanévírás egységesítése; újraszámolás ellenőrzött helyekkel |
| Játékosítás, fotók | G001–G032 | játékosítási koncepció; Fortepan-fotók és telefonkönyvi tételek kapcsolása |
| Honlap: szövegek és új témák | 240–260 | panelszöveg-hibalista; nyári és téli lakcímek (a tervezett menüpont törölve); szaknévsor-újrakapcsolás; „Életképek”; szerkeszthető panelszakaszok; közös tulajdon, családi hálók; bérjövedelem-rangsor 1933–1942; elitfolytonosság 1936–1950 |
| Honlap: fülek értelmezése | 261–279 | Fortepan; Háztulajdon és Változások fülek; forró pontok; kapcsolatképződés, rétegek, közvetítők; helyi összefüggés, városrészek rangja; Válságjelenségek fül; fülátrendezés; rangvesztés; lift-mutató gyakorisági aránnyal |
| Honlap: ipar és céghálók, élesítés | 280–289 | az ipar fülek egységes szerkezete és ábrái; céghálók próbái; közvetítők személyenként (a szerző elvetette azt a korábbi szabályt, hogy a közjegyzői tételes adatok csak összesítve jelenhetnek meg); GitHub Pages-változat; Zenodo 2.0.0 |
