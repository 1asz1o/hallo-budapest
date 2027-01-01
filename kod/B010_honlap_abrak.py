# B010 – Két ábra és rövid szöveg a Bűnös város jobb oldali paneljébe (4 nyelv, nyilvános + belső)
import sys, os, json
ROOT = sys.argv[1]
T = {
 'hu': dict(h1='Kik álltak együtt bíróság elé?',
            p1='A közös perben álló vádlottak 1919–1920-ban az esetek felében <b>ugyanabban a házban laktak</b> – véletlen párosításnál ez gyakorlatilag soha nem fordulna elő. A felelősségre vonás egysége a bérház volt: házbizalmiak, szomszédok, házaspárok kerültek együtt bíróság elé. Az 1920-as évek mozgalmi pereiben inkább a <b>szakma és a munkahely</b> köt össze. A sok vádlottat adó házak között feltűnően sok a gyári munkástelep és a kislakásos bérháztelep (például az Első Budapesti Gőzmalom Fóti úti háza, a Kislakás Rt. Teve utcai háza).',
            a1='Közös perek: azonos ház, azonos foglalkozás; házak sok vádlottal',
            h2='Család, szerep, munkahely',
            p2='A rokonok kiszűrése után is a nem rokon vádlott-társak 44%-a egy házban lakott 1919–1920-ban: a szomszédi kötés valódi. Az ügyleírásokból kiolvasható 1919-es szerepek társadalmi arca eltér: a vöröskatonák és a különítményesek fiatal ipari munkások, a házbizalmiak és a munkástanácstagok idősebbek és helyhez kötöttek, a népbiztosságok és a közoktatás vádlottjai között több a tisztviselő és a tanító. Egyes üzemek (Újlaki téglagyár, MÁV Gépgyár, Óbudai Hajógyár) vádlottjai szinte egy telepen laktak, a nagy városi szolgáltatóké szétszórva.',
            a2='Család és szomszédság, az 1919-es szerepek kora és összetétele, munkahelyi csoportok', pref=''),
 'en': dict(h1='Who stood trial together?',
            p1='In 1919–1920, co-defendants <b>lived in the same house</b> in half of the cases – something random pairing would practically never produce. The unit of retribution was the tenement house: house trustees, neighbours and married couples were tried together. In the movement trials of the 1920s, <b>occupation and workplace</b> bind more strongly. Among the houses with many defendants there are strikingly many factory housing estates and small-flat tenement blocks (e.g. the First Budapest Steam Mill’s house in Fóti út, the Kislakás Co.’s house in Teve utca).',
            a1='Joint trials: same house, same occupation; houses with many defendants',
            h2='Family, role, workplace',
            p2='Even after removing relatives, 44% of non-family co-defendants lived in the same house in 1919–1920: the neighbourhood tie is real. The roles of 1919 read from the case descriptions have different social profiles: Red Army soldiers and detachment members were young industrial workers, house trustees and workers’ council members older and locally rooted, while the defendants of the People’s Commissariats and of education included more clerks and teachers. The defendants of some works (Újlak brickworks, MÁV engineering works, Óbuda shipyard) lived almost on one estate; those of the large municipal services were scattered.',
            a2='Family and neighbourhood, age and composition of 1919 roles, workplace groups', pref='../'),
 'de': dict(h1='Wer stand gemeinsam vor Gericht?',
            p1='1919–1920 <b>wohnten die Mitangeklagten</b> in der Hälfte der Fälle <b>im selben Haus</b> – bei zufälliger Paarung käme das praktisch nie vor. Die Einheit der Abrechnung war das Mietshaus: Hausvertrauensleute, Nachbarn und Ehepaare standen gemeinsam vor Gericht. In den Bewegungsprozessen der 1920er Jahre verbinden eher <b>Beruf und Arbeitsplatz</b>. Unter den Häusern mit vielen Angeklagten sind auffallend viele Werkssiedlungen und Kleinwohnungsbauten (z. B. das Haus der Ersten Budapester Dampfmühle in der Fóti út, das Haus der Kislakás AG in der Teve utca).',
            a1='Gemeinsame Verfahren: gleiches Haus, gleicher Beruf; Häuser mit vielen Angeklagten',
            h2='Familie, Rolle, Arbeitsplatz',
            p2='Auch ohne Verwandte wohnten 1919–1920 44% der nicht verwandten Mitangeklagten im selben Haus: die Nachbarschaftsbindung ist real. Die aus den Fallbeschreibungen gelesenen Rollen von 1919 haben unterschiedliche soziale Profile: Rotarmisten und Mitglieder der Sondertruppen waren junge Industriearbeiter, Hausvertrauensleute und Arbeiterräte älter und ortsgebunden; unter den Angeklagten der Volkskommissariate und des Unterrichtswesens gab es mehr Angestellte und Lehrer. Die Angeklagten einiger Werke (Ziegelei Újlak, MÁV-Maschinenfabrik, Werft Óbuda) wohnten fast in einer Siedlung, die der großen städtischen Betriebe verstreut.',
            a2='Familie und Nachbarschaft, Alter und Zusammensetzung der Rollen 1919, Arbeitsplatzgruppen', pref='../'),
 'fr': dict(h1='Qui a été jugé ensemble ?',
            p1='En 1919–1920, les co-accusés <b>habitaient le même immeuble</b> dans la moitié des cas – ce qu’un appariement aléatoire ne produirait pratiquement jamais. L’unité de la répression était l’immeuble de rapport : délégués d’immeuble, voisins et couples ont été jugés ensemble. Dans les procès du mouvement des années 1920, ce sont plutôt <b>le métier et le lieu de travail</b> qui relient. Parmi les immeubles comptant beaucoup d’accusés figurent étonnamment souvent des cités ouvrières et des immeubles de petits logements (p. ex. la maison du Premier moulin à vapeur de Budapest, Fóti út, celle de la société Kislakás, Teve utca).',
            a1='Procès communs : même immeuble, même métier ; immeubles avec beaucoup d’accusés',
            h2='Famille, rôle, lieu de travail',
            p2='Même sans les parents, 44 % des co-accusés non apparentés habitaient le même immeuble en 1919–1920 : le lien de voisinage est réel. Les rôles de 1919, tirés des descriptions, ont des profils sociaux différents : les soldats rouges et les membres des détachements étaient de jeunes ouvriers, les délégués d’immeuble et les membres des conseils ouvriers plus âgés et ancrés localement ; parmi les accusés des commissariats du peuple et de l’enseignement, on trouve davantage d’employés et d’instituteurs. Les accusés de certaines usines (briqueterie d’Újlak, ateliers MÁV, chantier naval d’Óbuda) habitaient presque une même cité ; ceux des grands services municipaux étaient dispersés.',
            a2='Famille et voisinage, âge et composition des rôles de 1919, groupes de travail', pref='../'),
}
ANCHOR = "`<h4>${BVT.korl_h}</h4>"
def patch(path, lang):
    t = T[lang]; s = open(path, encoding='utf-8').read()
    if 'bunos_kozos_perek_' in s: print('már javítva', path); return
    if s.count(ANCHOR) != 1: sys.exit(f'HIBA {path}: horgony {s.count(ANCHOR)}x')
    esc = lambda x: x.replace('`', "'").replace('${', '$ {')
    blk = (f"`<h4>{esc(t['h1'])}</h4><p>{esc(t['p1'])}</p><img src=\"{t['pref']}img/bunos_kozos_perek_{lang}.png\" alt=\"{esc(t['a1'])}\">"
           f"<h4>{esc(t['h2'])}</h4><p>{esc(t['p2'])}</p><img src=\"{t['pref']}img/bunos_szerep_munkahely_{lang}.png\" alt=\"{esc(t['a2'])}\">`+\n    ")
    s = s.replace(ANCHOR, blk + ANCHOR)
    open(path, 'w', encoding='utf-8').write(s); print('ok', path)
for root in [r for r in ('hallo-budapest', 'hallo-budapest_belso') if os.path.isdir(os.path.join(ROOT, r))]:
    for lang in ('hu', 'en', 'de', 'fr'):
        p = os.path.join(ROOT, root, 'index.html' if lang == 'hu' else f'{lang}/index.html')
        if os.path.exists(p): patch(p, lang)
