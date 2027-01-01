// 257 – részletes esszé: Házak a bérjövedelem-rangsorban 1933 és 1942 között (magyar, A4)
const fs = require('fs');
const D = JSON.parse(fs.readFileSync('/home/claude/k257/k257_7_abra_adat.json', 'utf8'));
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

const L = D.lift, A = D.atlag, S = D.lepcsok, T = D.teljes_panel.tagok, K = D.kerulet_arany, PN = D.panel;
const ci3 = a => `${hu(a[0], 2)} (${hu(a[1], 2)}–${hu(a[2], 2)})`;
const ci2 = a => `${hu(a[0], 2)} (${hu(a[1], 2)} – ${hu(a[2], 2)})`;

const children = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: 'Házak a bérjövedelem-rangsorban 1933 és 1942 között' })] }),
  new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: 'Ugyanazok a házak, lakók és tulajdonosok – mi változott, és mi nem?', font: F, size: 26, italics: true })] }),
  new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: 'Ferenczi László · Halló, Budapest! – háttértanulmány · 2026. december', font: F, size: 20, color: '555555' })] }),

  H1('1. A kérdés és röviden az eredmény'),
  P('Egy korábbi elemzésünk (Hálózatkutatás fül, „Ki lakott drága és olcsó házakban? 1929, 1936, 1942”) azt találta, hogy az 1936-os telefonkönyv orvosai és jogászai 1933-as bérjövedelem szerint a legdrágább házakban felülreprezentáltak, a házak 1942-es bérjövedelme szerint viszont már nem. Mivel a lakók mindkét összevetésben ugyanazok voltak, ezt a házak rangsorának változásaként értelmeztük. A kérdés az volt: miért kerültek egyes házak – köztük orvosok, ügyvédek, mérnökök házai – lejjebb az 1942-es rangsorban, és szétválasztható-e a lakbérszabályozás, a városrész változása és a – gyakran kényszerű – tulajdonosváltás hatása?'),
  P([B('Röviden: '), 'ugyanazokon a házakon vizsgálva a korábbi megfigyelés nagyrészt nem áll meg. A különbség főleg abból adódott, hogy a két régi kötetpárban más-más házak és lakók voltak összekötve. Ha ugyanazt a 8\u00a0724 házat követjük, a legfontosabb megállapítások ezek:']),
  LI([B('Az orvos- és jogászlakók túlsúlya a legdrágább ötödben megmarad. '), `Az egészségügyi foglalkozásúaké ${hu(L.azonos_1933.eg[0], 2)} és ${hu(L.azonos_1942.eg[0], 2)}, a jogiaké ${hu(L.azonos_1933.jog[0], 2)} és ${hu(L.azonos_1942.jog[0], 2)} az 1933-as, illetve az 1942-es rangsor szerint (1 = átlag).`]),
  LI([B('Az orvos-, ügyvéd- és mérnöklakós házak nem csúsztak érdemben jobban, mint a többiek. '), `Az ügyvédlakós házak átlagosan ${hu(-A.lako_ugyved[0])} percentilisponttal kerültek lejjebb, a többi ismert lakójú ház ${hu(-A.lako_tobbi[0])} ponttal. Ez a különbség eltűnik, ha figyelembe vesszük, hogy az ügyvédlakós házak háromnegyede 1933-ban a legfelső ötödbe tartozott, ahonnan csak lefelé lehet elmozdulni.`]),
  LI([B('A tulajdonosváltás nem jár együtt rangvesztéssel'), ' – sem a családon belüli, sem a más családhoz kerülés, sem az 1938 előtti vagy utáni váltás.']),
  LI([B('A rangot elsősorban az 1933 utáni átépítés vagy bővítés emelte'), ` (ezt az 1942-es kötet új adómentessége jelzi: +${hu(T['uj_mentes[T.True]'][0])} pont), valamint a modern felszereltség (lift: +${hu(T['lift[T.True]'][0])}, melegvíz: +${hu(T['melegviz[T.True]'][0])} pont).`]),
  LI([B('A bérjövedelem mediánja Pesten 5–11%-kal csökkent, Budán nem változott. '), 'A környék a házak közötti különbségeknek mégis csak kis részét magyarázza.']),
  LI([B('A lakbérszabályozás az adatban közvetlenül nem mérhető. '), 'A korabeli rendelet az 1939. szeptember 1-jei lakbérszintet rögzítette, az 1940 után épült házak kivételével. Ez 1939-től a régi házak egymáshoz viszonyított sorrendjét lényegében befagyaszthatta.']),

  H1('2. Források'),
  H2('2.1. Háztulajdonosi címtárak'),
  P([B('Budapesti ingatlanok címtára, 1933. '), `Utcánként és házszámonként közli a tulajdonost, a tulajdonos lakcímét, a telekkönyvi betétet, a helyrajzi számot, a telek területét és a ház évi bérjövedelmét pengőben, külön adóköteles és adómentes rovatban. A feldolgozott állományban ${ezer(28632)} ingatlantétel van; ebből ${ezer(22287)} háznál van bérjövedelem.`]),
  P([B('Budapesti ingatlanok címtára, 1942 (I–X. kerület). '), `A polgármester 1942. évi határozata alapján, az adószámviteli osztályok, kataszteri hivatalok és a telekkönyv adataiból készült. Az 1933-as kötet mezőin túl közli az adómentesség lejáratát és időtartamát, az állandó adómentességet, valamint a központi fűtést, a melegvizet és a liftet. A feldolgozott állományban ${ezer(18348)} ingatlantétel van, ebből ${ezer(12759)} háznál van bérjövedelem. Mindkét kötet a Fővárosi Szabó Ervin Könyvtár Budapest-gyűjteményéből (BEA) származik.`]),
  P([B('Budapesti háztulajdonosok címtára, 1938. '), 'Tulajdonosi névsor a ház és a tulajdonos lakóhelyének kerületével, házcím és bérjövedelem nélkül. Itt csak arra használjuk, hogy egy tulajdonosváltás 1938 előtt vagy után történt-e.']),
  H2('2.2. Telefonkönyvek'),
  P('A budapesti telefonkönyvek (Hungaricana) 1929-es és 1936-os kötetéből származnak a lakók és a tulajdonosok foglalkozásai. Az előfizetői tétel a nevet, sokszor a foglalkozást vagy cégjelleget, a címet és a hívószámot tartalmazza. Lakónak a ház címén szereplő magánszemély előfizetőt tekintjük. A szervezeti előfizetőket (irodák, üzletek, intézmények) kihagyjuk.'),
  H2('2.3. Mit jelent a bérjövedelem?'),
  P('A címtárak a ház évi nyers bérjövedelmét közlik, amely a házadó alapja. Mindkét évben az adóköteles és az adómentes bérjövedelem összegét használjuk; így járt el a korábbi elemzés is. Az adómentes rész az új vagy bővített épületek időleges adómentességéből ered. Az összegek névleges pengők; a vásárlóerő változását nem igazítjuk ki, mert a rangsor ettől független.'),

  H1('3. Az adatok összekapcsolása'),
  NL([B('Házak 1933 és 1942 között. '), `Az 1942-es tételeket elsősorban helyrajzi szám, ennek híján telekkönyvi betét és utca, illetve cím alapján kötöttük az 1933-as házakhoz. Csak a biztos kapcsolásokat használjuk: ${ezer(11633)} 1942-es tétel kapcsolódik egy-egy 1933-as házhoz, egy házhoz legfeljebb egy. Ezek közül ${ezer(PN.n)} házban van mindkét évben bérjövedelem; ez a vizsgált háztábla.`]),
  NL([B('Lakók. '), `Az 1936-os telefonkönyv tételeit cím, ennek híján koordináta alapján kötöttük az 1933-as házakhoz. A háztábla ${ezer(L.azonos_1933.n_haz)} házában ${ezer(L.azonos_1933.n_lako)} magánszemély előfizető lakott.`]),
  NL([B('Tulajdonosok. '), 'Az adatbázis egységes személyazonosítása (név és tulajdonosi lakcím alapján) a tulajdonosi rekordokat a telefonkönyvi tételekhez köti. A háztábla 987 házánál az 1933-as tulajdonos megtalálható az 1929-es vagy az 1936-os telefonkönyvben.']),
  NL([B('Tulajdonosváltás időzítése. '), 'Ahol a tulajdonos neve az 1938-as névsorban is azonosítható, a váltást 1938 előtti, 1938 utáni vagy kétszeri (előtte és utána is) váltásnak soroljuk.']),

  H1('4. A módszer lépései'),
  NL([B('Rang. '), 'A háztábla házait mindkét évben bérjövedelem szerint sorba rendezzük, és percentilis-rangot adunk nekik (0–100). Az ötödök ebből adódnak (1. = legolcsóbb, 5. = legdrágább). A rangváltozás az 1942-es és az 1933-as percentilis-rang különbsége, percentilispontban. Mivel mindkét rangot ugyanazokon a házakon számoljuk, a változás nem függ attól, hány új ház került az 1942-es kötetbe.'], 2),
  NL([B('Túlsúly. '), 'Egy foglalkozási ágazat túlsúlya a legdrágább ötödben: az ágazat aránya a legdrágább ötöd házainak lakói között, osztva az ágazat arányával az összes lakó között (1 = átlag). Az ágazat a telefonkönyvi tételből becsült „Egészségügy”, illetve „Jog, közigazgatás, hatóság”. A 95%-os intervallumot házakra vett bootstrap-újramintavétellel számoljuk (1000 ismétlés).'], 2),
  NL([B('Csoportok. '), 'Egy ház az „orvos”, „ügyvéd” vagy „mérnök” csoportba tartozik, ha legalább egy 1936-os lakójának tételében szerepel a foglalkozásszó vagy rövidítése (orvos, főorvos, fogorvos, fogász, orv.; ügyvéd, ügyv.; mérnök, mérn.). Ugyanígy soroljuk be a tulajdonosokat az 1929-es vagy 1936-os telefonkönyvi tételük alapján. Az „orvosi” melléknevet (például orvosi műszerész) kizárjuk.'], 2),
  NL([B('Tulajdonosváltás. '), 'Az 1933-as és az 1942-es első megnevezett tulajdonost vetjük össze. Azonos tulajdonos: azonos személyazonosító, legalább 85%-os névhasonlóság, vagy ugyanaz a családnév és részhalmaz-utónév, illetve kezdőbetű. Családon belüli váltás: házastárs vagy özvegy, illetve azonos családnév. Más család: eltérő családnév. Külön csoport, ahol cég vagy közület érintett. A családi kapcsolat megállapításához csak a családnevet és a rokoni jelölőket használjuk; a tulajdonos származására vagy vallására a névből nem következtetünk.'], 2),
  NL([B('Környék. '), `Egy 500 méteres négyzetrácsot (helyi síkvetület) használunk. Az a cella, amelyben legalább 5 ház van, egy környékegység; a kisebb cellák házai a kerületükbe kerülnek. Így 191 környékegység adódik.`], 2),
  NL([B('Felbontás. '), 'Lépcsőzetes lineáris regresszió (legkisebb négyzetek). A rangváltozást először csak a csoporttagság magyarázza, majd sorra hozzávesszük: az 1933-as ötödöt, a környéket (rögzített hatás), a tulajdonosváltás típusát, az adómentesség változását (1933 után kezdődött, lejárt, állandó), végül a telekméretet és az 1942-es felszereltséget (lift, központi fűtés, melegvíz). A standard hibák a környékegységre csoportosítottak. A lakócsoportokat a többi ismert lakójú házzal, a tulajdonoscsoportot a többi, telefonkönyvben megtalált tulajdonossal vetjük össze.'], 2),

  H1('5. Eredmények'),
  H2('5.1. A korábbi megfigyelés újraszámolása'),
  P(`Az 1. táblázat a legdrágább ötödbeli túlsúlyt mutatja két módon. A „régi kötetpárok” a korábbi elemzés eljárását követik: az 1936-os lakókat egyszer az 1933-as, egyszer az 1942-es házakhoz kötjük, és mindkét évben az adott kötet összes házából képezzük az ötödöket. Az 1942-es párban azonban kevesebb lakó (${ezer(L.regi_1942.n_lako)} a ${ezer(L.regi_1933.n_lako)} helyett) és más házak szerepelnek. Az „ugyanazok a házak” sorokban a háztábla házait és ugyanazokat a lakókat rangsoroljuk egyszer 1933-as, egyszer 1942-es bérjövedelem szerint.`),
  TCAP('1. táblázat. Túlsúly a legdrágább ötödben (1 = átlag; zárójelben 95%-os bootstrap-intervallum)'),
  TBL(['Összevetés', 'Egészségügy', 'Jog, közigazgatás', 'Lakó', 'Ház'], [
    ['Régi kötetpár, 1933-as házak', ci3(L.regi_1933.eg), ci3(L.regi_1933.jog), ezer(L.regi_1933.n_lako), ezer(L.regi_1933.n_haz)],
    ['Régi kötetpár, 1942-es házak', ci3(L.regi_1942.eg), ci3(L.regi_1942.jog), ezer(L.regi_1942.n_lako), ezer(L.regi_1942.n_haz)],
    ['Ugyanazok a házak, 1933-as rangsor', ci3(L.azonos_1933.eg), ci3(L.azonos_1933.jog), ezer(L.azonos_1933.n_lako), ezer(L.azonos_1933.n_haz)],
    ['Ugyanazok a házak, 1942-es rangsor', ci3(L.azonos_1942.eg), ci3(L.azonos_1942.jog), ezer(L.azonos_1942.n_lako), ezer(L.azonos_1942.n_haz)]],
    [3000, 1900, 1900, 1100, 1100]),
  P(`A régi kötetpárokkal a túlsúly valóban csökken (egészségügy ${hu(L.regi_1933.eg[0], 2)} → ${hu(L.regi_1942.eg[0], 2)}, jog ${hu(L.regi_1933.jog[0], 2)} → ${hu(L.regi_1942.jog[0], 2)}), de az intervallumok szélesek és átfednek. Ugyanazokon a házakon a csökkenés csak ${hu(L.azonos_1933.eg[0] - L.azonos_1942.eg[0], 2)}, illetve ${hu(L.azonos_1933.jog[0] - L.azonos_1942.jog[0], 2)}. A túlsúly mindkét évben megmarad: az intervallumok 1 felett vannak. A korábban közölt értékektől (1,16 → 1,02 és 1,16 → 0,97) a régi kötetpárok itteni újraszámolása kissé eltér, mert a lakók szűrése nem rekonstruálható pontosan. Az irány azonos.`, { p: { spacing: { before: 120, after: 120 } } }),
  IMG('/home/claude/k257_abrak/257_abra1_ugyanazok_a_hazak_hu.png', 1303, 1463),
  CAP('1. ábra. (a) Az egészségügyi és jogi foglalkozású 1936-os lakók túlsúlya a legdrágább ötödben, a régi kötetpárok és ugyanazok a házak szerint (95%-os bootstrap-intervallum, 1000 ismétlés). (b) Az átlagos rangváltozás 1933 és 1942 között csoportonként, percentilispontban (95%-os t-intervallum). A lakócsoportok a foglalkozásszó szerint képződnek, a „egyik sem” csoport a többi ismert lakójú ház. Forrás: Budapesti ingatlanok címtára 1933, 1942; budapesti telefonkönyvek 1929, 1936; saját feldolgozás.'),

  H2('5.2. Mennyit mozogtak az orvos-, ügyvéd- és mérnökházak?'),
  TCAP('2. táblázat. Rangváltozás és ötödök csoportonként (a háztábla házai)'),
  TBL(['Csoport', 'Ház', 'Átlagos rangváltozás (95% CI)', 'Felső ötödben 1933 → 1942', 'Lejjebb ötöddel'], [
    ['Orvos lakó', ezer(A.lako_orvos[3]), ci2(A.lako_orvos.map(v => v)), '71,8% → 69,7%', '6,2%'],
    ['Ügyvéd lakó', ezer(A.lako_ugyved[3]), ci2(A.lako_ugyved), '74,2% → 70,2%', '8,0%'],
    ['Mérnök lakó', ezer(A.lako_mernok[3]), ci2(A.lako_mernok), '–', '11,5%'],
    ['Egyik sem (ismert lakókkal)', ezer(A.lako_tobbi[3]), ci2(A.lako_tobbi), '32,4% → 32,2%', '11,6%'],
    ['Orvos, ügyvéd vagy mérnök tulajdonos', ezer(A.tul_szabad[3]), ci2(A.tul_szabad), '26,8% → 28,3%', '12,6%'],
    ['Más tulajdonos (a telefonkönyvben)', ezer(A.tul_tobbi[3]), ci2(A.tul_tobbi), '27,8% → 27,2%', '11,2%']],
    [2900, 800, 2300, 1900, 1100]),
  P('A felső ötöd 1933 → 1942 oszlopa a csoport házainak arányát mutatja a háztábla legdrágább ötödében. Az „egyik sem” sorban a három foglalkozás közül egyiket sem viselő, de ismert lakójú házak szerepelnek. A mérnöklakós házaknál a felső ötödös arányt nem számoltuk külön.', { p: { spacing: { before: 120, after: 120 } } }),
  P(`Az ügyvédlakós házak csúsztak a legtöbbet (${hu(A.lako_ugyved[0])} pont), de 1933-ban háromnegyedük a legfelső ötödben volt. A legfelső ötödből bármely ház csak lefelé mozdulhat, ezért az ilyen házak átlagos rangja mindig kissé csökken (visszaállás az átlag felé). Az orvoslakós házak a többiekkel azonosan mozogtak, a mérnöklakósaknál a kis elemszám miatt az intervallum széles. A tulajdonosként megtalált orvosok, ügyvédek és mérnökök házai nem csúsztak lejjebb.`),

  H2('5.3. A csúszás felbontása'),
  P('A 3. táblázat és a 2. ábra azt mutatja, mennyi marad a csoport és a többi ház közötti különbségből, ahogy lépésenként újabb tényezőket veszünk figyelembe.'),
  TCAP('3. táblázat. A csoport eltérése a többi háztól, percentilispont (zárójelben 95%-os intervallum)'),
  TBL(['Lépés', 'Orvos lakó', 'Ügyvéd lakó', 'Mérnök lakó', 'Bármelyik (lakó)', 'Tulajdonos'],
    S.lako_orvos.map((r, i) => [r.lepes.replace('csak csoport', 'csak a csoport'),
      ...['lako_orvos', 'lako_ugyved', 'lako_mernok', 'lako_barmelyik', 'tul_barmelyik'].map(k => `${hu(S[k][i].b, 2)} (${hu(S[k][i].ci[0], 2)}; ${hu(S[k][i].ci[1], 2)})`)]),
    [2000, 1500, 1500, 1500, 1500, 1500]),
  P(`n = ${ezer(S.lako_orvos[0].n)} ház a lakócsoportoknál, ${ezer(S.tul_barmelyik[0].n)} a tulajdonoscsoportnál. A teljes modell R² értéke ${hu(S.lako_barmelyik[5].r2, 3)}, illetve ${hu(S.tul_barmelyik[5].r2, 3)}.`, { p: { spacing: { before: 120, after: 120 } } }),
  IMG('/home/claude/k257_abrak/257_abra2_felbontas_hu.png', 1303, 1304),
  CAP('2. ábra. Az egyes csoportok eltérése a többi háztól a rangváltozásban, percentilispontban, lépésről lépésre bővülő modellekben (legkisebb négyzetek; a környékegységre csoportosított 95%-os intervallum). Forrás: mint az 1. ábrán; saját feldolgozás.'),
  P(`Az ügyvédlakós házak ${hu(S.lako_ugyved[0].b, 2)} pontos lemaradása az 1933-as ötöd figyelembevételével gyakorlatilag nullára csökken (${hu(S.lako_ugyved[1].b, 2)}). Az orvoslakós házak a kiinduló helyzetükhöz képest kissé jobban teljesítettek (+${hu(S.lako_orvos[1].b, 2)}), ezt a felszereltség és a méret magyarázza. A környék és a tulajdonosváltás egyik csoportnál sem változtat érdemben a képen.`),

  H2('5.4. Mi mozgatta a házak rangját?'),
  P(`A 4. táblázat a teljes háztáblára (${ezer(D.teljes_panel.n)} ház) illesztett legbővebb modell fő tagjait mutatja (R² = ${hu(D.teljes_panel.r2, 3)}). A környéket és a telekméretet a modell tartalmazza, a táblázat nem mutatja.`),
  TCAP('4. táblázat. Tényezők hatása a rangváltozásra, percentilispont (95%-os intervallum)'),
  TBL(['Tényező', 'Hatás', '95% CI'], [
    ['1933-ban 2. ötöd (az 1. ötödhöz képest)', ...fmtT('C(q33)[T.2]')], ['1933-ban 3. ötöd', ...fmtT('C(q33)[T.3]')], ['1933-ban 4. ötöd', ...fmtT('C(q33)[T.4]')], ['1933-ban 5. ötöd', ...fmtT('C(q33)[T.5]')],
    ['Tulajdonosváltás családon belül (az azonos tulajdonoshoz képest)', ...fmtT('C(valtas)[T.családon belül]')], ['Más családhoz került', ...fmtT('C(valtas)[T.más család]')], ['Cég vagy közület érintett', ...fmtT('C(valtas)[T.cég vagy közület (nem magánszemély)]')],
    ['Új adómentesség 1933 után (átépítés, bővítés)', ...fmtT('uj_mentes[T.True]')], ['Lejárt adómentesség', ...fmtT('lejart_mentes[T.True]')], ['Állandó adómentesség', ...fmtT('allando[T.True]')],
    ['Lift (1942)', ...fmtT('lift[T.True]')], ['Központi fűtés (1942)', ...fmtT('futes[T.True]')], ['Melegvíz (1942)', ...fmtT('melegviz[T.True]')]],
    [5200, 1400, 2400]),
  P(`A legerősebb tényező a kiinduló helyzet: a legdrágább ötödből induló házak a modell többi tagját rögzítve átlagosan ${hu(-T['C(q33)[T.5]'][0])} ponttal kerültek lejjebb a legolcsóbb ötödből indulókhoz képest. Az 1933 után kezdődött adómentesség – vagyis az átépítés vagy bővítés – ${hu(T['uj_mentes[T.True]'][0])} ponttal emelt a rangon (${ezer(PN.uj_mentes)} ház). A lejárt adómentesség ${hu(-T['lejart_mentes[T.True]'][0])} ponttal vitt lejjebb (${ezer(PN.lejart_mentes)} ház); ezek a házak 1933-ban még viszonylag újak voltak, 1942-re valószínűleg a régebbiek közé kerültek. A modern felszereltség felfelé vitt. A tulajdonosváltás egyik típusa sem mutat érdemi hatást: az intervallumok a nullát tartalmazzák, vagy éppen a határán vannak.`, { p: { spacing: { before: 120, after: 120 } } }),
  IMG('/home/claude/k257_abrak/257_abra3_mozgatok_hu.png', 1303, 1783),
  CAP('3. ábra. (a) Tényezők hatása a rangváltozásra a teljes háztáblán (egy modell; a környék és a telekméret is benne van, de nem látszik; a környékegységre csoportosított 95%-os intervallum). (b) A bérjövedelem 1942/1933-as arányának mediánja kerületenként (95%-os bootstrap-intervallum, 1000 ismétlés). Forrás: Budapesti ingatlanok címtára 1933, 1942; saját feldolgozás.'),
  P(`A kerületi mediánok (3b ábra) szerint a pesti belső kerületekben a bérjövedelem 1942-re 5–11%-kal csökkent (VI.: ${hu(K.VI[0], 3)}, IV.: ${hu(K.IV[0], 3)}, IX.: ${hu(K.IX[0], 3)}, V.: ${hu(K.V[0], 3)}, VII.: ${hu(K.VII[0], 3)}, VIII.: ${hu(K.VIII[0], 3)}, X.: ${hu(K.X[0], 3)}), Budán (I–III.) a medián nem változott. A háztábla egészében az arány mediánja ${hu(PN.arany_median, 3)}. A környék (500 méteres cella) a házak közötti különbségek szórásának mégis csak 1,4%-át, a kerület 0,8%-át magyarázza. A bérjövedelem változása tehát elsősorban házról házra tér el, nem városrészenként.`),

  H2('5.5. Tulajdonosváltás és időzítése'),
  TCAP('5. táblázat. Tulajdonosváltás a háztábla házainál 1933 és 1942 között'),
  TBL(['Típus', 'Ház', 'Arány'], [
    ['Azonos tulajdonos', ezer(3667), '42,0%'], ['Családon belüli váltás', ezer(612), '7,0%'], ['Más családhoz került', ezer(2911), '33,4%'], ['Cég vagy közület érintett', ezer(1534), '17,6%'], ['Összesen', ezer(8724), '100%']],
    [5000, 1800, 2200]),
  P('A más családhoz került 2\u00a0911 háznál a váltás az 1938-as névsor alapján 536 esetben 1938 előtt, 651 esetben 1938 után, 831 esetben kétszer (előtte és utána is) történt. 233 esetben az 1938-as tulajdonos egyik évével sem egyezik, 660 esetben a váltás nem időzíthető. Az 1938 utáni váltások (és a kétszeri váltások második lépése) a zsidótörvények időszakára esnek. A forrásokból azonban nem állapítható meg, melyik eladás volt kényszerű. A tulajdonosok származására a névből nem következtetünk, ezért ezt házanként nem vizsgáljuk.', { p: { spacing: { before: 120, after: 120 } } }),
  P('A felbontásban sem a tulajdonosváltás ténye, sem típusa nem jár együtt a ház rangjának változásával (4. táblázat). Ez nem zárja ki, hogy a kényszerű eladás a tulajdonosnak súlyos veszteség volt. A ház bérjövedelme azonban a lakók bérét mérte, nem a vételárat.'),

  H1('6. Lakbérszabályozás: mit mondanak a források?'),
  LI([B('Kötött lakásgazdálkodás (1917–1933). '), 'Az első világháború alatt bevezetett kötött lakásgazdálkodást az 1920-as években lazították, és 1933-tól megszüntették (BFL Habitation-portál). A lakbéreket az 1917. novemberi szinten fagyasztották be, majd fokozatosan emelték; a felszabadítást a főváros kérésére 1933 novemberéig halasztották (1300/1933. M. E.; Umbrai 2007).']),
  LI([B('Új épületek. '), 'Az 1921. évi XXXV. törvénycikk az új épületeket mentesítette a lakásrendelet alól. Az 1923. évi XXXIV. törvénycikk az 1924. január 1. és 1926. november 1. között lakhatóvá vált épületeket a nyers bérjövedelem 65%-át kitevő házadó és házhaszon-részesedés alól mentesítette. Az 1934-es házadómentességi rendelet újabb építési hullámot indított (BFL Habitation-portál).']),
  LI([B('Lakbérstop (1939/1941). '), 'Az 5.777/1941. M. E. rendelet kimondta, hogy a lakás és egyéb helyiség bérét nem lehet magasabbra emelni annál, amelyet 1939. szeptember 1-jén kellett fizetni. Az 1939. augusztus 31. után kötött, ennél magasabb bérű szerződések e részükben hatálytalanok lettek. Nem vonatkozott a rendelet az 1940. január 23. után használatba vett épületekre és a nyaralás céljára bérelt lakásokra (Fogadó, 1941. augusztus 15.). A korabeli sajtó szerint a zsidó bérlők a felmondási és béremelési védelemből ki voltak zárva (JTA, 1941. augusztus 26.).']),
  P('Mit jelent ez az adatainkra? Az 1933-as kötet bérjövedelmei valószínűleg még a kötött lakásgazdálkodás utolsó időszakából valók, az 1942-esek a lakbérstop idejéből. Az 1940 előtt épült házakban a bér legfeljebb az 1939. szeptemberi szinten lehetett. Az 1933 és 1942 közötti változás ezért nagyrészt az 1933 és 1939 közötti szabad piaci alakulást tükrözi. A lakbérstop egyformán érintette a régi házakat, így egymáshoz viszonyított sorrendjüket 1939-től lényegében befagyaszthatta; az 1933 és 1939 közötti rangváltozást nem magyarázza. Kivételek az 1940 után épült házak; a háztáblában csak az ugyanazon a telken 1940 után újjáépített házak lehetnek ilyenek. Hogy az 1942-es kötet melyik év adóügyi adatait közli, a kötetből nem derül ki pontosan.', { p: { spacing: { before: 120 } } }),

  H1('7. Korlátok'),
  LI('A háztábla csak a biztosan kapcsolt és mindkét évben bérjövedelemmel szereplő házakat tartalmazza (8\u00a0724). Az 1933-ban adómentes házak aránya a háztáblában kisebb (23%), mint a teljes 1933-as állományban (34%).'),
  LI('Lakó csak 2\u00a0858 házban ismert: a telefon-előfizetők a lakóknak csak egy szűk, tehetősebb rétegét jelentik. A foglalkozás a tétel szövegéből, szóegyezéssel adódik, ez téveszthet.'),
  LI('Tulajdonos csak 987 háznál köthető a telefonkönyvhöz, ezért a tulajdonoscsoport kicsi (127 ház).'),
  LI('A lineáris modell összefüggést mutat, nem ok-okozatot; a tényezők sorrendje befolyásolja, melyik lépés „visz el” egy közös hatást.'),
  LI('A bérjövedelem adóügyi adat: a tényleges lakbérektől eltérhet (üres lakások, kedvezmények, saját használat).'),
  LI('A régi kötetpárok itteni újraszámolása a korábban közölt értékektől kissé eltér, mert a lakók szűrése nem rekonstruálható pontosan.'),

  H1('8. Források és irodalom'),
  SRC(['Budapesti ingatlanok címtára 1933 és 1942. Fővárosi Szabó Ervin Könyvtár, Budapest-gyűjtemény (BEA).']),
  SRC(['Budapesti háztulajdonosok címtára, 1938. Fővárosi Szabó Ervin Könyvtár, Budapest-gyűjtemény (BEA).']),
  SRC(['Budapesti telefonkönyvek, 1929 és 1936. Hungaricana.']),
  SRC(['Budapest Főváros Levéltára: Habitation – a lakáskérdés története (tematikus portál). ', LINK('habitation.archivportal.hu/en/node/1259', 'https://habitation.archivportal.hu/en/node/1259')]),
  SRC(['Umbrai Laura: doktori értekezés. ELTE BTK Történelemtudományi Doktori Iskola, 2007. ', LINK('doktori.btk.elte.hu/hist/umbrai/disszertacio.pdf', 'https://doktori.btk.elte.hu/hist/umbrai/disszertacio.pdf')]),
  SRC(['A m. kir. minisztérium 5.777/1941. M. E. számú rendelete (közli: Fogadó, 1941. augusztus 15., 16. sz.). ', LINK('epa.hu/03900/03969/00496', 'https://epa.hu/03900/03969/00496/pdf/EPA03969_fogado_1941_16.pdf')]),
  SRC(['Jews in Hungary Not Protected by New Rent Law. Jewish Telegraphic Agency, 1941. augusztus 26. ', LINK('jta.org/archive', 'https://www.jta.org/archive/jews-in-hungary-not-protected-by-new-rent-law')]),
  SRC(['Jakab Réka: „A volt főbérlők gettóban mentek”. Budapesti Levéltári Mozaikok, 2025/13. ', LINK('leveltarimozaikok.bparchiv.hu', 'https://leveltarimozaikok.bparchiv.hu/wp-content/uploads/2025/11/BLM_2025_13.pdf')]),

  H1('9. Adatok és közzététel'),
  P('A honlapon és ebben a tanulmányban csak legalább öt házból vagy lakóból álló összesítések szerepelnek, személynév nélkül. A házankénti tábla és a feldolgozó kód a kutatási adatbázisban marad.'),
  new Paragraph({ spacing: { before: 240 }, children: [new TextRun({ text: '© Ferenczi László, CC BY 4.0 · Ústav pro archeologii, Filozofická fakulta, Univerzita Karlova · PRIMUS/24/SSH/012 · Laszlo.Ferenczi@ff.cuni.cz · ORCID 0009-0000-0341-1997', font: F, size: 18, color: '555555' })] }),
];
function fmtT(k) { const v = T[k]; return [hu(v[0], 2), `${hu(v[1][0], 2)} – ${hu(v[1][1], 2)}`]; }

const doc = new Document({
  creator: 'Ferenczi László', title: 'Házak a bérjövedelem-rangsorban 1933 és 1942 között', language: 'hu-HU',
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
