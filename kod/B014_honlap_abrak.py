# B014 – Három újabb ábra rövid szöveggel a Bűnös város jobb oldali paneljébe (telefon/ház, cégelit, politikai ügyek foglalkozás szerint)
# 4 nyelv, nyilvános + belső változat; a B010-es blokk után, a „Korlátok” előtt.
import sys, os
ROOT = sys.argv[1]
T = {
 'hu': [('Kinek volt telefonja, háza?',
         'A vádlottakat név és azonos lakcím alapján megkerestük a telefonkönyvekben és a háztulajdonosi jegyzékekben. A Tanácsköztársaság vádlottjainak csak <b>0,6%-a</b> volt telefon-előfizető – a vöröskatonák és vörösőrök közül gyakorlatilag senki. A két háború közötti perekben már 4,3%, a sajtóperekben 9,5%, az ügyvéd, orvos, mérnök vádlottaknál 22%. 1945–1949-ben 5,2%: a népbírósági és igazolási ügyek a középosztályt is elérték.',
         'bunos_telefon_haz', 'Telefon-előfizetők és háztulajdonosok a vádlottak között, korszakonként és foglalkozás szerint'),
        ('A háború előtti cégelit a bíróság előtt',
         'Akik 1920–1944 között cégek jegyzőiként szerepelnek a közjegyzői okiratokban, 1945–1949-ben <b>két-háromszor akkora eséllyel</b> kerültek bíróság elé, mint a hasonló nevű telefon-előfizetők. Közülük az átlagnál többen igazolási eljárásban, kevesebben népbíróság előtt. A felelősségre vonás 1945-ben a legsűrűbb. A névegyezés becsült pontossága kb. kétharmad, ezért a különbség a lényeg, nem az abszolút arány.',
         'bunos_cegelit', 'A cégelit tagjainak aránya a vádlottak között, eljárástípus és év szerint'),
        ('Kiket vádoltak politikai ügyekben?',
         'A Tanácsköztársaság utáni felelősségre vonás széles társadalmi kört ért: 40% ipari munkás, 13% hivatalnok. Az 1920-as évek mozgalmi pereiben az értelmiség (tanítók, újságírók) aránya 24%, az 1930-as évek illegális mozgalma viszont már szinte csak munkásokat jelent (61% munkás és napszámos). 1945–1949-ben a népbíróságok a hivatalnokokat, kereskedőket, katonákat és rendőröket, az 1946:VII. tc. szerinti perek inkább földműveseket és „kisembereket” érintettek. 1950–1956-ban a munkások és napszámosok aránya ismét nő; 1957 után a foglalkozás alig van rögzítve.',
         'bunos_politikai_foglalkozas', 'A politikai ügyek vádlottjainak foglalkozási megoszlása korszakonként')],
 'en': [('Who had a telephone, or a house?',
         'We looked defendants up in the telephone directories and house-owner registers by name and identical address. Only <b>0.6%</b> of those tried for 1919 were subscribers – practically none of the Red Army soldiers and Red Guards. In interwar trials the figure is 4.3%, 9.5% in press trials, 22% among lawyers, doctors and engineers. In 1945–1949 it is 5.2%: people’s-court and screening cases reached the middle class too.',
         'bunos_telefon_haz', 'Telephone subscribers and house owners among defendants, by period and occupation'),
        ('The pre-war business elite in court',
         'People who signed for companies in notarial deeds in 1920–1944 were <b>two to three times as likely</b> to be tried in 1945–1949 as telephone subscribers with similarly rare names. They appear more often in screening procedures and less often before people’s courts. Prosecution peaked in 1945. Name matching is about two-thirds accurate, so the difference matters, not the absolute rate.',
         'bunos_cegelit', 'Share of the business elite among defendants, by type of proceedings and year'),
        ('Who was prosecuted in political cases?',
         'Retribution after the 1919 Soviet Republic hit a broad social range: 40% industrial workers, 13% clerks. In the movement trials of the 1920s professionals (teachers, journalists) made up 24%, while the illegal movement of the 1930s was almost wholly working-class (61% workers and day labourers). In 1945–1949 people’s courts tried clerks, merchants, soldiers and policemen; cases under Act VII/1946 more often hit farmers and “ordinary people”. In 1950–1956 the share of workers and day labourers rises again; after 1957 occupations are rarely recorded.',
         'bunos_politikai_foglalkozas', 'Occupational distribution of defendants in political cases, by period')],
 'de': [('Wer hatte Telefon oder ein Haus?',
         'Wir haben die Angeklagten nach Name und gleicher Adresse in den Telefonbüchern und Hausbesitzerverzeichnissen gesucht. Nur <b>0,6 %</b> der wegen 1919 Angeklagten waren Telefonteilnehmer – unter Rotarmisten und Rotgardisten praktisch niemand. In den Verfahren der Zwischenkriegszeit sind es 4,3 %, in Presseprozessen 9,5 %, bei Juristen, Ärzten und Ingenieuren 22 %. 1945–1949 sind es 5,2 %: Volksgerichts- und Überprüfungsverfahren erreichten auch die Mittelschicht.',
         'bunos_telefon_haz', 'Telefonteilnehmer und Hausbesitzer unter den Angeklagten, nach Zeitraum und Beruf'),
        ('Die Wirtschaftselite der Vorkriegszeit vor Gericht',
         'Wer 1920–1944 in notariellen Urkunden als Firmenzeichner erscheint, wurde 1945–1949 <b>zwei- bis dreimal so häufig</b> angeklagt wie Telefonteilnehmer mit ähnlich seltenen Namen – häufiger in Überprüfungsverfahren, seltener vor Volksgerichten. Am dichtesten war die Abrechnung 1945. Der Namensabgleich ist zu etwa zwei Dritteln zutreffend; entscheidend ist der Abstand, nicht die absolute Rate.',
         'bunos_cegelit', 'Anteil der Wirtschaftselite an den Angeklagten, nach Verfahrensart und Jahr'),
        ('Wer wurde in politischen Verfahren angeklagt?',
         'Die Abrechnung nach der Räterepublik 1919 traf breite Schichten: 40 % Industriearbeiter, 13 % Beamte und Angestellte. In den Bewegungsprozessen der 1920er-Jahre stellten Akademiker (Lehrer, Journalisten) 24 %, die illegale Bewegung der 1930er-Jahre war dagegen fast ganz eine Arbeitersache (61 % Arbeiter und Tagelöhner). 1945–1949 standen vor den Volksgerichten Beamte, Kaufleute, Soldaten und Polizisten; Verfahren nach Gesetz VII/1946 trafen eher Bauern und „kleine Leute“. 1950–1956 steigt der Arbeiteranteil wieder; nach 1957 ist der Beruf kaum vermerkt.',
         'bunos_politikai_foglalkozas', 'Berufsverteilung der Angeklagten in politischen Verfahren, nach Zeitraum')],
 'fr': [('Qui avait le téléphone, ou un immeuble ?',
         'Nous avons recherché les accusés dans les annuaires téléphoniques et les registres de propriétaires, par le nom et la même adresse. Seuls <b>0,6 %</b> des accusés de 1919 étaient abonnés – pratiquement aucun soldat de l’Armée rouge ni garde rouge. Dans les procès de l’entre-deux-guerres, la part est de 4,3 %, de 9,5 % dans les procès de presse, de 22 % chez les juristes, médecins et ingénieurs. En 1945–1949, 5,2 % : les tribunaux populaires et l’épuration ont aussi touché les classes moyennes.',
         'bunos_telefon_haz', 'Abonnés au téléphone et propriétaires parmi les accusés, par période et profession'),
        ('L’élite économique d’avant-guerre devant les tribunaux',
         'Les signataires de sociétés des actes notariés de 1920–1944 ont été, en 1945–1949, <b>deux à trois fois plus souvent</b> poursuivis que les abonnés au téléphone aux noms aussi rares – plus souvent dans l’épuration, moins souvent devant les tribunaux populaires. Les poursuites culminent en 1945. L’appariement des noms est exact aux deux tiers environ : c’est l’écart qui compte, non le taux absolu.',
         'bunos_cegelit', 'Part de l’élite économique parmi les accusés, par type de procédure et par année'),
        ('Qui a été poursuivi dans les affaires politiques ?',
         'La répression après la République des conseils de 1919 a touché un large éventail social : 40 % d’ouvriers, 13 % d’employés. Dans les procès militants des années 1920, les intellectuels (instituteurs, journalistes) font 24 %, alors que le mouvement illégal des années 1930 est presque entièrement ouvrier (61 % d’ouvriers et de journaliers). En 1945–1949, les tribunaux populaires jugent fonctionnaires, commerçants, militaires et policiers ; les affaires relevant de la loi VII/1946 visent plutôt paysans et « petites gens ». En 1950–1956 la part ouvrière remonte ; après 1957 la profession n’est presque plus notée.',
         'bunos_politikai_foglalkozas', 'Répartition professionnelle des accusés dans les affaires politiques, par période')],
}
ANCHOR = "`<h4>${BVT.korl_h}</h4>"
def patch(path, lang, pref):
    s = open(path, encoding='utf-8').read()
    if 'bunos_telefon_haz_' in s: print('már javítva', path); return
    if s.count(ANCHOR) != 1: sys.exit(f'HIBA {path}: horgony {s.count(ANCHOR)}x')
    esc = lambda x: x.replace('`', "'").replace('${', '$ {')
    blk = '`' + ''.join(f"<h4>{esc(h)}</h4><p>{esc(p)}</p><img src=\"{pref}img/{f}_{lang}.png\" alt=\"{esc(a)}\">" for h, p, f, a in T[lang]) + '`+\n    '
    s = s.replace(ANCHOR, blk + ANCHOR); open(path, 'w', encoding='utf-8').write(s); print('ok', path)
for root in ('hallo-budapest', 'hallo-budapest_belso'):
    for lang in ('hu', 'en', 'de', 'fr'):
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        if os.path.exists(p): patch(p, lang, '' if lang == 'hu' else '../')
