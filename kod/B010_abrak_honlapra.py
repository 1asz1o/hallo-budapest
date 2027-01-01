"""B010 – A B007 és B008 ábrák honlapra szánt, álló formátumú, négynyelvű változata (belső lépésszám nélkül).
Kimenet: out/bunos_kozos_perek_{hu,en,de,fr}.png, out/bunos_szerep_munkahely_{hu,en,de,fr}.png"""
import json, csv, collections, os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.makedirs('/home/claude/b010/out', exist_ok=True)
R7 = json.load(open('/home/claude/b007/out/B007_eredmenyek.json')); R8 = json.load(open('/home/claude/b008/out/B008_eredmenyek.json'))
E = list(csv.DictReader(open('/home/claude/b007/out/B007_el_vadlott_haz.csv', encoding='utf-8-sig')))
G = {r['szemely_id']: r for r in csv.DictReader(open('/home/claude/b007/out/B007_el_vadlott_ugy.csv', encoding='utf-8-sig'))}
H = collections.defaultdict(lambda: {'n': 0, 't': '', 'pts': []})
for e in E:
    if e['ev'] not in ('1919', '1920'): continue
    h = H[e['haz_id']]; h['n'] += 1; h['t'] = e['tulajdonos_tipus']
    g = G.get(e['szemely_id'])
    if g and g['lat']: h['pts'].append((float(g['lon']), float(g['lat'])))
DUNA = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/038_duna.geojson'
SZER = {'vöröskatona': ('Red Army soldier', 'Rotarmist', 'soldat rouge'), 'vörösőr': ('Red Guard', 'Rotgardist', 'garde rouge'),
        'különítményes (Cserny, Szamuely, Bandl)': ('detachment member', 'Sondertruppe', 'détachement'), 'házbizalmi': ('house trustee', 'Hausvertrauensmann', 'délégué d’immeuble'),
        'munkástanácstag': ('workers’ council', 'Arbeiterrat', 'conseil ouvrier'), 'üzemi vezető (termelőbiztos, üzemi bizalmi)': ('factory manager', 'Betriebsleiter', 'directeur d’usine'),
        'szakszervezeti bizalmi': ('shop steward', 'Gewerkschafter', 'délégué syndical'), 'politikai megbízott, nyomozó': ('political commissioner', 'pol. Beauftragter', 'commissaire politique'),
        'forradalmi törvényszék': ('revolutionary tribunal', 'Revolutionstribunal', 'tribunal révol.'), 'népbiztossági alkalmazott': ('commissariat employee', 'Volkskommissariat', 'commissariat du peuple'),
        'iskola, közoktatás': ('school, education', 'Schule', 'école'), 'pártszervező, agitátor': ('party organiser', 'Parteiorganisator', 'organisateur')}
MUNK = {'Újlaki téglagyár': ('Újlak brickworks', 'Ziegelei Újlak', 'briqueterie d’Újlak'), 'MÁV Gépgyár': ('MÁV engineering works', 'MÁV-Maschinenfabrik', 'ateliers MÁV'),
        'Óbudai Hajógyár': ('Óbuda shipyard', 'Werft Óbuda', 'chantier naval d’Óbuda'), 'Nyomdák, lapkiadók': ('printing works, publishers', 'Druckereien, Verlage', 'imprimeries, éditeurs'),
        'Szociális Termelési Népbiztosság': ('Social Production Commissariat', 'Volkskomm. f. Sozialproduktion', 'Commissariat de la production'),
        'Belügyi Népbiztosság': ('Interior Commissariat', 'Volkskomm. des Innern', 'Commissariat de l’Intérieur'),
        'Közoktatásügyi Népbiztosság': ('Education Commissariat', 'Volkskomm. f. Unterricht', 'Commissariat à l’Instruction'),
        'Lakáshivatal': ('Housing Office', 'Wohnungsamt', 'Office du logement'), 'Hadügyi Népbiztosság': ('War Commissariat', 'Volkskomm. f. Krieg', 'Commissariat à la Guerre'),
        'Kórházak': ('hospitals', 'Krankenhäuser', 'hôpitaux'), 'Posta, Postatakarékpénztár': ('post office, postal savings bank', 'Post, Postsparkasse', 'poste, caisse d’épargne'),
        'Egyesített Városi Vasutak, villamos': ('municipal tramways', 'Städtische Straßenbahn', 'tramways municipaux'), 'Weiss Manfréd, Csepel': ('Weiss Manfréd, Csepel',) * 3,
        'MÁV (pályaudvarok, egyéb)': ('MÁV stations, other', 'MÁV Bahnhöfe, sonst.', 'MÁV gares, autres'), 'Malmok': ('flour mills', 'Mühlen', 'moulins'),
        'Fővárosi gázművek, elektromos művek': ('gas and electricity works', 'Gas- und Elektrizitätswerke', 'usines à gaz et électricité')}
L = {
 'hu': dict(t1='Kik álltak együtt bíróság elé?', a='Ugyanabban a házban laktak', b='Azonos foglalkozási csoport', kozos='közös perben állók', vel='véletlen párosítás',
            c='Házak legalább 5 vádlottal, 1919–1920', cl={'magan': 'magánszemély', 'ceg': 'cég (rt., gyár, bérházépítő)', 'kozt': 'közület (főváros, állam, egyház)'},
            f1='2–9 fős közös perek. Véletlen: azonos évi vádlottak keverése. Tulajdonos: 1926/1931/1933. Forrás: BFL Büntetőügyek.',
            t2='Család, szerep, munkahely', d='Egy házban laktak: családi és nem családi párok', cs='azonos vezetéknév (család)', ncs='eltérő vezetéknév',
            e='1919-es szerepek: életkor és munkásarány', ex='életkor (medián)', ey='ipari munkás, segéd (%)',
            g='Munkahelyi csoportok: mennyire laktak együtt?', gx='lakóhelyek távolsága a csoport közepétől (km, medián)', gl='narancs: üzem · kék: 1919-es hivatal',
            f2='Szerep és munkahely az ügyleírás kulcsszavaiból (alsó becslés). Forrás: BFL Büntetőügyek.', fo='fő'),
 'en': dict(t1='Who stood trial together?', a='Lived in the same house', b='Same occupational group', kozos='co-defendants', vel='random pairing',
            c='Houses with at least 5 defendants, 1919–1920', cl={'magan': 'private owner', 'ceg': 'company (works, building co.)', 'kozt': 'public body (city, state, church)'},
            f1='Joint trials of 2–9 defendants. Random: same-year defendants shuffled. Owner: 1926/1931/1933. Source: BFL criminal cases.',
            t2='Family, role, workplace', d='Lived in the same house: family and non-family pairs', cs='same surname (family)', ncs='different surname',
            e='Roles in 1919: age and share of workers', ex='age (median)', ey='industrial worker, journeyman (%)',
            g='Workplace groups: how closely did they live?', gx='distance of residences from group centre (km, median)', gl='orange: works · blue: 1919 office',
            f2='Role and workplace from case-description keywords (lower bound). Source: BFL criminal cases.', fo=''),
 'de': dict(t1='Wer stand gemeinsam vor Gericht?', a='Wohnten im selben Haus', b='Gleiche Berufsgruppe', kozos='Mitangeklagte', vel='Zufallspaarung',
            c='Häuser mit mindestens 5 Angeklagten, 1919–1920', cl={'magan': 'Privatperson', 'ceg': 'Firma (Werk, Baugesellschaft)', 'kozt': 'öffentl. Hand (Stadt, Staat, Kirche)'},
            f1='Gemeinsame Verfahren mit 2–9 Angeklagten. Zufall: Angeklagte desselben Jahres gemischt. Eigentümer: 1926/1931/1933. Quelle: BFL Strafsachen.',
            t2='Familie, Rolle, Arbeitsplatz', d='Im selben Haus: Familien- und andere Paare', cs='gleicher Familienname (Familie)', ncs='anderer Familienname',
            e='Rollen 1919: Alter und Arbeiteranteil', ex='Alter (Median)', ey='Industriearbeiter, Geselle (%)',
            g='Arbeitsplatzgruppen: wie nah wohnten sie beieinander?', gx='Entfernung der Wohnorte vom Gruppenmittel (km, Median)', gl='orange: Werk · blau: Behörde 1919',
            f2='Rolle und Arbeitsplatz aus Schlüsselwörtern der Fallbeschreibung (Untergrenze). Quelle: BFL Strafsachen.', fo=''),
 'fr': dict(t1='Qui a été jugé ensemble ?', a='Habitaient le même immeuble', b='Même groupe professionnel', kozos='co-accusés', vel='appariement aléatoire',
            c='Immeubles avec au moins 5 accusés, 1919–1920', cl={'magan': 'particulier', 'ceg': 'société (usine, société immobilière)', 'kozt': 'collectivité (ville, État, Église)'},
            f1='Procès de 2 à 9 accusés. Aléatoire : accusés de la même année mélangés. Propriétaire : 1926/1931/1933. Source : BFL affaires pénales.',
            t2='Famille, rôle, lieu de travail', d='Même immeuble : paires familiales et autres', cs='même nom (famille)', ncs='nom différent',
            e='Rôles de 1919 : âge et part d’ouvriers', ex='âge (médiane)', ey='ouvrier, compagnon (%)',
            g='Groupes de travail : vivaient-ils près les uns des autres ?', gx='distance des domiciles au centre du groupe (km, médiane)', gl='orange : usine · bleu : administration de 1919',
            f2='Rôle et lieu de travail d’après les mots-clés de la description (borne inférieure). Source : BFL affaires pénales.', fo=''),
}
IDX = {'en': 0, 'de': 1, 'fr': 2}
K = ['1919–1920', '1921–1944', '1945–1949']
def duna(ax):
    for f in json.load(open(DUNA))['features']:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']] if g['type'] == 'Polygon' else []
        for p in polys:
            xs, ys = zip(*p[0]); ax.fill(xs, ys, color='#cfe3f0', lw=0)
for lang, t in L.items():
    # ---- 1. ábra: közös perek
    C = R7['kozos_perek_osszetartas']
    fig, ax = plt.subplots(3, 1, figsize=(6.4, 13), gridspec_kw={'height_ratios': [1, 1, 1.5]})
    for j, (key, vkey, col, tit) in enumerate([('azonos_haz_arany', 'azonos_haz_veletlen', '#b2182b', t['a']), ('azonos_foglcsop_arany', 'azonos_foglcsop_veletlen', '#2166ac', t['b'])]):
        a = ax[j]; x = range(3)
        a.bar([i - .2 for i in x], [100 * C[k][key] for k in K], .4, color=col, label=t['kozos'])
        a.bar([i + .2 for i in x], [100 * C[k][vkey] for k in K], .4, color='#bbbbbb', label=t['vel'])
        for i, k in enumerate(K): a.text(i - .2, 100 * C[k][key] + 1.5, f"{100*C[k][key]:.0f}%", ha='center', fontsize=10)
        a.set_xticks(list(x)); a.set_xticklabels(K); a.set_ylim(0, 70); a.set_title(tit, fontsize=12, loc='left'); a.legend(fontsize=9, frameon=False)
        a.spines[['top', 'right']].set_visible(False)
    a = ax[2]; duna(a)
    col = {'magan': '#4d4d4d', 'ceg': '#e66101', 'kozt': '#1b9e77'}
    for tp in ('magan', 'kozt', 'ceg'):
        pts = [(sum(p[0] for p in h['pts']) / len(h['pts']), sum(p[1] for p in h['pts']) / len(h['pts']), h['n']) for h in H.values() if h['t'] == tp and h['n'] >= 5 and h['pts']]
        a.scatter([p[0] for p in pts], [p[1] for p in pts], s=[p[2] * 5 for p in pts], c=col[tp], alpha=.7, lw=0, label=f"{t['cl'][tp]} ({len(pts)})")
    a.set_aspect(1 / 0.675); a.set_xlim(18.99, 19.15); a.set_ylim(47.45, 47.56); a.set_xticks([]); a.set_yticks([])
    a.set_title(t['c'], fontsize=12, loc='left'); a.legend(fontsize=8.5, frameon=True, loc='lower left')
    fig.suptitle(t['t1'], fontsize=15, x=.02, ha='left'); fig.text(.02, .008, t['f1'], fontsize=7.5, wrap=True)
    plt.tight_layout(rect=[0, .025, 1, .97]); plt.savefig(f'/home/claude/b010/out/bunos_kozos_perek_{lang}.png', dpi=110); plt.close()
    # ---- 2. ábra: család, szerep, munkahely
    fig, ax = plt.subplots(3, 1, figsize=(6.4, 14.5), gridspec_kw={'height_ratios': [0.85, 1.15, 1.35]})
    a = ax[0]; x = range(3)
    c = [R8['csalad_' + k]['azonos_haz_csalad_%'] for k in K]; n = [R8['csalad_' + k]['azonos_haz_nem_csalad_%'] for k in K]
    a.bar([i - .2 for i in x], c, .4, color='#7b3294', label=t['cs']); a.bar([i + .2 for i in x], n, .4, color='#b2182b', label=t['ncs'])
    for i in x: a.text(i - .2, c[i] + 1.5, f'{c[i]:.0f}%', ha='center', fontsize=10); a.text(i + .2, n[i] + 1.5, f'{n[i]:.0f}%', ha='center', fontsize=10)
    a.set_xticks(list(x)); a.set_xticklabels(K); a.set_ylim(0, 110); a.legend(fontsize=9, frameon=False, loc='upper right', ncol=2); a.set_title(t['d'], fontsize=12, loc='left')
    a.spines[['top', 'right']].set_visible(False); a.set_yticks([0, 25, 50, 75, 100])
    a = ax[1]
    T = [r for r in R8['szerepek_tabla'] if r['szerep'] != 'egyéb 1919-es' and r['vadlott'] >= 200]
    for r in T:
        w = r['fogl_%'].get('ipari munkás, segéd', 0); lab = r['szerep'].split(' (')[0] if lang == 'hu' else SZER[r['szerep']][IDX[lang]]
        a.scatter(r['eletkor_median'], w, s=r['vadlott'] / 4, color='#b2182b', alpha=.55, lw=0)
        off = {'házbizalmi': (-12, 10), 'munkástanácstag': (-55, 12), 'forradalmi törvényszék': (-95, -4), 'politikai megbízott, nyomozó': (4, -13),
               'szakszervezeti bizalmi': (6, -9), 'üzemi vezető (termelőbiztos, üzemi bizalmi)': (6, 4)}.get(r['szerep'], (5, 3))
        a.annotate(lab, (r['eletkor_median'], w), fontsize=8.5, xytext=off, textcoords='offset points')
    a.set_xlabel(t['ex']); a.set_ylabel(t['ey']); a.set_title(t['e'], fontsize=12, loc='left'); a.set_xlim(24.5, 38); a.spines[['top', 'right']].set_visible(False)
    a = ax[2]
    M = sorted([m for m in R8['munkahelyek'] if m['geokodolt'] >= 25 and m['munkahely'] != 'Egyéb gyár, üzem'], key=lambda m: m['tav_kozeptol_median_km'])
    labs = [m['munkahely'] if lang == 'hu' else MUNK.get(m['munkahely'], (m['munkahely'],) * 3)[IDX[lang]] for m in M]
    a.barh(labs, [m['tav_kozeptol_median_km'] for m in M], color=['#2166ac' if ('Népbiztos' in m['munkahely'] or 'Lakás' in m['munkahely']) else '#e66101' for m in M])
    for i, m in enumerate(M): a.text(m['tav_kozeptol_median_km'] + .03, i, f"{m['geokodolt']} {t['fo']}".strip(), va='center', fontsize=7.5)
    a.invert_yaxis(); a.tick_params(axis='y', labelsize=8.5); a.set_xlabel(t['gx']); a.set_title(t['g'] + '\n' + t['gl'], fontsize=11, loc='left')
    a.spines[['top', 'right']].set_visible(False)
    fig.suptitle(t['t2'], fontsize=15, x=.02, ha='left'); fig.text(.02, .006, t['f2'], fontsize=7.5)
    plt.tight_layout(rect=[0, .02, 1, .97]); plt.savefig(f'/home/claude/b010/out/bunos_szerep_munkahely_{lang}.png', dpi=110); plt.close()
print(os.listdir('/home/claude/b010/out'))
