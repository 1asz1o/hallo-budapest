// 259 – részletes tanulmány: Kik maradtak a csúcson? 1936–1950 (magyar, A4)
const fs = require('fs');
const D = JSON.parse(fs.readFileSync('/home/claude/k259/k259_8_essze_adat.json', 'utf8'));
const V = JSON.parse(fs.readFileSync('/home/claude/k259/k259_9_fuggetlen.json', 'utf8'));
const { Document, Packer, Paragraph, TextRun, HeadingLevel, ImageRun, Table, TableRow, TableCell, WidthType,
        AlignmentType, BorderStyle, ShadingType, LevelFormat, Footer, PageNumber, ExternalHyperlink } = require('docx');
const F = 'Calibri';
const hu = (x, d = 1) => (typeof x === 'number' ? x.toFixed(d).replace('.', ',').replace('-', '−') : x);
const ezer = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');
const P = (t, o = {}) => new Paragraph({ spacing: { after: 120, line: 276 }, alignment: o.just === false ? undefined : AlignmentType.JUSTIFIED, ...o.p,
  children: (Array.isArray(t) ? t : [t]).map(x => typeof x === 'string' ? new TextRun({ text: x, font: F, size: 22 }) : x) });
const B = s => new TextRun({ text: s, bold: true, font: F, size: 22 });
const I = s => new TextRun({ text: s, italics: true, font: F, size: 22 });
const H1 = s => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: s })] });
const H2 = s => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: s })] });
const LI = (t, lvl = 0) => new Paragraph({ numbering: { reference: 'pont', level: lvl }, spacing: { after: 80, line: 276 },
  children: (Array.isArray(t) ? t : [t]).map(x => typeof x === 'string' ? new TextRun({ text: x, font: F, size: 22 }) : x) });
const NL = (t, inst = 1) => new Paragraph({ numbering: { reference: 'szam', level: 0, instance: inst }, spacing: { after: 80, line: 276 },
  children: (Array.isArray(t) ? t : [t]).map(x => typeof x === 'string' ? new TextRun({ text: x, font: F, size: 22 }) : x) });
const CAP = s => new Paragraph({ spacing: { before: 60, after: 200 }, alignment: AlignmentType.JUSTIFIED, children: [new TextRun({ text: s, font: F, size: 19, color: '444444' })] });
const IMG = (file, w, h) => { const cw = 450; return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
  children: [new ImageRun({ type: 'png', data: fs.readFileSync(file), transformation: { width: cw, height: Math.round(cw * h / w) },
    altText: { title: file.split('/').pop(), description: file.split('/').pop(), name: file.split('/').pop() } })] }); };
const bord = { style: BorderStyle.SINGLE, size: 4, color: 'BBBBBB' };
function TBL(head, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const cell = (t, i, h) => new TableCell({ width: { size: widths[i], type: WidthType.DXA }, borders: { top: bord, bottom: bord, left: bord, right: bord },
    shading: h ? { type: ShadingType.CLEAR, fill: 'EDEDED', color: 'auto' } : undefined, margins: { top: 40, bottom: 40, left: 80, right: 80 },
    children: [new Paragraph({ alignment: i === 0 ? AlignmentType.LEFT : AlignmentType.RIGHT, children: [new TextRun({ text: String(t), font: F, size: 18, bold: !!h })] })] });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: head.map((t, i) => cell(t, i, true)) }), ...rows.map(r => new TableRow({ children: r.map((t, i) => cell(t, i, false)) }))] });
}
const TCAP = s => new Paragraph({ spacing: { before: 200, after: 80 }, keepNext: true, children: [new TextRun({ text: s, font: F, size: 20, bold: true })] });
const LINK = (t, u) => new ExternalHyperlink({ link: u, children: [new TextRun({ text: t, style: 'Hyperlink', font: F, size: 20 })] });
const SRC = (parts) => new Paragraph({ spacing: { after: 80 }, indent: { left: 360, hanging: 360 },
  children: parts.map(x => typeof x === 'string' ? new TextRun({ text: x, font: F, size: 20 }) : x) });

// ---------------- 259: adatok ----------------
const J = D.jelen, AR = D.arany, M = D.merce, BO = D.bontas, MO = D.modell, KV = D.kovetes, PO = D.pontossag, KO = D.kohorsz, EM = D.em_elso_probalkozas;
const EVK = ['1945', '1947', '1948', '1949', '1950'];
const EVN = { '1945': '1945. okt.', '1947': '1947. jan.', '1948': '1948. márc.', '1949': '1949. dec.', '1950': '1950. dec.' };
const pc = (x, d = 1) => hu(100 * x, d);
const pci = a => `${pc(a[0])} (${pc(a[1])}–${pc(a[2])})`;
const rci = a => `${hu(a[0], 2)} (${hu(a[1], 2)}–${hu(a[2], 2)})`;
const jci = (g, y) => { const v = J[g][y]; return `${pc(v[3])} (${pc(Math.max(v[4], 0))}–${pc(v[5])})`; };
const CS = { elit: 'elit (bármely csoport)', tulajdonos: 'háztulajdonos', nagy_tulajdonos: 'ebből nagy háztulajdonos', cegjegyzo: 'cégjegyző (1935–1944)',
  cegjegyzo_tobb: 'ebből több cégnél', jelentos: 'rangot jelző foglalkozás vagy több szám', dr: 'dr. címmel (összevetésként)' };
const korr = (t, h) => (t - h) / (1 - h);

const children = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: 'Kik maradtak a csúcson? 1936–1950' })] }),
  new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: 'Az 1936-os budapesti telefon-előfizetők és elitjük a háború utáni telefonkönyvekben', font: F, size: 26, italics: true })] }),
  new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: 'Ferenczi László · Halló, Budapest! – háttértanulmány · 2026. december', font: F, size: 20, color: '555555' })] }),

  H1('1. A kérdés és röviden az eredmény'),
  P('A kérdés: a városi elit tagjai közül kik maradtak meg a rendszerváltások – 1945, 1948, 1949 – után is, és hol szakadt meg a folytonosság: mely foglalkozásoknál, városrészekben és években. 1945 után a projekt forrásai közül csak a telefonkönyvek folytatódnak, ezért a kérdést így tettük fel: az 1936-os telefonkönyv személyes előfizetői közül, akik közt háztulajdonosok, cégjegyzők és rangot viselők is vannak, kik szerepelnek még a háború utáni kötetekben, és hogyan aránylanak ebben az elit csoportjai a többi előfizetőhöz.'),
  P([B('Röviden: '), 'a telefonkönyv nagyon kevés embert visz át a háborún, és ezen belül az elit előnye kicsi, és időben fogy:']),
  LI([B('Kevesen maradtak. '), `Az 1936-os előfizetők ${pc(J.mind['1947'][3])}%-a szerepel az 1947. januári, ${pc(J.mind['1950'][3])}%-a az 1950. decemberi kötetben (a hamis találatok levonása után). A háború előtt, 1929 és 1936 között, hét év alatt ${pc(M.mind[3])}% maradt meg ugyanezzel az eljárással.`]),
  LI([B('Az elit eleinte gyakrabban maradt meg. '), `Az elit tagjai 1947-ben ${hu(AR.elit['1947'][0], 1)}-szer, 1950-ben ${hu(AR.elit['1950'][0], 1)}-szer gyakrabban szerepelnek, mint a többi előfizető. A háború előtti mérce (1929→1936) ${hu(M.elit[6], 2)}.`]),
  LI([B('A cégjegyzők és a rangot viselők előnye 1948 és 1950 között fogyott. '), `A cégjegyzőké ${hu(AR.cegjegyzo['1947'][0], 1)}-ről ${hu(AR.cegjegyzo['1950'][0], 1)}-re (1949 decemberében ${hu(AR.cegjegyzo['1949'][0], 2)}), a rangot jelző foglalkozásúaké ${hu(AR.jelentos['1947'][0], 1)}-ről ${hu(AR.jelentos['1950'][0], 1)}-re csökkent. A már 1930–1936 között is jegyző kisebb körnél a csökkenés nem látszik.`]),
  LI([B('A háztulajdon nem segített. '), `A háztulajdonosok aránya ${hu(AR.tulajdonos['1947'][0], 2)}–${hu(AR.tulajdonos['1950'][0], 2)}, a nagy háztulajdonosoké minden kötetben 1 alatt van (${hu(AR.nagy_tulajdonos['1949'][0], 2)}–${hu(AR.nagy_tulajdonos['1945'][0], 2)}), bár a kis létszám miatt bizonytalan.`]),
  LI([B('Az orvosok, mérnökök és jogászok maradtak meg leginkább. '), `1950-ben az egészségügyi előfizetők ${pc(BO['agazat|Egészségügy|1950'][2], 0)}%-a, a mérnöki szolgáltatásban dolgozók ${pc(BO['agazat|Mérnöki, műszaki és üzleti szolgáltatás|1950'][2], 0)}%-a, a jogiak ${pc(BO['agazat|Jog, közigazgatás, hatóság|1950'][2], 0)}%-a szerepel; a „dr.” címet viselők aránya a többiekhez ${hu(AR.dr['1950'][0], 2)}.`]),
  LI([B('Az okot a forrás nem mutatja meg. '), 'A halál, az üldöztetés, az emigráció, a költözés és a telefon elvesztése egyformán eltűnésként jelenik meg. Származásra és vallásra nem következtettünk, ezért az 1944–45-ös veszteségek nem választhatók külön.']),

  H1('2. Források'),
  P([B('Telefonkönyvek. '), `A budapesti betűrendes névsorok (Hungaricana, Fővárosi Szabó Ervin Könyvtár) közül az 1929. májusi (mérce), az 1936. májusi (kiinduló év) és a háború utániak: az 1945-ös kötetek (április, július, az októberi alapkötet és pótfüzete), az 1947. januári, az 1948. márciusi, az 1949. decemberi és az 1950. decemberi. Az 1946-ból csak egy januári pótfüzet van, ez csak az új vagy változott előfizetőket közli, ezért kimaradt. A kötetek a projekt saját OCR-feldolgozásából származnak; a keresés a célkötetben a főtételekre és a szám nélküli sorokra is kiterjed (1945: ${ezer(KV['1936_1945'].celsorok)}, 1947: ${ezer(KV['1936_1947'].celsorok)}, 1948: ${ezer(KV['1936_1948'].celsorok)}, 1949: ${ezer(KV['1936_1949'].celsorok)}, 1950: ${ezer(KV['1936_1950'].celsorok)} sor).`]),
  P([B('Háztulajdonosi jegyzékek. '), `Az 1933-as és az 1942-es ingatlancímtár (a ház bérjövedelmével) és az 1938-as háztulajdonosi címtár (bérjövedelem nélkül). A nagy háztulajdonos meghatározásához a bérjövedelem szerinti legfelső ötödöt használtuk (1933: ${ezer(KO.top33_n)}, 1942: ${ezer(KO.top42_n)} ház).`]),
  P([B('Közjegyzői okiratok. '), 'A budapesti közjegyzői cégjegyzési okiratok résztvevői 1920 és 1944 között. Itt a cégjegyzőket használjuk: 1935–1944 a fő meghatározásban, 1930–1936 az ellenőrzésben, 1925–1929 a mércében.']),
  P([B('A korábbi személyösszevonás. '), 'A telefonkönyvek, a háztulajdonosi jegyzékek és a közjegyzői okiratok rekordjait egy korábbi lépés valószínűségi rekordkapcsolással egy személyhez kötötte (0,75-ös küszöb). Ebből tudjuk, hogy az 1936-os előfizetők közül ki háztulajdonos vagy cégjegyző. A háború utáni követéshez ezt az összevonást nem használtuk (4. pont).']),

  H1('3. A kohorsz és az elitcsoportok'),
  P(`A kiinduló kör az 1936-os telefonkönyv ${ezer(KO.kohorsz)} személyes előfizetője (cégek, intézmények és értelmezhetetlen nevek nélkül). Közülük ${ezer(J.mind['1950'][0])} köthető a teljes kötettáblához, és így követhető. Az elitet három, egymást részben átfedő csoporttal közelítettük:`),
  LI([B('Háztulajdonos: '), 'az 1933-as, 1938-as vagy 1942-es jegyzékben tulajdonos. Nagy háztulajdonos, aki a bérjövedelem szerinti legfelső ötödbe tartozó házat birtokolt (1933 vagy 1942), vagy egy jegyzékben legalább két háza volt.']),
  LI([B('Cégjegyző: '), 'a közjegyzői okiratokban 1935 és 1944 között cégjegyzőként szerepel; külön jelöltük, aki legalább két cégnél jegyzett.']),
  LI([B('Jelentős előfizető: '), `az 1936-os bejegyzés rangot jelző foglalkozást (igazgató, gyáros, nagykereskedő, bankár, földbirtokos, egyetemi tanár, főrangú cím) vagy legalább két hívószámot mutat (${ezer(KO.jelentos_cimszo)}, illetve ${ezer(KO.jelentos_tobb_szam)} fő).`]),
  P(`Összevetésként a „dr.” címet viselőket is külön csoportként néztük. A csoportok átfedése: háztulajdonos és cégjegyző ${KO.atfedes['tul&kj']}, háztulajdonos és jelentős előfizető ${KO.atfedes['tul&jel']}, cégjegyző és jelentős előfizető ${KO.atfedes['kj&jel']} fő.`),
  TCAP('1. táblázat. A csoportok mérete'),
  TBL(['csoport', '1936-os kohorsz', 'követhető'], [
    ['összes személyes előfizető', ezer(KO.kohorsz), ezer(J.mind['1950'][0])],
    [CS.elit, ezer(KO.elit), ezer(J.elit['1950'][0])],
    [CS.tulajdonos, ezer(KO.tulajdonos), ezer(J.tulajdonos['1950'][0])],
    [CS.nagy_tulajdonos, ezer(KO.nagy_tulajdonos), ezer(J.nagy_tulajdonos['1950'][0])],
    [CS.cegjegyzo, ezer(KO.cegjegyzo), ezer(J.cegjegyzo['1950'][0])],
    [CS.cegjegyzo_tobb, ezer(KO.cegjegyzo_tobb), ezer(J.cegjegyzo_tobb['1950'][0])],
    [CS.jelentos, ezer(KO.jelentos), ezer(J.jelentos['1950'][0])],
    [CS.dr, ezer(KO.dr), ezer(J.dr['1950'][0])],
    ['többi előfizető (nem elit)', ezer(KO.kohorsz - KO.elit), ezer(J.nem_elit['1950'][0])]], [4700, 2100, 2100]),

  H1('4. A követés módja'),
  P('Az első próbálkozás a korábbi személyösszevonásnál alkalmazott pontozásos rekordkapcsolás volt (Fellegi–Sunter-modell, a súlyokat évpáronként becsülve, név, cím, foglalkozás és „dr.” alapján). Ez a hosszú időközök miatt túl kevés embert talált: az 1929-es előfizetők ' + pc(EM['1929_1936']) + '%-át 1936-ban, az 1936-osok ' + pc(EM['1936_1950']) + '%-át 1950-ben. A korábbi, egyszerűbb névpárosítás ugyanerre a hét évre 42% körüli megmaradást mutatott. A tíz-tizennégy év alatt a legtöbben elköltöztek, az utcák egy részét átnevezték, és a foglalkozás sokszor hiányzik; a pontozás ezért a valódi egyezéseket is elveti. Így a projekt bevált névpárosítását alkalmaztuk, a hamis találatok becslésével:'),
  NL('Névkulcs: a név első két érdemi szava (vezetéknév és utónév), ékezet nélkül, a „dr.”, „ifj.”, „özv.” és hasonló előtagok nélkül.', 2),
  NL('Párosítás a célkötettel: először a pontos kulcs, azonos cím esetén ez elsőbbséget kap; a maradéknál közelítő egyezés az OCR-hibák miatt. Egy célsort csak egyszer lehet felhasználni.', 2),
  NL('Utónév-szűrő: a párnál az utónévnek pontosan egyeznie kell. Enélkül például „Sándor” és „Andor”, vagy egy férfi neve és a felesége „-né” alakja is párosodna.', 2),
  NL('Hamis találatok: minden személyhez kitalált párt is keresünk. A vezetéknév marad, az utónév egy véletlen másik utónév, és ez a kitalált kulcs az 1936-os kötetben nem szerepel. A kitalált párok találati aránya (h) becsli, hogy egy ilyen ritkaságú név véletlenül mennyiszer „talál”. A csoport korrigált aránya: (t − h) / (1 − h), ahol t a valódi nevek találati aránya.', 2),
  NL('Bizonytalanság: 95%-os bootstrap-intervallum (1000 újramintavétel a személyek között). A csoportok arányánál mindkét csoportot újramintavételeztük.', 2),
  NL('Mérce: ugyanez az eljárás 1929 és 1936 között. A mérce csoportjai: háztulajdonos 1926-ban vagy 1931-ben, cégjegyző 1925–1929-ben, jelentős előfizető az 1929-es bejegyzés szerint.', 2),

  H1('5. A követés pontossága'),
  TCAP('2. táblázat. Találatok, hamis találatok és korrigált arány kötetenként (az 1936-os követhető kohorsz)'),
  TBL(['kötet', 'talált (%)', 'kitalált név talált (%)', 'korrigált (%)', 'a találatok azonos címen (%)'], [
    ...EVK.map(y => [EVN[y], pc(KV['1936_' + y].talalt_u), pc(KV['1936_' + y].hamis_u), pc(J.mind[y][3]), pc(PO[y].azonos_cim)]),
    ['mérce: 1929 → 1936', pc(KV['1929_1936'].talalt_u), pc(KV['1929_1936'].hamis_u), pc(M.mind[3]), pc(PO['1929_1936'].azonos_cim)]], [2300, 1500, 1900, 1500, 1800]),
  P(`A hamis találatok aránya a kötetek méretével nő: a nagyobb 1950-es kötetben egy gyakori vezetéknév mellé nagyobb eséllyel akad azonos utónevű, de más személy. A nyers találatoknak ezért 1947-ben kb. ${pc(KV['1936_1947'].hamis_u / KV['1936_1947'].talalt_u, 0)}%-a, 1950-ben kb. ${pc(KV['1936_1950'].hamis_u / KV['1936_1950'].talalt_u, 0)}%-a lehet téves. A korrigált arány csoportszintű becslés, nem az egyes személyek azonosítása.`),
  P(`A hívószám független próbának nem használható: 1945 után a számok megváltoztak, a párok közül csak ${pc(PO['1950'].azonos_tel)}–${pc(PO['1945'].azonos_tel)}%-nál azonos (1929 és 1936 között az automata központok miatt egyiknél sem). Szemrevételeztünk 60 véletlen párt (1947 és 1950, még az utónév-szűrő előtt): nagyjából a felük biztosan ugyanaz a személy (ritka név, azonos cím vagy „dr.”), egyötödük biztosan nem (gyakori név, eltérő utónév vagy a feleség neve), a többi nem dönthető el. Ez a hamistalálat-becsléssel összhangban van; az utónév-szűrőt ezek alapján vezettük be.`),
  P([B('Független ellenőrzés. '), `A közölt számokat a személytáblából külön kóddal újraszámoltuk (${V.A_egyezik} érték, mind egyezik). A követést is megismételtük külön kóddal: saját névkulccsal, csak a vezetéknév és az utónév pontos egyezésével, a célsorok egyszeri felhasználása nélkül és más kitalált nevekkel. A személyek ${pc(V.egyezo_min, 0)}–${pc(V.egyezo_max, 0)}%-ánál ugyanazt az eredményt adja. A korrigált jelenlét 1947-ben ${pc(V.korr['1947'])}% (a fő eljárásban ${pc(J.mind['1947'][3])}%), 1950-ben ${pc(V.korr['1950'])}% (${pc(J.mind['1950'][3])}%). Az elit aránya a többiekhez 1947-ben ${hu(V.arany.elit['1947'], 2)}, 1950-ben ${hu(V.arany.elit['1950'], 2)} (${hu(AR.elit['1947'][0], 2)}, ${hu(AR.elit['1950'][0], 2)}); a cégjegyzőké ${hu(V.arany.cegjegyzo['1947'], 2)} → ${hu(V.arany.cegjegyzo['1950'], 2)}, 1949 decemberében ${hu(V.arany.cegjegyzo['1949'], 2)} (${hu(AR.cegjegyzo['1947'][0], 2)} → ${hu(AR.cegjegyzo['1950'][0], 2)}; ${hu(AR.cegjegyzo['1949'][0], 2)}); a rangot jelző foglalkozásúaké ${hu(V.arany.jelentos['1947'], 2)} → ${hu(V.arany.jelentos['1950'], 2)} (${hu(AR.jelentos['1947'][0], 2)} → ${hu(AR.jelentos['1950'][0], 2)}); az 1930–1936 közötti cégjegyzőké ${hu(V.arany.cegjegyzo_korai['1947'], 2)} → ${hu(V.arany.cegjegyzo_korai['1950'], 2)} (${hu(AR.cegjegyzo_korai['1947'][0], 2)} → ${hu(AR.cegjegyzo_korai['1950'][0], 2)}). Az irány tehát ugyanaz; az értékek a párosítás módjától néhány századnyit, a kis csoportokban többet is eltérhetnek.`]),

  H1('6. Eredmények'),
  H2('6.1. Hányan szerepelnek a háború utáni kötetekben?'),
  TCAP('3. táblázat. Az 1936-os előfizetők jelenléte a háború utáni kötetekben (korrigált %, 95%-os intervallum)'),
  TBL(['kötet', 'összes', 'elit', 'többi előfizető'], EVK.map(y => [EVN[y], jci('mind', y), jci('elit', y), jci('nem_elit', y)]), [2000, 2300, 2300, 2300]),
  P(`A jelenlét 1945 októberében a legalacsonyabb (${pc(J.mind['1945'][3])}%), mert az első háború utáni kötet kicsi és hiányos. 1947 és 1950 között a kötetek egyre nagyobbak, ezért a jelenlét is nő. A kötetek eltérő mérete miatt az évek közötti abszolút szintek nem hasonlíthatók össze közvetlenül; a csoportok egymáshoz mért aránya (6.2) erre kevésbé érzékeny.`),
  H2('6.2. Az elit csoportjai a többi előfizetőhöz mérve'),
  IMG('/root/claude-science-work/claude-042486f3/results/259_abra1_elit_megmaradas_hu.png', 1303, 1659),
  CAP('1. ábra. (a) Az 1936-os előfizetők hány százaléka szerepel a háború utáni kötetekben, elit és többi előfizető, a hamis találatok levonásával (95%-os intervallum). (b) Az egyes csoportok aránya a többi előfizetőhöz; az üres jelek a háború előtti mércét (1929→1936) mutatják. Szaggatott vonal: államosítás 1948 márciusában és 1949 decemberében.'),
  TCAP('4. táblázat. A csoportok jelenléte a többi előfizetőhöz mérve (arány, 95%-os intervallum; mérce: 1929→1936)'),
  TBL(['csoport', ...EVK.map(y => EVN[y]), 'mérce'],
    ['elit', 'tulajdonos', 'nagy_tulajdonos', 'cegjegyzo', 'cegjegyzo_tobb', 'jelentos', 'dr'].map(g => [CS[g], ...EVK.map(y => `${hu(AR[g][y][0], 2)} (${hu(AR[g][y][1], 2)}–${hu(AR[g][y][2], 2)})`), M[g] ? hu(M[g][6], 2) : '–']),
    [2100, 1150, 1150, 1150, 1150, 1150, 1050]),
  P(`Az elit egészének előnye 1945 és 1947 között a legnagyobb (${hu(AR.elit['1945'][0], 2)}, ${hu(AR.elit['1947'][0], 2)}), 1948 márciusától fokozatosan csökken, és 1950 decemberére (${hu(AR.elit['1950'][0], 2)}) megközelíti a háború előtti szintet (${hu(M.elit[6], 2)}). A háború utáni első években tehát az elit tagjai a többieknél gyakrabban szerepeltek a telefonkönyvben; ez az előny az államosítások éveiben fogyott el.`),
  P(`A legerősebb változás a cégjegyzőknél és a rangot jelző foglalkozásúaknál látszik. A cégjegyzők aránya 1947-ben ${hu(AR.cegjegyzo['1947'][0], 2)}, 1948 márciusában ${hu(AR.cegjegyzo['1948'][0], 2)}, 1949 decemberében ${hu(AR.cegjegyzo['1949'][0], 2)}; a több cégnél jegyzőké ${hu(AR.cegjegyzo_tobb['1947'][0], 1)}-ről ${hu(AR.cegjegyzo_tobb['1950'][0], 1)}-re esik, ez a ${ezer(J.cegjegyzo_tobb['1950'][0])} fős csoport azonban bizonytalan: a független ellenőrzésben 1950-ben ${hu(V.arany.cegjegyzo_tobb['1950'], 1)} (5. pont). A kötetek időpontja itt fontos: az 1948. márciusi kötet még az 1948. március 26-i államosítás előtti állapotot, az 1949. decemberi kötet az 1949. decemberi rendelet előttit mutatja. A cégjegyzők előnye tehát a két kötet között, az első államosítási hullám idején csökkent a legjobban. A rangot jelző foglalkozásúak előnye folyamatosan fogyott (${hu(AR.jelentos['1947'][0], 2)} → ${hu(AR.jelentos['1950'][0], 2)}).`),
  P(`A háztulajdonosok aránya végig 1,1–1,2 körül van, az intervallum többnyire az 1-et is tartalmazza. A nagy háztulajdonosok minden kötetben a többi előfizető alatt maradnak; 1949 decemberében ${hu(AR.nagy_tulajdonos['1949'][0], 2)} (${hu(AR.nagy_tulajdonos['1949'][1], 2)}–${hu(AR.nagy_tulajdonos['1949'][2], 2)}). A háztulajdon tehát nem segítette a telefonkönyvben maradást. A „dr.” címet viselők előnye ezzel szemben 1950-re ${hu(AR.dr['1950'][0], 2)}, a mércénél (${hu(M.dr[6], 2)}) is nagyobb.`),
  H2('6.3. Ellenőrzés: korai elitmeghatározással'),
  P('A háztulajdon (1938, 1942) és a cégjegyzés (1937–1944) egy része az 1936 utáni évekből származik, így feltételezi, hogy az illető ekkor még élt és tevékeny volt. Ez a többi előfizetőhöz képest felfelé torzíthat. Ezért újraszámoltuk csak 1936 előtti adatokkal is: háztulajdonos az 1933-as jegyzékben, cégjegyző 1930–1936 között.'),
  TCAP('5. táblázat. Arány a többi előfizetőhöz, korai meghatározással'),
  TBL(['csoport', 'n', ...EVK.map(y => EVN[y])],
    [['elit (korai)', 'elit_korai'], ['háztulajdonos 1933', 'tulajdonos33'], ['cégjegyző 1930–1936', 'cegjegyzo_korai']].map(([n, g]) => [n, ezer(J[g]['1950'][0]), ...EVK.map(y => `${hu(AR[g][y][0], 2)} (${hu(AR[g][y][1], 2)}–${hu(AR[g][y][2], 2)})`)]),
    [2000, 700, 1260, 1260, 1260, 1260, 1260]),
  P(`Az elit egészére ugyanaz a kép adódik (${hu(AR.elit_korai['1947'][0], 2)} → ${hu(AR.elit_korai['1950'][0], 2)}). Az 1933-as háztulajdonosok a többiekkel azonos arányban maradtak meg (0,9–1,06). A korábbi cégjegyzők kisebb köre (${ezer(J.cegjegyzo_korai['1950'][0])} fő) viszont 1950-ig megtartotta az előnyét (${hu(AR.cegjegyzo_korai['1950'][0], 2)}). A cégjegyzők 1948–1950-es visszaesése tehát főként azokat érinti, akik 1937 és 1944 között kezdtek jegyezni. Ennek okára az adatok alapján nem következtetünk.`),
  H2('6.4. Ágazat és kerület szerint'),
  IMG('/root/claude-science-work/claude-042486f3/results/259_abra2_agazat_kerulet_hu.png', 1303, 1863),
  CAP('2. ábra. Az 1936-os előfizetők hány százaléka szerepel az 1950. decemberi kötetben, az 1936-os ágazat (a) és kerület (b) szerint; legalább 50 fős csoportok, zárójelben a létszám (95%-os intervallum). Szaggatott vonal: a teljes kohorsz.'),
  TCAP('6. táblázat. Jelenlét ágazatonként (korrigált %, legalább 50 fős ágazatok, az 1950-es érték szerint rendezve)'),
  TBL(['ágazat (1936)', 'n', 'ebből elit', '1947. jan.', '1950. dec.'],
    Object.keys(BO).filter(k => k.startsWith('agazat|') && k.endsWith('|1950')).map(k => k.split('|')[1]).sort((a, b) => BO['agazat|' + b + '|1950'][2] - BO['agazat|' + a + '|1950'][2])
      .map(a => { const x = BO['agazat|' + a + '|1947'], z = BO['agazat|' + a + '|1950']; return [a, ezer(z[0]), ezer(z[1]), pci([x[2], Math.max(x[3], 0), x[4]]), pci([z[2], Math.max(z[3], 0), z[4]])]; }),
    [3700, 800, 1000, 1700, 1700]),
  P(`A nagy létszámú ágazatok közül az egészségügy, a mérnöki és üzleti szolgáltatás és a jog maradt meg a legjobban; a közlekedés (${pc(BO['agazat|Közlekedés, jármű, szállítás|1950'][2])}%), a mezőgazdaság és energia, a vendéglátás és az élelmiszer-ágazat a legkevésbé. A közlekedésben 1947 és 1950 között csökkent is a jelenlét (${pc(BO['agazat|Közlekedés, jármű, szállítás|1947'][2])}% → ${pc(BO['agazat|Közlekedés, jármű, szállítás|1950'][2])}%). A kis ágazatok (bőr- és cipőipar, elektromos ipar) értékei bizonytalanok.`),
  TCAP('7. táblázat. Jelenlét az 1936-os lakcím kerülete szerint (korrigált %)'),
  TBL(['kerület (1936)', 'n', 'ebből elit', '1947. jan.', '1950. dec.'],
    Object.keys(BO).filter(k => k.startsWith('ker|') && k.endsWith('|1950')).map(k => k.split('|')[1]).sort((a, b) => BO['ker|' + b + '|1950'][2] - BO['ker|' + a + '|1950'][2])
      .map(a => { const x = BO['ker|' + a + '|1947'], z = BO['ker|' + a + '|1950']; return [a + '.', ezer(z[0]), ezer(z[1]), pci([x[2], Math.max(x[3], 0), x[4]]), pci([z[2], Math.max(z[3], 0), z[4]])]; }),
    [2400, 1100, 1300, 2050, 2050]),
  P(`Kerület szerint kisebbek a különbségek. 1947 januárjában a budai I. és II. kerület 1936-os előfizetői szerepeltek a legritkábban (${pc(BO['ker|I|1947'][2])}%, ${pc(BO['ker|II|1947'][2])}%), a pesti VII. kerületéi a leggyakrabban (${pc(BO['ker|VII|1947'][2])}%). 1950-re a budai kerületek felzárkóztak, a sorrend élén továbbra is a belső pesti kerületek (VII., VI., V.) állnak.`),
  H2('6.5. Modell: a csoporthatás ágazat, kerület és névgyakoriság mellett'),
  P('A csoportok különbsége részben az összetételükből adódhat (az elitben több az orvos és a jogász, és többen laknak a belső kerületekben). Ezért logisztikus modellt is becsültünk: a jelenlét az 1947-es, illetve az 1950-es kötetben a csoportjelzők, az ágazat, a kerület, valamint két, a hamis találat valószínűségét jelző változó (a kitalált név találata és a vezetéknév gyakorisága) függvényében.'),
  TCAP('8. táblázat. Esélyhányadosok (95%-os intervallum), n = ' + ezer(MO['1950'].n)),
  TBL(['változó', '1947. jan.', '1950. dec.'], [
    ['háztulajdonos', rci([MO['1947'].tulajdonos.OR, MO['1947'].tulajdonos.lo, MO['1947'].tulajdonos.hi]), rci([MO['1950'].tulajdonos.OR, MO['1950'].tulajdonos.lo, MO['1950'].tulajdonos.hi])],
    ['cégjegyző', rci([MO['1947'].cegjegyzo.OR, MO['1947'].cegjegyzo.lo, MO['1947'].cegjegyzo.hi]), rci([MO['1950'].cegjegyzo.OR, MO['1950'].cegjegyzo.lo, MO['1950'].cegjegyzo.hi])],
    ['jelentős előfizető', rci([MO['1947'].jelentos.OR, MO['1947'].jelentos.lo, MO['1947'].jelentos.hi]), rci([MO['1950'].jelentos.OR, MO['1950'].jelentos.lo, MO['1950'].jelentos.hi])],
    ['dr. címmel', rci([MO['1947'].dr.OR, MO['1947'].dr.lo, MO['1947'].dr.hi]), rci([MO['1950'].dr.OR, MO['1950'].dr.lo, MO['1950'].dr.hi])],
    ['kitalált név talált', rci([MO['1947'].f1947.OR, MO['1947'].f1947.lo, MO['1947'].f1947.hi]), rci([MO['1950'].f1950.OR, MO['1950'].f1950.lo, MO['1950'].f1950.hi])],
    ['vezetéknév gyakorisága (log)', rci([MO['1947'].log_vnev.OR, MO['1947'].log_vnev.lo, MO['1947'].log_vnev.hi]), rci([MO['1950'].log_vnev.OR, MO['1950'].log_vnev.lo, MO['1950'].log_vnev.hi])]], [3600, 2600, 2600]),
  P(`Ágazat és kerület mellett is a cégjegyzők esélye a legnagyobb (1947: ${hu(MO['1947'].cegjegyzo.OR, 2)}, 1950: ${hu(MO['1950'].cegjegyzo.OR, 2)}). A rangot jelző foglalkozásúak előnye 1950-re eltűnik (${hu(MO['1950'].jelentos.OR, 2)}, az intervallum tartalmazza az 1-et), a „dr.” címet viselőké nő (${hu(MO['1947'].dr.OR, 2)} → ${hu(MO['1950'].dr.OR, 2)}). A háztulajdonosoké egyik évben sem tér el biztosan az 1-től. A névgyakoriság erős hatása mutatja, hogy a hamis találatokat valóban figyelembe kell venni. A modellben ezeket a találatokat nem vontuk le, ezért az esélyhányadosok a csoportok közötti különbség irányát és relatív nagyságát jelzik.`),

  H1('7. Történeti háttér'),
  P('Ez a rész a szakirodalomból foglalja össze, mi történt a két időpont között. Az egyes személyekre ebből nem következtetünk.'),
  LI([B('1944–45. '), 'Az ostrom, az üldöztetés és a deportálás a főváros lakosságát súlyosan érintette. Stark Tamás szerint 1941-ben mintegy 240 ezer budapesti lakos tartozott a zsidótörvények hatálya alá, 1945 tavaszán pedig a budapesti zsidóság száma alig lehetett több 120 ezernél. Az 1936-os előfizetők közt az üldözöttek arányát a telefonkönyv nem mutatja, és mi sem becsültük.']),
  LI([B('Emigráció. '), 'A háború végétől 1953-ig Magyarországról 100–110 ezer ember vándorolt el (Puskás Julianna becslése, Szászi Ferenc idézésében).']),
  LI([B('1946: B-lista. '), 'A közigazgatás létszámcsökkentésében 1946 májusa és októbere között mintegy 62 ezer közalkalmazott veszítette el az állását.']),
  LI([B('1947: a nemesi címek eltörlése. '), 'Az 1947. évi IV. törvénycikk megszüntette a főnemesi és nemesi rangokat; a „báró”, „gróf” megjelölés ezért a későbbi kötetekből eleve hiányzik.']),
  LI([B('1947–1949: államosítás. '), 'Az 1947. évi XXX. törvénycikk államosította a nagybankokat; Képes György szerint ezeken keresztül 1948 elejére több mint 300 ipari és kereskedelmi vállalat került részben vagy egészben állami tulajdonba. A minisztertanács 1948. március 25-i döntése alapján másnap a 100 főnél több munkást foglalkoztató ipari vállalatokat államosították: Képes szerint mintegy 600, november végéig 780 céget; Mihályi Péter szerint 594 ipari és építőipari cég, kb. 160 ezer munkahely, a gyáripar 87%-a. Az 1949. decemberi 20. számú törvényerejű rendelet a 10 főnél több alkalmazottat foglalkoztató vállalatokra terjedt ki (kb. 2 600 cég). Mihályi szerint hét-nyolc év alatt teljes elitváltás történt.']),
  LI([B('Lakásügy. '), 'A 6.000/1948. számú kormányrendelet véglegesítette a hatósági lakáselosztást és a társbérletet, ami a lakcímek folytonosságát is megtörte.']),
  LI([B('1951: kitelepítés. '), 'A budapesti kitelepítések 1951-ben a két háború közötti elit tagjait sújtották (Palasik 2015); ez már kívül esik a vizsgált időszakon.']),

  H1('8. Korlátok'),
  LI('A jelenlét azt jelenti, hogy a személy saját nevén telefont tartott Budapesten. A halált, az üldöztetést, az emigrációt, a költözést, a névváltozást és a telefon elvesztését a forrás nem választja el.'),
  LI('A kiinduló kör csak az 1936-os telefon-előfizetőket tartalmazza, nem a teljes budapesti elitet; aki 1936-ban nem volt előfizető, nem követhető.'),
  LI(`A követés zajos: 1947 és 1950 között a nyers találatok ${pc(KV['1936_1947'].hamis_u / KV['1936_1947'].talalt_u, 0)}–${pc(KV['1936_1950'].hamis_u / KV['1936_1950'].talalt_u, 0)}%-a lehet téves. A korrigált arányok csoportszintű becslések; a hamistalálat-becslés maga is bizonytalan.`),
  LI('A háború utáni kötetek mérete erősen eltér (1945 kicsi, 1950 nagy), ezért az évek közötti abszolút szintek nem összevethetők; a csoportok aránya kevésbé érzékeny erre.'),
  LI('Az elitcsoportok a korábbi személyösszevonásra épülnek; ennek hibái (kimaradó vagy tévesen összevont személyek) a csoportokba is átkerülnek.'),
  LI('A fő meghatározás az 1936 utáni háztulajdont és cégjegyzést is felhasználja; a korai meghatározással végzett ellenőrzés (6.3) az elit egészére ugyanazt adja, a cégjegyzőknél azonban eltér.'),
  LI('Származásra és vallásra nem következtettünk, ezért az 1944–45-ös veszteségek nem választhatók külön a többi eltűnési októl.'),

  H1('9. Források és irodalom'),
  SRC(['Budapesti telefonkönyvek 1906–1950. Hungaricana, Fővárosi Szabó Ervin Könyvtár. ', LINK('library.hungaricana.hu', 'https://library.hungaricana.hu/en/collection/fszek_budapesti_telefonkonyvek')]),
  SRC(['Budapesti ingatlanok címtára, 1933 és 1942; budapesti háztulajdonosok címtára, 1938 (FSZEK Budapest-gyűjtemény); budapesti közjegyzői okiratok 1920–1944 (projekt-feldolgozás).']),
  SRC(['Képes György: Részvénytársaságok az 1950-es években. In: ünnepi kötet Horváth Attila tiszteletére, 343–351. ', LINK('openaccess.ludovika.hu', 'https://openaccess.ludovika.hu/nke/catalog/download/182/1436/3482?inline=1')]),
  SRC(['Mihályi Péter: Rendszerváltás és elitcsere 1945 után (70 éve történt a magyarországi gyáripar államosítása). MTA KRTK KTI Műhelytanulmányok, MT-DP 2018/13. ', LINK('kti.krtk.hu', 'https://kti.krtk.hu/wp-content/uploads/2018/08/MTDP1813.pdf')]),
  SRC(['Szászi Ferenc: Adatok a magyar kivándorlás történetéhez, 1945–1989. Történelmi Szemle 35 (1993) 3–4, 313–338. ', LINK('tti.abtk.hu', 'https://tti.abtk.hu/images/kiadvanyok/folyoiratok/tsz/tsz1993_3-4/szaszi.pdf')]),
  SRC(['Stark Tamás: A magyar zsidóság vándormozgalma a vészkorszak után. ', LINK('kisebbsegkutato.tk.hu', 'https://kisebbsegkutato.tk.hu/uploads/files/olvasoszoba/migraciokot/A_magyar_zsidosag_vandormozgalma_a_veszkorszak_utan.pdf')]),
  SRC(['Magyar Nemzeti Múzeum, Történeti kiállításvezető (angol nyelvű), 111. o. (a B-listáról). Hungaricana. ', LINK('library.hungaricana.hu', 'https://library.hungaricana.hu/en/view/ORSZ_NEMZ_TortKiallVezet_4_20_sz_angol/?pg=111')]),
  SRC(['Novák Attila: „...új tartózkodásihelye ugyancsak kényszertartózkodásihelynek tekintendő” – Benedict Jenő kitelepítése 1951 nyarán. Betekintő 15 (2021) 4, 97–107 (a 6.000/1948. sz. kormányrendeletről). ', LINK('betekinto.hu', 'https://www.betekinto.hu/sites/default/files/betekinto-szamok/2021_04_novak.pdf')]),
  SRC(['Palasik Mária: A budapesti kitelepítések politikai háttere és levezénylése, 1951–1953. Századok 149 (2015) 6. ', LINK('real-j.mtak.hu', 'https://real-j.mtak.hu/6281/31/2015-6.pdf')]),

  H1('10. Adatok és közzététel'),
  P('A honlapon és ebben a tanulmányban csak legalább öt főből álló összesítések szerepelnek, személynév nélkül. A személyenkénti követési tábla és a feldolgozó kód a kutatási adatbázisban marad.'),
  new Paragraph({ spacing: { before: 240 }, children: [new TextRun({ text: '© Ferenczi László, CC BY 4.0 · Ústav pro archeologii, Filozofická fakulta, Univerzita Karlova · PRIMUS/24/SSH/012 · Laszlo.Ferenczi@ff.cuni.cz · ORCID 0009-0000-0341-1997', font: F, size: 18, color: '555555' })] }),
];

const doc = new Document({
  creator: 'Ferenczi László', title: 'Kik maradtak a csúcson? 1936–1950', language: 'hu-HU',
  styles: {
    default: { document: { run: { font: F, size: 22 } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal', run: { font: F, size: 40, bold: true }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: F, size: 30, bold: true, color: '1F3864' }, paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: F, size: 25, bold: true, color: '1F3864' }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 1 } }] },
  numbering: { config: [
    { reference: 'pont', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] },
    { reference: 'szam', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 300 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1300, left: 1300, right: 1300 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: F, size: 18, color: '777777' })] })] }) },
    children }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('ok', b.length); });
