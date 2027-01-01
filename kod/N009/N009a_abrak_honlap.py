# N009a – az N007 és N008 ábráinak honlapváltozata négy nyelven, belső lépésszámok nélkül
import json, collections, csv, sys, os, re
import numpy as np, pandas as pd, igraph as ig
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
IMG = '/home/claude/N009/img/'; os.makedirs(IMG, exist_ok=True)
N7 = '/home/claude/N007/out/'; N8 = '/home/claude/N008/out/'
S7 = json.load(open(N7 + 'N007_stat.json')); S8 = json.load(open(N8 + 'N008_stat.json'))
TRA = json.load(open('/home/claude/N004/agazat_forditas.json')); TRA['hu'] = {k: k for k in TRA['en']}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
CR = {'hu': '© 2026 Ferenczi László, CC BY 4.0', 'en': '© 2026 László Ferenczi, CC BY 4.0', 'de': '© 2026 László Ferenczi, CC BY 4.0', 'fr': '© 2026 László Ferenczi, CC BY 4.0'}
TIPT = {'hu': {}, 'en': {'pénzügy': 'finance', 'közlekedés': 'transport', 'szövetkezet': 'cooperative', 'ingatlan': 'real estate', 'ipar': 'industry', 'kereskedelem': 'trade', 'sajtó': 'press', 'egyéb': 'other'},
        'de': {'pénzügy': 'Finanzen', 'közlekedés': 'Verkehr', 'szövetkezet': 'Genossenschaft', 'ingatlan': 'Immobilien', 'ipar': 'Industrie', 'kereskedelem': 'Handel', 'sajtó': 'Presse', 'egyéb': 'sonstige'},
        'fr': {'pénzügy': 'finance', 'közlekedés': 'transport', 'szövetkezet': 'coopérative', 'ingatlan': 'immobilier', 'ipar': 'industrie', 'kereskedelem': 'commerce', 'sajtó': 'presse', 'egyéb': 'autre'}}
L = {
'hu': dict(a1='Legalább három cégnél jegyző személy\n(időablakonként)', a2='Cégek közötti erős kapcsolatok\n(közös jegyző, a véletlennél gyakrabban)', l2a='erős kapcsolat', l2b='ebből: csak az ablakban új jegyzők hordozzák',
           a3='Új jegyzők, akik belépésük után 3 éven belül\nlegalább három cégnél jegyeznek (%)', t1='A budapesti cégjegyzési háló 1920–1944 (BFL közjegyzői okiratok)', f1='Egy személy = név + lakcím; egy cég = egységesített cégazonosító. Sárga sáv: 1938–1942.',
           t2='Összefonódott cégek: a közös cégjegyzők legerősebb kapcsolatai', g2='{w}: {n} cég, {e} kapcsolat', pl='+ {k} cég', lg='cégtípus (névből)', f2='Csak a véletlennél erősebb kapcsolatok (hipergeometrikus próba, Bonferroni, α = 0,01). Felirat: a hat legnagyobb csoport legtöbb kapcsolatú cége.',
           b1='Mennyire tömörül egy ágazat önmagában?', bx='azonos ágazat a 10 legközelebbi szomszéd között, a véletlenhez képest', b2='Mely ágazatok települnek egymás mellé, és melyek kerülik egymást?', bc='hány évben (öt közül): kék = vonzás, piros = taszítás',
           t3='Ágazati együtt-telepedés Budapesten, 1917–1949 (telefonkönyvek, szaknévsorok)', f3='Együtt-telepedési hányados (CLQ), 10 legközelebbi szomszéd; szignifikancia: 199 véletlen címkecsere, p ≤ 0,01; vonzás: CLQ ≥ 1,25, taszítás: CLQ ≤ 0,8. Csak házszámpontos tételek.'),
'en': dict(a1='Persons signing for at least three firms\n(per window)', a2='Strong links between firms\n(shared signatory, more often than chance)', l2a='strong link', l2b='of which: carried only by signatories new in the window',
           a3='New signatories signing for at least three firms\nwithin 3 years of their first appearance (%)', t1='The Budapest company-signature network 1920–1944 (BFL notarial deeds)', f1='One person = name + address; one firm = harmonised firm identifier. Yellow band: 1938–1942.',
           t2='Interlocked firms: the strongest links through shared signatories', g2='{w}: {n} firms, {e} links', pl='+ {k} firms', lg='firm type (from name)', f2='Only links stronger than chance (hypergeometric test, Bonferroni, α = 0.01). Labels: the best-connected firm of the six largest groups.',
           b1='How strongly does a sector cluster with itself?', bx='same sector among the 10 nearest neighbours, relative to chance', b2='Which sectors settle next to each other, and which avoid each other?', bc='in how many years (of five): blue = attraction, red = repulsion',
           t3='Sectoral co-location in Budapest, 1917–1949 (phonebooks, classified directories)', f3='Co-location quotient (CLQ), 10 nearest neighbours; significance: 199 random label swaps, p ≤ 0.01; attraction: CLQ ≥ 1.25, repulsion: CLQ ≤ 0.8. House-number-accurate entries only.'),
'de': dict(a1='Personen, die für mindestens drei Firmen zeichnen\n(je Zeitfenster)', a2='Starke Verbindungen zwischen Firmen\n(gemeinsamer Zeichnungsberechtigter, häufiger als zufällig)', l2a='starke Verbindung', l2b='davon: nur von im Fenster neuen Zeichnern getragen',
           a3='Neue Zeichner, die innerhalb von 3 Jahren nach ihrem\nersten Auftreten für mindestens drei Firmen zeichnen (%)', t1='Das Budapester Netz der Firmenzeichnungen 1920–1944 (Notariatsurkunden des BFL)', f1='Eine Person = Name + Adresse; eine Firma = vereinheitlichte Firmenkennung. Gelbes Band: 1938–1942.',
           t2='Verflochtene Firmen: die stärksten Verbindungen über gemeinsame Zeichner', g2='{w}: {n} Firmen, {e} Verbindungen', pl='+ {k} Firmen', lg='Firmentyp (aus dem Namen)', f2='Nur Verbindungen, die stärker als zufällig sind (hypergeometrischer Test, Bonferroni, α = 0,01). Beschriftung: die am stärksten verbundene Firma der sechs größten Gruppen.',
           b1='Wie stark ballt sich eine Branche mit sich selbst?', bx='dieselbe Branche unter den 10 nächsten Nachbarn, relativ zum Zufall', b2='Welche Branchen siedeln nebeneinander, welche meiden sich?', bc='in wie vielen Jahren (von fünf): blau = Anziehung, rot = Abstoßung',
           t3='Branchen-Kolokation in Budapest, 1917–1949 (Telefonbücher, Branchenverzeichnisse)', f3='Kolokationsquotient (CLQ), 10 nächste Nachbarn; Signifikanz: 199 zufällige Vertauschungen, p ≤ 0,01; Anziehung: CLQ ≥ 1,25, Abstoßung: CLQ ≤ 0,8. Nur hausnummerngenaue Einträge.'),
'fr': dict(a1='Personnes signant pour au moins trois entreprises\n(par fenêtre)', a2='Liens forts entre entreprises\n(signataire commun, plus souvent que le hasard)', l2a='lien fort', l2b='dont : portés uniquement par des signataires nouveaux',
           a3='Nouveaux signataires signant pour au moins trois entreprises\ndans les 3 ans suivant leur première apparition (%)', t1='Le réseau des signatures d’entreprises à Budapest, 1920–1944 (actes notariés, BFL)', f1='Une personne = nom + adresse ; une entreprise = identifiant harmonisé. Bande jaune : 1938–1942.',
           t2='Entreprises imbriquées : les liens les plus forts par des signataires communs', g2='{w} : {n} entreprises, {e} liens', pl='+ {k} entreprises', lg='type d’entreprise (d’après le nom)', f2='Seuls les liens plus forts que le hasard (test hypergéométrique, Bonferroni, α = 0,01). Étiquettes : l’entreprise la mieux connectée des six plus grands groupes.',
           b1='Dans quelle mesure un secteur se regroupe-t-il avec lui-même ?', bx='même secteur parmi les 10 plus proches voisins, par rapport au hasard', b2='Quels secteurs s’installent côte à côte, lesquels s’évitent ?', bc='nombre d’années (sur cinq) : bleu = attraction, rouge = répulsion',
           t3='Co-localisation sectorielle à Budapest, 1917–1949 (annuaires, annuaires professionnels)', f3='Quotient de co-localisation (CLQ), 10 plus proches voisins ; signification : 199 permutations aléatoires, p ≤ 0,01 ; attraction : CLQ ≥ 1,25, répulsion : CLQ ≤ 0,8. Entrées géocodées au numéro uniquement.'),
}
W = ['1920–1924', '1925–1929', '1930–1934', '1935–1939', '1940–1944']
# gerinc-elrendezés egyszer, minden nyelvre azonos
sys.argv = ['x']; ns = {}; exec(open('/home/claude/N007/N007a_kozjegyzoi_halo_1920_1944.py', encoding='utf-8').read().split('ST = dict(rekord')[0], ns)
tip, CEG = ns['tip'], ns['CEG']
E = collections.defaultdict(list)
for r in csv.DictReader(open(N7 + 'N007_gerinc_elek.csv', encoding='utf-8'), delimiter=';'): E[r['ablak']].append((r['ceg_a'], r['ceg_b'], int(r['kozos_jegyzo'])))
LAY = {}
for w in ['1935–1939', '1940–1944']:
    nodes = sorted({x for a, b, _ in E[w] for x in (a, b)}); ix = {n: i for i, n in enumerate(nodes)}
    g = ig.Graph(n=len(nodes), edges=[(ix[a], ix[b]) for a, b, _ in E[w]]); import random; random.seed(7)
    LAY[w] = (nodes, ix, g, np.array(g.layout_fruchterman_reingold(niter=2000).coords))
COL = {'pénzügy': '#33415c', 'közlekedés': '#d1495b', 'szövetkezet': '#66a182', 'ingatlan': '#edae49', 'ipar': '#8d6a9f', 'kereskedelem': '#00798c', 'sajtó': '#a05195', 'egyéb': '#bbbbbb'}
RV = {'Gép-, vas- és fémipar': 'Gép- és fémipar', 'Mérnöki, műszaki és üzleti szolgáltatás': 'Mérnöki, üzleti szolg.', 'Élelmiszeripar és -kereskedelem': 'Élelmiszer', 'Elektromos ipar, rádió, telefon': 'Elektromos ipar', 'Bőr- és cipőipar': 'Bőr, cipő',
      'Kereskedelem (vegyes, nagy-, bizományi)': 'Kereskedelem', 'Mezőgazdaság, bánya, energia, nyersanyag': 'Bánya, energia', 'Oktatás, kultúra, egyház, egyesület': 'Oktatás, kultúra', 'Vendéglátás, szálloda, szórakozás': 'Vendéglátás', 'Papír, nyomda, sajtó, könyv': 'Nyomda, sajtó', 'Jog, közigazgatás, hatóság': 'Jog, közigazgatás', 'Építőipar, építőanyag': 'Építőipar'}
def sh(c, lg):
    t = TRA[lg][c] if lg != 'hu' else RV.get(c, c)
    return t if lg == 'hu' else t.split(',')[0].split(' (')[0]
E8 = [1917, 1929, 1936, 1947, 1949]
for lg, T in L.items():
    dec = (lambda x: x.replace('.', ',')) if lg in ('hu', 'de', 'fr') else (lambda x: x)
    # 1) idősor
    fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.9))
    axs[0].bar(W, [S7[w]['legalabb3_cegnel'] for w in W], color='#33415c'); axs[0].set_title(T['a1'], loc='left', fontsize=9)
    axs[1].bar(W, [S7[w]['gerinc_el'] for w in W], color='#33415c', label=T['l2a'])
    for i, w in enumerate(W):
        h = S7[w].get('gerinc_el_hordozoja')
        if h: axs[1].bar(w, h.get('uj', 0), color='#d1495b', label=T['l2b'] if i == 3 else None)
    axs[1].legend(fontsize=7, frameon=False, loc='upper left'); axs[1].set_title(T['a2'], loc='left', fontsize=9)
    Y = sorted(int(y) for y in S7['uj_jegyzok_evjarat']); v = [S7['uj_jegyzok_evjarat'][str(y)]['arany_harom'] * 100 for y in Y]
    axs[2].plot(Y, v, marker='o', ms=3, color='#d1495b'); axs[2].axvspan(1937.5, 1942.5, color='#edae49', alpha=0.25); axs[2].set_title(T['a3'], loc='left', fontsize=9)
    for a in axs:
        a.spines[['top', 'right']].set_visible(False)
        for t in a.get_xticklabels(): t.set_fontsize(7.5)
    fig.suptitle(T['t1'], x=0.01, ha='left', fontsize=10.5); fig.text(0.01, 0.005, T['f1'] + ' ' + CR[lg], fontsize=6.5, color='#666')
    fig.tight_layout(rect=(0, 0.03, 1, 0.9)); fig.savefig(IMG + f'cegjegyzes_halo_idosor_{lg}.png', dpi=170); plt.close(fig)
    # 2) gerinc
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.6))
    for ax, w in zip(axs, ['1935–1939', '1940–1944']):
        nodes, ix, g, xy = LAY[w]
        for a, b, wt in E[w]: ax.plot(*xy[[ix[a], ix[b]]].T, color='#999', lw=0.4 + 0.3 * wt, zorder=1)
        deg = np.array(g.degree()); ax.scatter(xy[:, 0], xy[:, 1], s=8 + 6 * deg, c=[COL[tip(n)] for n in nodes], edgecolor='white', lw=0.4, zorder=2)
        for c in sorted(g.connected_components(), key=len, reverse=True)[:6]:
            i = max(c, key=lambda j: deg[j]); cx, cy = xy[c].mean(0); r = np.ptp(xy[c][:, 1]) / 2 if len(c) > 1 else 0
            ax.annotate(f"{CEG[nodes[i]]['egyseges_nev'][:38]}\n{T['pl'].format(k=len(c) - 1)}", (cx, cy + r), fontsize=6.3, ha='center', va='bottom', xytext=(0, 6), textcoords='offset points',
                        color='#222', bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.85))
        ax.set_title(T['g2'].format(w=w, n=len(nodes), e=len(E[w])), loc='left', fontsize=9.5); ax.set_axis_off()
    for t, c in COL.items(): axs[1].scatter([], [], c=c, s=25, label=TIPT[lg].get(t, t))
    axs[1].legend(fontsize=7.5, frameon=False, loc='lower right', title=T['lg'], title_fontsize=7.5)
    fig.suptitle(T['t2'], x=0.01, ha='left', fontsize=10.5); fig.text(0.01, 0.005, T['f2'] + ' ' + CR[lg], fontsize=6.5, color='#666')
    fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(IMG + f'cegjegyzes_halo_gerinc_{lg}.png', dpi=170); plt.close(fig)
    # 3) együtt-telepedés
    O = pd.DataFrame({y: S8[f'teljes_{y}']['onvonzas'] for y in E8}).dropna(); O = O.loc[O.mean(axis=1).sort_values().index]
    ya = collections.defaultdict(set); yr = collections.defaultdict(set)
    for y in E8:
        for a, b, _ in S8[f'teljes_{y}']['vonzas']: ya[tuple(sorted((a, b)))].add(y)
        for a, b, _ in S8[f'teljes_{y}']['taszitas']: yr[tuple(sorted((a, b)))].add(y)
    cats = list(O.index)[::-1]; n = len(cats); M = np.zeros((n, n))
    for (a, b), s in ya.items():
        if a in cats and b in cats: M[cats.index(a), cats.index(b)] = M[cats.index(b), cats.index(a)] = len(s)
    for (a, b), s in yr.items():
        if a in cats and b in cats: M[cats.index(a), cats.index(b)] = M[cats.index(b), cats.index(a)] = -len(s)
    fig = plt.figure(figsize=(14, 6.6)); gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.25]); ax = fig.add_subplot(gs[0]); yy = np.arange(len(O))
    for i, (y, c) in enumerate(zip(E8, ['#bbbbbb', '#8d99ae', '#33415c', '#d1495b', '#edae49'])): ax.scatter(np.log2(O[y].clip(lower=0.5)), yy + (i - 2) * 0.12, s=18, color=c, label=str(y), zorder=3)
    ax.axvline(0, color='#666', lw=0.8); ax.set_yticks(yy); ax.set_yticklabels([TRA[lg][c] for c in O.index], fontsize=7.6)
    ax.set_xticks([0, 1, 2, 3]); ax.set_xticklabels(['1×', '2×', '4×', '8×']); ax.set_xlabel(T['bx']); ax.legend(fontsize=7, frameon=False, loc='lower right'); ax.set_title(T['b1'], loc='left', fontsize=9.5)
    ax2 = fig.add_subplot(gs[1]); im = ax2.imshow(M, cmap='RdBu', vmin=-5, vmax=5)
    ax2.set_xticks(range(n)); ax2.set_xticklabels([sh(c, lg) for c in cats], rotation=60, ha='right', fontsize=7); ax2.set_yticks(range(n)); ax2.set_yticklabels([sh(c, lg) for c in cats], fontsize=7)
    for i in range(n):
        for j in range(n):
            if M[i, j] and i != j: ax2.text(j, i, f'{int(abs(M[i, j]))}', ha='center', va='center', fontsize=6, color='white' if abs(M[i, j]) >= 3 else '#222')
    cb = fig.colorbar(im, ax=ax2, fraction=0.035, pad=0.02); cb.set_label(T['bc'], fontsize=7.5); ax2.set_title(T['b2'], loc='left', fontsize=9.5)
    fig.suptitle(T['t3'], x=0.01, ha='left', fontsize=11); fig.text(0.01, 0.005, T['f3'] + ' ' + CR[lg], fontsize=6.5, color='#666')
    fig.tight_layout(rect=(0, 0.03, 1, 0.94)); fig.savefig(IMG + f'agazati_egyutt_telepedes_{lg}.png', dpi=170); plt.close(fig)
print(sorted(os.listdir(IMG)))
