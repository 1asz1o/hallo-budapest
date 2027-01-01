# 280 – az Ipartopográfia 11 ábrájának újrarajzolása négy nyelven (hu, en, de, fr), a honlap panelszélességéhez
# (4,2 hüvelyk, legalább 9 pontos betű), ugyanazokból az adatokból és ugyanazokkal a számításokkal, mint az eredeti
# szkriptek (037_abrak.py, 038_dendrogramok.py, 054_kisvallalkozasok.py, 200k_abrak.py, 200l_abrak2.py).
# A cím, a forrás és a magyarázat a honlapon a képaláírásban áll, ezért a képen nincs főcím és forrássor.
# Használat (Claude Science cella a gépen): exec(open(<ez a fájl>).read()); rajzol_mind(KIMENET)
import os, csv, json, math, re, collections, textwrap, sqlite3
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
from scipy.cluster.hierarchy import linkage, fcluster, dendrogram

W = r'C:\Users\ffuk\Downloads\AI_BP_TELEFON'
J = lambda *p: os.path.join(W, *p)
ELO = J('03_kod', '280', 'elo_adat') + os.sep          # a honlap élő adatfájljai (térképalap, utcageometria)
ADAT20 = J('20_varosszerkezet', 'adat') + os.sep
SZEL = 4.2                                             # végső szélesség hüvelykben (panelszélesség)
DPI = 180
LANGS = ['hu', 'en', 'de', 'fr']
AGT = json.load(open(J('03_kod', '280', 'agt_forditas.json'), encoding='utf-8'))
TIPNEV = {
 'hu': ['Belső kereskedelmi–kisipari mag', 'Pénzügyi–irodai és budai lakóövezet', 'Közlekedési–faipari periféria', 'Építőanyag–vegyipari periféria', 'Jármű- és gépipari periféria', 'Fatelepek, építőanyag-ipar'],
 'en': ['Inner commercial–small-industry core', 'Financial–office and Buda residential zone', 'Transport–timber periphery', 'Building-material–chemical periphery', 'Vehicle and machine-industry periphery', 'Timber yards, building-material industry'],
 'de': ['Innerer Handels- und Kleingewerbekern', 'Finanz-, Büro- und Budaer Wohnzone', 'Verkehrs- und Holzperipherie', 'Baustoff- und Chemieperipherie', 'Fahrzeug- und Maschinenbau-Peripherie', 'Holzplätze, Baustoffindustrie'],
 'fr': ['Noyau central commerce–petite industrie', 'Zone financière–tertiaire et résidentielle de Buda', 'Périphérie transports–bois', 'Périphérie matériaux de construction–chimie', 'Périphérie des véhicules et de la mécanique', 'Chantiers de bois, industrie des matériaux de construction']}
TIPSZIN = ['#00c8e1', '#466abf', '#eb9247', '#8e8300', '#ab413e', '#83ca71']   # a honlap térképének típusszínei

def ag(s, L):  # ágazatnév a nyelven
    return s if L == 'hu' else AGT[L].get(s, s)
def nf(v, nd, L):  # tizedesjel: en pont, a többi vessző
    t = f'{v:.{nd}f}'
    return t if L == 'en' else t.replace('.', ',')
def intf(n, L):  # ezres tagolás
    t = f'{int(n):,}'
    return {'en': t, 'de': t.replace(',', '.'), 'hu': t.replace(',', '\u00a0'), 'fr': t.replace(',', '\u00a0')}[L]
def tord(s, n):
    return '\n'.join(textwrap.wrap(s, n, break_on_hyphens=False)) if len(s) > n else s
def romai(k, L):
    return k + '.' if L in ('hu', 'de') else k

def mentes(fig, path):
    fig.savefig(path, dpi=DPI, facecolor='white')     # pontosan SZEL hüvelyk széles (savefig.bbox = standard)
    try: check_figure(fig, path, final_width_in=SZEL, min_pt=9, pictures=False)
    except Exception as e: print('ellenőrzés:', type(e).__name__, e)
    plt.close(fig)

# ---------------- adatok ----------------
def adat37():
    R = list(csv.DictReader(open(J('07_szaknevsor', '037_BPTEL_1929_szaknevsor_tetelek.csv'), encoding='utf-8-sig'), delimiter=';'))
    return R

ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']

# ---------------- 1.1 ágazatok ----------------
T11 = {'hu': 'tételek száma', 'en': 'number of entries', 'de': 'Anzahl der Einträge', 'fr': 'nombre d’entrées'}
def abra11(R, L, out):
    c = collections.Counter(r['agazat'] for r in R); it = sorted(c.items(), key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(SZEL, 8.6), layout='constrained')
    y = np.arange(len(it)); ax.barh(y, [v for _, v in it], color='#2a78d6', height=0.68)
    ax.set_yticks(y, [tord(ag(k, L), 26) for k, _ in it])
    for i, (k, v) in enumerate(it): ax.text(v + 40, i, intf(v, L), va='center', fontsize=9, color='#333')
    ax.set_xlabel(T11[L]); ax.set_xlim(0, max(c.values()) * 1.3)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: intf(v, L)))
    ax.grid(axis='x', color='#e6e6e6', lw=0.6); ax.set_axisbelow(True); ax.margins(y=0.01)
    # Shows: 1.1 Ágazatok, 1929: vízszintes oszlopdiagram, ágazatonként a szaknévsori tételek száma; a legnagyobb a mérnöki, műszaki és üzleti szolgáltatás (3630 tétel).
    # Methods:
    # 1. Az 1929-es szaknévsor tételei (037_BPTEL_1929_szaknevsor_tetelek.csv), egy tétel = egy rovatbeli bejegyzés.
    # 2. Ágazatonként megszámoltuk a tételeket, a besorolatlanokat is; növekvő sorrend, a leggyakoribb felül.
    mentes(fig, f'{out}/037_abra1_agazatok_{L}.png')
    return dict(c.most_common())

# ---------------- 1.2 telephelyi hányados ----------------
T12 = {'hu': ('kerület (1929)', 'a városi átlag többszöröse', ['¼×', '½×', 'átlag', '2×', '4×']),
       'en': ('district (1929)', 'multiple of the city average', ['¼×', '½×', 'average', '2×', '4×']),
       'de': ('Bezirk (1929)', 'Vielfaches des Stadtdurchschnitts', ['¼×', '½×', 'Mittel', '2×', '4×']),
       'fr': ('arrondissement (1929)', 'multiple de la moyenne de la ville', ['¼×', '½×', 'moyenne', '2×', '4×'])}
def abra12(R, L, out):
    G = [dict(r, k=(r['geo_kerulet'] or r['kerulet'])) for r in R if (r['geo_kerulet'] or r['kerulet']) in ROM]
    secs = [k for k, _ in sorted(collections.Counter(r['agazat'] for r in G).items(), key=lambda x: -x[1]) if k not in ('Besorolatlan',)]
    tot = len(G); kt = collections.Counter(r['k'] for r in G); st = collections.Counter(r['agazat'] for r in G); ks = collections.Counter((r['agazat'], r['k']) for r in G)
    M = np.array([[math.log2(((ks[(s, k)] + 0.5) / kt[k]) / (st[s] / tot)) for k in ROM] for s in secs])
    cm = LinearSegmentedColormap.from_list('d', ['#1c5cab', '#86b6ef', '#f0efec', '#f2a27f', '#c4471a'])
    fig, ax = plt.subplots(figsize=(SZEL, 8.9), layout='constrained')
    im = ax.imshow(M, cmap=cm, vmin=-2, vmax=2, aspect='auto')
    ax.set_xticks(range(len(ROM)), [romai(k, L) for k in ROM]); ax.set_yticks(range(len(secs)), [tord(ag(s, L), 24) for s in secs])
    ax.xaxis.tick_top(); ax.xaxis.set_label_position('top'); ax.set_xlabel(T12[L][0]); ax.tick_params(length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    for i in range(len(secs)):
        for j in range(len(ROM)):
            v = 2 ** M[i, j]
            if v >= 1.5 or v <= 0.5: ax.text(j, i, nf(v, 1, L), ha='center', va='center', fontsize=9, color='white' if abs(M[i, j]) > 1.3 else '#222')
    cb = fig.colorbar(im, ax=ax, orientation='horizontal', fraction=0.035, pad=0.02, ticks=[-2, -1, 0, 1, 2])
    cb.ax.set_xticklabels(T12[L][2]); cb.outline.set_visible(False); cb.set_label(T12[L][1])
    # Shows: 1.2 Telephelyi hányados, 1929: hőtérkép, sorok az ágazatok, oszlopok az I–X. kerület; piros felülreprezentált, kék alulreprezentált, a szám 1,5 felett vagy 0,5 alatt látszik.
    # Methods:
    # 1. Az 1929-es szaknévsor tételei, amelyek kerülete (földrajzi vagy a forrásban álló) az I–X. kerület egyike.
    # 2. Cellánként: az ágazat aránya a kerületben (+0,5 simítással) osztva a városi arányával (telephelyi hányados).
    # 3. Színskála a hányados kettes alapú logaritmusán, ¼× és 4× között levágva; besorolatlanok nélkül.
    mentes(fig, f'{out}/037_abra2_telephelyi_hanyados_{L}.png')
    return {s: {k: round(2 ** M[i, j], 2) for j, k in enumerate(ROM)} for i, s in enumerate(secs)}, tot

# ---------------- 1.3 cellák dendrogramja + térkép ----------------
T13 = {'hu': ('A) Az 500 m-es cellák összevonási fája', 'B) Hat övezettípus (legalább 30 tétel/cella)', 'vágás: 6 típus', 'cella'),
       'en': ('A) Merging tree of the 500 m cells', 'B) Six zone types (at least 30 entries per cell)', 'cut: 6 types', 'cells'),
       'de': ('A) Vereinigungsbaum der 500-m-Zellen', 'B) Sechs Zonentypen (mindestens 30 Einträge je Zelle)', 'Schnitt: 6 Typen', 'Zellen'),
       'fr': ('A) Arbre de regroupement des cellules de 500 m', 'B) Six types de zones (au moins 30 entrées par cellule)', 'coupe : 6 types', 'cellules')}
LAT0 = 47.5; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def cella(r, m): return (int((r['x'] - 18.9) * KX // m), int((r['y'] - 47.35) * KY // m))
def adat38(R):
    R = [dict(r) for r in R if r['geo_lat']]
    for r in R: r['x'] = float(r['geo_lon']); r['y'] = float(r['geo_lat'])
    SEC = [s for s, _ in collections.Counter(r['agazat'] for r in R).most_common() if s != 'Besorolatlan']
    C = collections.defaultdict(collections.Counter)
    for r in R:
        if r['agazat'] != 'Besorolatlan': C[cella(r, 500)][r['agazat']] += 1
    cells = [c for c, v in C.items() if sum(v.values()) >= 30]
    X = np.array([[C[c][s] for s in SEC] for c in cells], float); X = np.sqrt(X / X.sum(1, keepdims=True))
    Z = linkage(X, 'ward'); lab = fcluster(Z, 6, 'maxclust')
    tot = np.array([sum(C[c][s] for c in cells) for s in SEC], float); tot /= tot.sum(); prof = {}
    for k in range(1, 7):
        m = np.array([[C[c][s] for s in SEC] for c, l in zip(cells, lab) if l == k], float).sum(0); m /= m.sum(); lq = m / tot
        prof[k] = dict(cellak=int((lab == k).sum()), tetelek=int(sum(sum(C[c].values()) for c, l in zip(cells, lab) if l == k)), jellemzo=[(SEC[i], round(float(lq[i]), 2)) for i in np.argsort(-lq)[:4]])
    order = sorted(prof, key=lambda k: -prof[k]['tetelek']); ren = {k: i for i, k in enumerate(order)}
    lab2 = np.array([ren[l] for l in lab])
    return dict(R=R, SEC=SEC, C=C, cells=cells, Z=Z, lab2=lab2, prof=prof, order=order, ren=ren)

def abra13(D, L, out):
    Z, lab2, cells, R = D['Z'], D['lab2'], D['cells'], D['R']
    fig = plt.figure(figsize=(SZEL, 9.0), layout='constrained'); gs = fig.add_gridspec(3, 1, height_ratios=[1.0, 1.7, 1.05])
    a1 = fig.add_subplot(gs[0]); n = len(cells); memb = {i: {int(lab2[i])} for i in range(n)}
    for j, z in enumerate(Z): memb[n + j] = memb[int(z[0])] | memb[int(z[1])]
    dA = dendrogram(Z, ax=a1, no_labels=True, link_color_func=lambda i: TIPSZIN[next(iter(memb[i]))] if len(memb[i]) == 1 else '#8a8a8a')
    lv = [int(lab2[i]) for i in dA['leaves']]; st = 0
    for j in range(1, len(lv) + 1):
        if j == len(lv) or lv[j] != lv[st]:
            x0, x1 = 5 + 10 * st, 5 + 10 * (j - 1); t = lv[st]
            a1.plot([x0 - 4, x1 + 4], [-0.06, -0.06], color=TIPSZIN[t], lw=6, solid_capstyle='butt', clip_on=False, transform=a1.get_xaxis_transform())
            if x1 - x0 >= 60: a1.text((x0 + x1) / 2, -0.13, f'{t + 1}.', ha='center', va='top', fontsize=9, transform=a1.get_xaxis_transform())
            st = j
    cut = Z[-5, 2]; a1.axhline(cut, color='#c4471a', lw=1, ls='--'); a1.text(a1.get_xlim()[1], cut, T13[L][2], ha='right', va='bottom', fontsize=9, color='#c4471a')
    a1.set_yticks([]); [s.set_visible(False) for s in a1.spines.values()]; a1.set_title(T13[L][0], loc='left', fontsize=10)
    a2 = fig.add_subplot(gs[1])
    KERb = json.load(open(ELO + 'keruletek_1929_becsult.json', encoding='utf-8')); DUNA = json.load(open(ELO + 'duna.json', encoding='utf-8'))
    for f in DUNA['features']:
        for p_ in poly(f['geometry']): a2.add_collection(PolyCollection([p_], facecolor='#cfe0ea', edgecolor='none', zorder=0))
    for f in KERb['features']:
        for p_ in poly(f['geometry']): a2.add_collection(PolyCollection([p_], facecolor='none', edgecolor='#9a9a9a', linewidth=0.3, zorder=3))
    for (cx, cy), l in zip(cells, lab2):
        x0 = 18.9 + cx * 500 / KX; y0 = 47.35 + cy * 500 / KY
        a2.add_patch(Rectangle((x0, y0), 500 / KX, 500 / KY, color=TIPSZIN[l], alpha=0.92, lw=0.5, ec='white', zorder=2))
    a2.set_xlim(18.97, 19.19); a2.set_ylim(47.44, 47.575); a2.set_aspect(1 / math.cos(math.radians(LAT0)))
    a2.set_xticks([]); a2.set_yticks([]); [s.set_visible(False) for s in a2.spines.values()]; a2.set_title(T13[L][1], loc='left', fontsize=10)
    a3 = fig.add_subplot(gs[2]); a3.axis('off'); h = []
    for k in D['order']:
        i = D['ren'][k]; p = D['prof'][k]
        jj = ', '.join(f'{ag(s, L).split(",")[0]} {nf(v, 1, L)}×' for s, v in p['jellemzo'][:2])
        h.append(Patch(color=TIPSZIN[i], label=tord(f'{i + 1}. {TIPNEV[L][i]} ({p["cellak"]} {T13[L][3]}){" :" if L == "fr" else ":"} {jj}', 46)))
    a3.legend(handles=h, loc='upper left', frameon=False, fontsize=9, handlelength=1.2, borderaxespad=0)
    # Shows: 1.3 Övezettípusok, 1929: fent az 500 m-es cellák összevonási fája a hat típusra vágással, középen a cellák térképe típusszínnel, lent a típusok jellemző ágazatai.
    # Methods:
    # 1. Az 1929-es szaknévsor földrajzilag azonosított tételei 500 m-es rácscellákba; a cellák, ahol legalább 30 besorolt tétel van.
    # 2. Cellánként az ágazati arányok négyzetgyöke (Hellinger-alak), Ward-féle összevonás, vágás hat csoportra; a csoportok tételszám szerint számozva.
    # 3. A jelmagyarázatban a két legjellemzőbb ágazat: arányuk a típusban osztva az arányukkal az összes cellában.
    mentes(fig, f'{out}/038_abra1_cellak_dendrogram_terkep_{L}.png')
    return [dict(id=D['ren'][k] + 1, **D['prof'][k]) for k in D['order']]

# ---------------- 1.4 rovatok dendrogramja ----------------
BNAME = {'hu': ['Belső kereskedelmi negyed', 'Szabadfoglalkozásúak', 'Tőzsde és gabona', 'Közlekedési tengelyek', 'Vegyes középső gyűrű', 'Lakónegyedi szolgáltatások I.', 'Kreatív és irodai', 'Lakónegyedi szolgáltatások II.'],
         'en': ['Inner commercial quarter', 'Liberal professions', 'Stock exchange and grain', 'Transport axes', 'Mixed middle ring', 'Residential services I', 'Creative and office', 'Residential services II'],
         'de': ['Innerer Handelsbezirk', 'Freie Berufe', 'Börse und Getreide', 'Verkehrsachsen', 'Gemischter mittlerer Ring', 'Wohnviertel-Dienste I', 'Kreativ und Büro', 'Wohnviertel-Dienste II'],
         'fr': ['Quartier commerçant central', 'Professions libérales', 'Bourse et céréales', 'Axes de transport', 'Anneau intermédiaire mixte', 'Services de quartier I', 'Créatif et bureaux', 'Services de quartier II']}
T14 = {'hu': ('összevonási távolság (Ward)', 'vágás: 8 csoport'), 'en': ('merging distance (Ward)', 'cut: 8 groups'),
       'de': ('Vereinigungsabstand (Ward)', 'Schnitt: 8 Gruppen'), 'fr': ('distance de fusion (Ward)', 'coupe : 8 groupes')}
PAL8 = ['#4e79a7', '#f28e2b', '#59a14f', '#e15759', '#b07aa1', '#9c755f', '#edc948', '#76b7b2']
def adat14(D):
    F = [r for r in D['R'] if not r['rovat_ellenorizendo']]
    cnt = collections.Counter(r['fo_rovat'] for r in F)
    rov = [k for k, v in cnt.items() if v >= 60 and len(k) >= 4 and not re.search(r'[A-ZÁÉ]{2,}\s|LL|-$|^És ', k)]
    cc = collections.Counter(cella(r, 1000) for r in F); cl = sorted(c for c, v in cc.items() if v >= 20); ix = {c: i for i, c in enumerate(cl)}
    M = np.zeros((len(rov), len(cl))); ri = {k: i for i, k in enumerate(rov)}
    for r in F:
        c = cella(r, 1000)
        if r['fo_rovat'] in ri and c in ix: M[ri[r['fo_rovat']], ix[c]] += 1
    tot = np.array([cc[c] for c in cl], float)
    P = (M + 0.5) / (M.sum(1, keepdims=True) + 0.5 * len(cl)); Q = tot / tot.sum(); Lm = np.log(P / Q)
    Lz = (Lm - Lm.mean(1, keepdims=True)) / Lm.std(1, keepdims=True); Z2 = linkage(Lz, 'ward'); g = fcluster(Z2, 8, 'maxclust')
    def med_d(ks):
        return float(np.median([math.hypot((r['x'] - 19.0548) * KX, (r['y'] - 47.4977) * KY) / 1000 for r in F if r['fo_rovat'] in ks]))
    gm = {l: med_d({k for k, x in zip(rov, g) if x == l}) for l in set(g)}
    gord = {l: i for i, l in enumerate(sorted(gm, key=gm.get))}
    return dict(rov=rov, cnt=cnt, Z2=Z2, g=g, gord=gord, thr=Z2[-7, 2], gm=gm)

def abra14(E, L, out):
    rov, cnt, Z2, g, gord = E['rov'], E['cnt'], E['Z2'], E['g'], E['gord']
    n2 = len(rov); mb = {i: {gord[int(g[i])]} for i in range(n2)}
    for j, z in enumerate(Z2): mb[n2 + j] = mb[int(z[0])] | mb[int(z[1])]
    fig, ax = plt.subplots(figsize=(SZEL, 14.8), layout='constrained')
    dB = dendrogram(Z2, ax=ax, orientation='left', labels=[f'{(k if len(k) <= 27 else k[:26] + "…")} ({cnt[k]})' for k in rov],
                    link_color_func=lambda i: PAL8[next(iter(mb[i]))] if len(mb[i]) == 1 else '#9a9a9a', leaf_font_size=9)
    ax.axvline(E['thr'], color='#c4471a', lw=1, ls='--'); ax.text(E['thr'], 1.0, ' ' + T14[L][1], transform=ax.get_xaxis_transform(), fontsize=9, color='#c4471a', va='bottom', ha='left')
    lv = [gord[int(g[i])] for i in dB['leaves']]; st = 0
    for j in range(1, len(lv) + 1):
        if j == len(lv) or lv[j] != lv[st]:
            y0, y1 = 5 + 10 * st, 5 + 10 * (j - 1); t = lv[st]
            ax.plot([1.012, 1.012], [y0 - 4, y1 + 4], transform=ax.get_yaxis_transform(), color=PAL8[t], lw=5, solid_capstyle='butt', clip_on=False)
            st = j
    ax.tick_params(axis='y', length=0, pad=9); ax.set_xticks([]); ax.set_xlabel(T14[L][0])
    ax.spines[['top', 'right', 'left', 'bottom']].set_visible(False)
    h = [Patch(color=PAL8[t], label=f'{t + 1}. {BNAME[L][t]}') for t in range(8)]
    fig.legend(handles=h, loc='outside lower left', ncol=1, frameon=False, fontsize=9, handlelength=1.2)
    # Shows: 1.4 Rovatok együttállása, 1929: vízszintes összevonási fa 70 rovattal, nyolc színes csoport (a számozás a Deák tértől mért medián távolság szerint), szaggatott vonal: vágás nyolc csoportra.
    # Methods:
    # 1. Az 1929-es szaknévsor nem ellenőrizendő tételei; a legalább 60 tételes rovatok, az 1 km-es cellák, ahol legalább 20 tétel van.
    # 2. Rovatonként és cellánként a telephelyi hányados logaritmusa (+0,5 simítással), soronként standardizálva.
    # 3. Ward-féle összevonás, vágás 8 csoportra; a csoportok sorszáma a tételeik Deák tértől mért medián távolsága szerint nő.
    mentes(fig, f'{out}/038_abra2_rovatok_dendrogram_{L}.png')
    return dict(n_rovat=len(rov), csoport_median_km={BNAME['hu'][gord[l]]: round(v, 2) for l, v in E['gm'].items()})

# ---------------- 1.5 kerületek dendrogramja ----------------
T15 = {'hu': 'összevonási távolság (Ward)', 'en': 'merging distance (Ward)', 'de': 'Vereinigungsabstand (Ward)', 'fr': 'distance de fusion (Ward)'}
def abra15(D, L, out):
    KC = collections.defaultdict(collections.Counter)
    for r in D['R']:
        k = r['geo_kerulet'] or r['kerulet']
        if k in ROM and r['agazat'] != 'Besorolatlan': KC[k][r['agazat']] += 1
    X3 = np.array([[KC[k][s] for s in D['SEC']] for k in ROM], float); X3 = np.sqrt(X3 / X3.sum(1, keepdims=True)); Z3 = linkage(X3, 'ward')
    fig, ax = plt.subplots(figsize=(SZEL, 2.9), layout='constrained')
    dendrogram(Z3, ax=ax, labels=[romai(k, L) for k in ROM], color_threshold=0, above_threshold_color='#4e79a7', leaf_font_size=10, leaf_rotation=0)
    ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.set_ylabel(T15[L])
    # Shows: 1.5 Kerületek rokonsága, 1929: összevonási fa az I–X. kerülettel; az alacsonyan összekapcsolódó kerületek ágazati összetétele hasonló.
    # Methods:
    # 1. Az 1929-es szaknévsor besorolt tételei kerületenként (földrajzi vagy a forrásban álló kerület).
    # 2. Az ágazati arányok négyzetgyöke (Hellinger-alak), Ward-féle összevonás.
    mentes(fig, f'{out}/038_abra3_keruletek_dendrogram_{L}.png')
    return [[ROM[int(a)] if a < 10 else f'#{int(a)}' for a in z[:2]] + [round(float(z[2]), 3)] for z in Z3]

# ---------------- 3.2–3.4 kisvállalkozások a nagyvállalatok körül ----------------
IND = ['Gép-, vas- és fémipar', 'Építőipar, építőanyag', 'Textil, ruházat, divat', 'Élelmiszeripar és -kereskedelem', 'Vegyipar, olaj, festék', 'Fa- és bútoripar', 'Elektromos ipar, rádió, telefon', 'Bőr- és cipőipar', 'Papír, nyomda, sajtó, könyv', 'Közlekedés, jármű, szállítás']
def adat54():
    import pandas as pd, geopandas as gpd
    from scipy.spatial import cKDTree
    con = sqlite3.connect(J('11_adatbazis', '048_hallo_budapest_1929-1933.gpkg'))
    T = pd.read_sql("select tetel_id,forras_id,tipus,nev,jelleg,kerulet,utca,hazszam,elofizeto_tipus,agazat,rovatok,lat,lon,geo_pontossag from tetel", con); con.close()
    SZ = T[(T.forras_id == 'TK1929SZ') & T.lat.notna()].copy(); txt = (SZ.nev.fillna('') + ' ' + SZ.jelleg.fillna('')).str.lower()
    CORP = r'r\.?\s?-?t\.|\brt\b|részvénytársaság|r\.-t|\bkft|bank\b|takarékpénztár|szövetkezet|társaság|\bbt\b|és tsa|és társa'
    PLANT = r'gyár|gyar\b|művek|müvek|malom|serfőz|hajógyár|öntöde|téglagyár|cementgyár|fűrésztelep|gőzfűrész|szeszgyár|vágóhíd|telep\b|üzem'
    SZ['corp'] = txt.str.contains(CORP); SZ['plant'] = txt.str.contains(PLANT)
    anch = SZ[SZ.corp & SZ.plant & SZ.agazat.isin(IND) & ~SZ.kerulet.isin(['IV', 'V'])].copy()
    anch['k'] = anch.lat.round(4).astype(str) + anch.lon.round(4).astype(str); anch = anch.drop_duplicates('k')
    small = SZ[~SZ.corp & ~SZ.plant & (SZ.agazat != '')].copy()
    g_ = lambda d: gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(d.lon, d.lat), crs=4326).to_crs(23700)
    A0 = g_(anch); S = g_(small); sx = np.c_[S.geometry.x, S.geometry.y]
    dens = cKDTree(sx).query_ball_point(np.c_[A0.geometry.x, A0.geometry.y], 400, return_length=True)
    A0['tipus'] = np.where(dens >= 150, 'belso', 'kulso')
    out = {}
    for MODE in ['kulso', 'belso']:
        A = A0[A0.tipus == MODE].copy(); ax_ = np.c_[A.geometry.x, A.geometry.y]; rows = []
        for a_ in IND:
            a = A[A.agazat == a_]
            if len(a) < 4: continue
            d, _ = cKDTree(np.c_[a.geometry.x, a.geometry.y]).query(sx, k=1); inner = d <= 400; ring = (d > 400) & (d <= 1500); p0 = inner.sum() / max(inner.sum() + ring.sum(), 1)
            for sag, sub in S.groupby('agazat'):
                idx = S.index.get_indexer(sub.index); k = int(inner[idx].sum()); n = int(k + ring[idx].sum())
                if n < 15: continue
                rows.append(dict(horgony=a_, horgony_n=len(a), kis_agazat=sag, belso=k, gyuru=n - k, lift=round((k / n) / p0, 2), z=round((k - n * p0) / math.sqrt(n * p0 * (1 - p0)), 1)))
        MX = pd.DataFrame(rows)
        tr_s = cKDTree(sx); cnt = []; city = S.agazat.value_counts(normalize=True)
        for i, r in enumerate(A.itertuples()):
            ids = tr_s.query_ball_point(ax_[i], 400)
            if len(ids) < 25: continue
            sh = S.iloc[ids].agazat.value_counts(normalize=True)
            cnt.append(dict(nev=r.nev, agazat=r.agazat, kerulet=r.kerulet, n400=len(ids), azonos_agazat_lq=round(float(sh.get(r.agazat, 0) / city.get(r.agazat, 1e-9)), 2), x=ax_[i][0], y=ax_[i][1]))
        out[MODE] = dict(A=A, MX=MX, CN=pd.DataFrame(cnt).sort_values('azonos_agazat_lq', ascending=False))
    out['S'] = S; out['sx'] = sx; out['tr_s'] = cKDTree(sx)
    return out

T32 = {'hu': ('a kisvállalkozás ágazata', 'a nagyvállalat ágazata (db)', 'eltérés szórásegységben (z): 400 m-es kör a 400–1500 m-es gyűrűhöz képest'),
       'en': ('sector of the small business', 'sector of the large firm (n)', 'deviation in standard units (z): 400 m circle vs 400–1500 m ring'),
       'de': ('Branche des Kleinbetriebs', 'Branche des Großunternehmens (Anzahl)', 'Abweichung in Standardeinheiten (z): 400-m-Kreis gegenüber Ring 400–1500 m'),
       'fr': ('secteur de la petite entreprise', 'secteur de la grande entreprise (nombre)', 'écart en unités d’écart-type (z) : cercle de 400 m par rapport à l’anneau 400–1 500 m')}
def abra32(K, MODE, L, out):
    MX = K[MODE]['MX']
    P = MX.pivot(index='horgony', columns='kis_agazat', values='z'); Lf = MX.pivot(index='horgony', columns='kis_agazat', values='lift')
    P = P.loc[[a for a in IND if a in P.index]]; cols = [c for c in P.columns if MX[MX.kis_agazat == c].belso.sum() >= 40]; P = P[cols]; Lf = Lf.loc[P.index, cols]
    Pt, Lt = P.T, Lf.T   # sorok: kisvállalkozás ágazata, oszlopok: nagyvállalat ágazata
    hn = {a: int(MX[MX.horgony == a].horgony_n.iloc[0]) for a in P.index}
    fig, ax = plt.subplots(figsize=(SZEL, 0.43 * len(cols) + 3.8), layout='constrained')
    im = ax.imshow(Pt.clip(-6, 6).values, cmap='RdBu_r', vmin=-6, vmax=6, aspect='auto')
    ax.set_yticks(range(len(cols)), [tord(ag(c, L), 25) for c in cols])
    ax.set_xticks(range(len(P.index)), [ag(a, L) + f' ({hn[a]})' for a in P.index], rotation=90)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    for i in range(Pt.shape[0]):
        for j in range(Pt.shape[1]):
            v = Pt.iloc[i, j]
            if v == v and abs(v) >= 2: ax.text(j, i, nf(Lt.iloc[i, j], 1, L), ha='center', va='center', fontsize=9, color='white' if abs(v) > 4.5 else '#222')
    cb = fig.colorbar(im, ax=ax, orientation='horizontal', fraction=0.04, pad=0.03, ticks=[-6, -4, -2, 0, 2, 4, 6])
    cb.ax.set_xticklabels([nf(t, 0, L).replace('-', '−') for t in [-6, -4, -2, 0, 2, 4, 6]]); cb.outline.set_visible(False); cb.set_label(tord(T32[L][2], 34))
    ax.set_ylabel(T32[L][0]); ax.set_xlabel(tord(T32[L][1], 26), loc='right'); ax.xaxis.set_label_position('top')
    # Shows: 3.2/3.4 Kisvállalkozások a nagyvállalatok körül, 1929: hőtérkép, sorok a kisvállalkozások, oszlopok a nagyvállalatok ágazatai; piros: a 400 m-es körben gyakoribb, kék: ritkább; a szám a gyakorisági arány, ahol |z| ≥ 2.
    # Methods:
    # 1. 1929-es szaknévsor: nagyvállalat = társas forma + gyár/művek/malom stb., a IV–V. kerület nélkül; kisvállalkozás = nem társas forma.
    # 2. A nagyvállalatok a 400 m-en belüli kisvállalkozások száma szerint külső (150 alatt) és belső (legalább 150) csoportba.
    # 3. Ágazatpáronként a kisvállalkozások aránya a legközelebbi nagyvállalat 400 m-es körében a 400–1500 m-es gyűrűhöz képest: gyakorisági arány és z-érték.
    # 4. Csak a legalább 4 nagyvállalatos ágazatok és a körben összesen legalább 40 tételt adó kisvállalkozási ágazatok; z ±6-nál levágva.
    mentes(fig, f'{out}/054_abra1_nagyuzem_kornyezet_{MODE}_{L}.png')
    return MX.to_dict('records')

MAK = {'Gép-, vas- és fémipar': '#e15759', 'Építőipar, építőanyag': '#f28e2b', 'Fa- és bútoripar': '#b07aa1', 'Közlekedés, jármű, szállítás': '#4e79a7', 'Élelmiszeripar és -kereskedelem': '#59a14f',
       'Textil, ruházat, divat': '#76b7b2', 'Kereskedelem (vegyes, nagy-, bizományi)': '#edc948', 'Vegyipar, olaj, festék': '#9c755f'}
T33 = {'hu': ('{k}. ker. · n = {n} · {lq}×', 'egyéb ágazat', 'nagyüzem'),
       'en': ('district {k} · n = {n} · {lq}×', 'other sector', 'large plant'),
       'de': ('{k}. Bezirk · n = {n} · {lq}×', 'andere Branche', 'Großbetrieb'),
       'fr': ('{k}e arr. · n = {n} · {lq}×', 'autre secteur', 'grande usine')}
def abra33(K, L, out):
    CN = K['kulso']['CN']; S = K['S']; tr_s = K['tr_s']; pick = []
    for r in CN.sort_values(['azonos_agazat_lq', 'n400'], ascending=False).itertuples():
        if all(math.hypot(r.x - q.x, r.y - q.y) > 1500 for q in pick) and r.n400 >= 30: pick.append(r)
        if len(pick) == 6: break
    fig, axs = plt.subplots(3, 2, figsize=(SZEL, 10.4), layout='constrained')
    for axx, r in zip(axs.flat, pick):
        sub = S.iloc[tr_s.query_ball_point([r.x, r.y], 700)]
        for a_, d in sub.groupby('agazat'): axx.scatter(d.geometry.x - r.x, d.geometry.y - r.y, s=7, color=MAK.get(a_, '#cfcfcf'), alpha=.9, lw=0)
        axx.add_patch(plt.Circle((0, 0), 400, fill=False, ls='--', lw=.8, color='#555'))
        axx.scatter([0], [0], marker='*', s=150, color=MAK.get(r.agazat, '#333'), edgecolor='black', lw=.7, zorder=5)
        nm = re.sub(r'\s+', ' ', r.nev).strip()
        axx.set_title('\n'.join(textwrap.wrap(nm, 26)[:2]) + '\n' + T33[L][0].format(k=romai(r.kerulet, 'en'), n=r.n400, lq=nf(r.azonos_agazat_lq, 2, L)), fontsize=9, loc='left')
        axx.set_xlim(-720, 720); axx.set_ylim(-720, 720); axx.set_aspect('equal'); axx.set_xticks([]); axx.set_yticks([])
        for s_ in axx.spines.values(): s_.set_color('#ddd')
    h = [Line2D([0], [0], marker='o', color='w', markerfacecolor=c, ms=7, label=tord(ag(k, L), 24)) for k, c in MAK.items()] + \
        [Line2D([0], [0], marker='o', color='w', markerfacecolor='#cfcfcf', ms=7, label=T33[L][1]), Line2D([0], [0], marker='*', color='w', markerfacecolor='#999', markeredgecolor='k', ms=12, label=T33[L][2])]
    fig.legend(handles=h, loc='outside lower center', ncol=2, frameon=False, fontsize=9)
    # Shows: 3.3 Kisvállalkozások hat nagyüzem környezetében, 1929: hat kis térkép (700 m-es kivágat), pontok a kisvállalkozások ágazat szerint, csillag a nagyüzem, szaggatott kör 400 m.
    # Methods:
    # 1. A külső nagyüzemek (kevesebb mint 150 kisvállalkozás 400 m-en belül), amelyek körül legalább 25 kisvállalkozás van.
    # 2. Rangsor a saját ágazat helyi arányának és a városi aránynak a hányadosa szerint; a hat legerősebb, legalább 30 kisvállalkozással, egymástól legalább 1,5 km-re.
    # 3. EOV-koordináták, a nagyüzemhez viszonyítva; a cégnevek a forrás (gépi szövegfelismerés) szerint.
    mentes(fig, f'{out}/054_abra2_konstellaciok_{L}.png')
    return [(re.sub(r'\s+', ' ', r.nev)[:45], r.kerulet, r.n400, r.azonos_agazat_lq) for r in pick]

# ---------------- 4.1–4.3 a tíz idősík ----------------
def poly(g): return [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
def alap(ax, KER, DUNA, ext=(18.97, 19.19, 47.42, 47.58)):
    for f in DUNA['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='#cfe0ea', edgecolor='none', zorder=0))
    for f in KER['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='none', edgecolor='#8a8a8a', linewidth=0.3, zorder=3))
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect(1 / 0.6755); ax.axis('off')
DIV = ['#2c6aa0', '#7fb0d6', '#cfe1ee', '#e6e6e6', '#f6d0a8', '#e8935a', '#b8501f']
T41 = {'hu': (['1. tengely\nkék: irodai–hivatali utcák\nnarancs: ruházati–kereskedelmi utcák', '2. tengely\nkék: belvárosi üzleti mag\nnarancs: lakónegyedi termelő és ellátó utcák'],
              ['erősen kék', 'kék', 'enyhén kék', 'semleges', 'enyhén narancs', 'narancs', 'erősen narancs'], 'hely a tengelyen (főkomponens-pontszám)'),
       'en': (['Axis 1\nblue: office and administrative streets\norange: clothing and retail streets', 'Axis 2\nblue: inner-city business core\norange: residential production and supply streets'],
              ['strongly blue', 'blue', 'slightly blue', 'neutral', 'slightly orange', 'orange', 'strongly orange'], 'position on the axis (principal-component score)'),
       'de': (['Achse 1\nblau: Büro- und Verwaltungsstraßen\norange: Bekleidungs- und Handelsstraßen', 'Achse 2\nblau: innerstädtischer Geschäftskern\norange: Wohnstraßen mit Produktion und Versorgung'],
              ['stark blau', 'blau', 'leicht blau', 'neutral', 'leicht orange', 'orange', 'stark orange'], 'Lage auf der Achse (Hauptkomponentenwert)'),
       'fr': (['Axe 1\nbleu : rues de bureaux et d’administration\norange : rues d’habillement et de commerce', 'Axe 2\nbleu : noyau d’affaires central\norange : rues résidentielles de production et d’approvisionnement'],
              ['fortement bleu', 'bleu', 'légèrement bleu', 'neutre', 'légèrement orange', 'orange', 'fortement orange'], 'position sur l’axe (score en composante principale)')}
def abra41(L, out):
    KER = json.load(open(ELO + 'keruletek_1936.json', encoding='utf-8')); DUNA = json.load(open(ELO + 'duna.json', encoding='utf-8'))
    GEOM = {f['properties']['utca']: f['geometry'] for f in json.load(open(ELO + 'utca_jelleg.json', encoding='utf-8'))['features']}
    rows = [dict(ev=int(r['ev']), u=r['utca'], pc=[float(r['tengely1']), float(r['tengely2'])]) for r in csv.DictReader(open(ADAT20 + '200c_utcak_pontszamok.csv', encoding='utf-8-sig'))]
    segs = lambda g: g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    LEP = {}
    for i in (0, 1):
        v = np.array([r['pc'][i] for r in rows]); q = np.quantile(np.abs(v), [0.25, 0.5, 0.8]); LEP[i] = [-q[2], -q[1], -q[0], q[0], q[1], q[2]]
    lab = lambda v, lep: next((i for i, t in enumerate(lep) if v < t), len(lep))
    EVS = [1917, 1929, 1947, 1950]; nincs = collections.Counter()
    fig = plt.figure(figsize=(SZEL, 11.0), layout='constrained'); gs = fig.add_gridspec(5, 2, height_ratios=[1, 1, 1, 1, 0.78])
    for col in (0, 1):
        for row, ev in enumerate(EVS):
            ax = fig.add_subplot(gs[row, col]); alap(ax, KER, DUNA); Ls, cc = [], []
            for r in rows:
                if r['ev'] != ev: continue
                g = GEOM.get(r['u'])
                if not g: nincs[ev] += 1; continue
                for s_ in segs(g): Ls.append(s_); cc.append(DIV[lab(r['pc'][col], LEP[col])])
            ax.add_collection(LineCollection(Ls, colors=cc, linewidths=1.0, zorder=4, capstyle='round'))
            if col == 0: ax.text(-0.03, 0.5, str(ev), transform=ax.transAxes, rotation=90, va='center', ha='right', fontsize=10, fontweight='bold')
            if row == 0: ax.set_title(T41[L][0][col].split('\n')[0], fontsize=10, fontweight='bold')
    ai = fig.add_subplot(gs[4, :]); ai.axis('off')
    h = [Patch(color=DIV[i], label=T41[L][1][i]) for i in range(7)]
    ai.legend(handles=h, loc='upper left', ncol=2, frameon=False, fontsize=9, title=T41[L][2], title_fontsize=9, alignment='left', borderaxespad=0)
    ai.text(0.0, 0.0, '\n'.join(t.split('\n')[0] + ' – ' + '; '.join(t.split('\n')[1:]) for t in T41[L][0]), transform=ai.transAxes, fontsize=9, va='bottom', ha='left', wrap=True)
    # Shows: 4.1 Az utcák jellegének két fő tengelye: térképek négy sorban (1917, 1929, 1947, 1950) és két oszlopban (1. és 2. tengely); kék a tengely negatív, narancs a pozitív vége.
    # Methods:
    # 1. Utca × év egységek legalább 20 üzleti tétellel, a tíz idősík közös főkomponens-elemzéséből (200c_utcak_pontszamok.csv).
    # 2. Színosztályok a pontszámok abszolút értékének 25., 50. és 80. percentilisénél, az összes év közös skáláján.
    # 3. Utcageometria a honlap utcaréteg-fájljából (utca_jelleg.json); kerülethatár 1936.
    mentes(fig, f'{out}/200_abra1_utcak_tengelyei_{L}.png')
    return dict(lepcsok={i: [round(x, 4) for x in LEP[i]] for i in LEP}, geometria_nelkul=dict(nincs), egysegek=len(rows))

T42 = {'hu': (['a forrásban szereplő kerület', 'régi, 10 kerületes beosztás (1929)', '14 kerületes beosztás (1947)'], 'kerületbeosztás, amellyel mérünk',
              'hasonlóság-többlet a kerületen belül\n(0–1 skálán)', 'A) Mennyire törik meg az utcák jellege a kerülethatáron?',
              'B) Határutcák: a két oldal egymáshoz és a saját kerülethez', 'profil-hasonlóság (0–1)', ['a két kerületi szakasz egymáshoz', 'egy szakasz a saját kerülete 600 m-en belüli utcáihoz'], 'év'),
       'en': (['district given in the source', 'old 10-district division (1929)', '14-district division (1947)'], 'district division used for measuring',
              'similarity surplus within the district\n(0–1 scale)', 'A) How far does street character break at district boundaries?',
              'B) Boundary streets: the two sides to each other and to their own district', 'profile similarity (0–1)', ['the two district sections to each other', 'one section to streets of its own district within 600 m'], 'yrs'),
       'de': (['Bezirk laut Quelle', 'alte Einteilung in 10 Bezirke (1929)', 'Einteilung in 14 Bezirke (1947)'], 'zur Messung verwendete Bezirkseinteilung',
              'Ähnlichkeitsüberschuss im Bezirk\n(Skala 0–1)', 'A) Wie stark bricht der Straßencharakter an Bezirksgrenzen?',
              'B) Grenzstraßen: beide Seiten zueinander und zum eigenen Bezirk', 'Profilähnlichkeit (0–1)', ['die beiden Bezirksabschnitte zueinander', 'ein Abschnitt zu Straßen des eigenen Bezirks im 600-m-Umkreis'], 'J.'),
       'fr': (['arrondissement indiqué dans la source', 'ancienne division en 10 arr. (1929)', 'division en 14 arr. (1947)'], 'division en arrondissements utilisée pour la mesure',
              'surplus de similarité dans l’arrondissement\n(échelle 0–1)', 'A) Dans quelle mesure le caractère des rues se rompt-il aux limites ?',
              'B) Rues frontières : les deux côtés entre eux et avec leur arrondissement', 'similarité des profils (0–1)', ['les deux tronçons entre eux', 'un tronçon avec les rues de son arr. à moins de 600 m'], 'ans')}
def abra42(L, out):
    K = json.load(open(ADAT20 + '200d_kerulethatar.json', encoding='utf-8')); R = json.load(open(ADAT20 + '200d2_hatarutcak.json', encoding='utf-8'))
    fig = plt.figure(figsize=(SZEL, 10.8), layout='constrained'); sfA, sfB = fig.subfigures(2, 1, height_ratios=[1, 1.35], hspace=0.04)
    a1 = sfA.add_subplot(1, 1, 1); a2 = sfB.add_subplot(1, 1, 1)
    SEM = [('forras', '#2a78d6', 0, 'o'), ('regi10', '#eb6834', 1, 's'), ('uj14', '#1baf7a', 2, 'D')]
    EV = sorted(K, key=int); hh = []
    for (s_, c, o, mk), n in zip(SEM, T42[L][0]):
        x = np.arange(len(EV)) + (o - 1) * 0.24
        y = [K[e][s_]['hatas'] if s_ in K[e] else np.nan for e in EV]; lo = [K[e][s_]['ci'][0] if s_ in K[e] else np.nan for e in EV]; hi = [K[e][s_]['ci'][1] if s_ in K[e] else np.nan for e in EV]
        a1.vlines(x, lo, hi, color=c, lw=1.2, alpha=0.75); a1.plot(x, y, mk, color=c, ms=4.5); hh.append(Line2D([], [], marker=mk, color=c, ls='-', lw=1.2, ms=4.5, label=n))
    a1.axhline(0, color='#555', lw=0.8); a1.set_xticks(range(len(EV)), EV, rotation=90)
    a1.set_ylabel(T42[L][2]); sfA.suptitle(tord(T42[L][3], 56), fontsize=10, x=0.0, ha='left'); a1.spines[['top', 'right']].set_visible(False)
    a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: nf(v, 2, L).replace('-', '−')))
    sfA.legend(handles=hh, frameon=False, fontsize=9, loc='outside lower left', ncol=1, title=T42[L][1], title_fontsize=9, alignment='left')
    g = collections.defaultdict(lambda: [[], []])
    for r in R:
        k = '/'.join(sorted(r['k'].split('/'), key=lambda z: (len(z), z))); g[(r['u'], k)][0].append(r['kozte']); g[(r['u'], k)][1].append(r['sajat'])
    top = sorted(g.items(), key=lambda z: -len(z[1][0]))[:14]
    for i, ((u, k), (a, b)) in enumerate(top):
        a2.plot([np.mean(b), np.mean(a)], [i, i], color='#bbb', lw=1.2, zorder=1)
        a2.plot(np.mean(b), i, 'o', color='#9a9a9a', ms=5, zorder=2); a2.plot(np.mean(a), i, 'o', color='#2a78d6', ms=5, zorder=3)
    a2.set_yticks(range(len(top)), [f'{u} ({k}, {len(a)} {T42[L][7]})' for (u, k), (a, b) in top]); a2.invert_yaxis(); a2.spines[['top', 'right']].set_visible(False)
    a2.set_xlabel(T42[L][5]); sfB.suptitle(tord(T42[L][4], 56), fontsize=10, x=0.0, ha='left')
    a2.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5)); a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: nf(v, 2, L)))
    sfB.legend(handles=[Line2D([], [], marker='o', ls='', color='#2a78d6', label=tord(T42[L][6][0], 44)), Line2D([], [], marker='o', ls='', color='#9a9a9a', label=tord(T42[L][6][1], 44))],
              frameon=False, fontsize=9, loc='outside lower left', ncol=1)
    # Shows: 4.2 Kerülethatárok: fent évenként a kerületen belüli hasonlóság-többlet három kerületbeosztással (pont és 95%-os sáv), lent 14 határutca két oldalának hasonlósága egymáshoz és a saját kerületéhez.
    # Methods:
    # 1. Utcaszakasz = utca × kerület, legalább 15 üzleti tétellel, 19 ágazat; hasonlóság = 1 − Hellinger-távolság.
    # 2. Fent: azonos távolságú szomszédok, kerületen belül és kerületek között; becslés és blokkolt bootstrap-intervallum (200d_kerulethatar.json).
    # 3. Lent: a 14 leggyakrabban megfigyelt határutca, évek átlaga (200d2_hatarutcak.json).
    mentes(fig, f'{out}/200_abra3_kerulethatarok_{L}.png')
    return dict(evek=EV, hatarutcak=[(u, k, len(a), round(float(np.mean(a)), 3), round(float(np.mean(b)), 3)) for (u, k), (a, b) in top])

SOR = ['Közlekedés, szállítás', 'Fa- és bútoripar', 'Élelmiszer', 'Gép-, vas-, fémipar', 'Vegyipar', 'Textil, ruházat', 'Nagy- és vegyes kereskedelem', 'Építőipar, építőanyag', 'Nyersanyag, energia, mezőgazd.', 'Pénzügy, jog, irodák']
SORN = {'hu': ['Közlekedés, szállítás', 'Fa- és bútoripar', 'Élelmiszer', 'Gép-, vas-, fémipar', 'Vegyipar', 'Textil, ruházat', 'Nagy- és vegyes kereskedelem', 'Építőipar, építőanyag', 'Nyersanyag, energia, mezőgazdaság', 'Pénzügy, jog, irodák'],
        'en': ['Transport, shipping', 'Wood and furniture', 'Food', 'Machinery, iron, metal', 'Chemicals', 'Textiles, clothing', 'Wholesale and general trade', 'Construction, building materials', 'Raw materials, energy, agriculture', 'Finance, law, offices'],
        'de': ['Verkehr, Transport', 'Holz und Möbel', 'Lebensmittel', 'Maschinen, Eisen, Metall', 'Chemie', 'Textil, Bekleidung', 'Groß- und Gemischtwarenhandel', 'Bau, Baustoffe', 'Rohstoffe, Energie, Landwirtschaft', 'Finanzen, Recht, Büros'],
        'fr': ['Transport, expédition', 'Bois et ameublement', 'Alimentation', 'Machines, fer, métaux', 'Chimie', 'Textile, habillement', 'Commerce de gros et général', 'Construction, matériaux', 'Matières premières, énergie, agriculture', 'Finance, droit, bureaux']}
T43 = {'hu': 'esélyhányados a teherpályaudvar-távolság felezésére', 'en': 'odds ratio for halving the distance to a freight station',
       'de': 'Chancenverhältnis bei Halbierung der Entfernung zum Güterbahnhof', 'fr': 'rapport de cotes pour une distance à la gare de marchandises divisée par deux'}
def abra43(L, out):
    G = json.load(open(ADAT20 + '200g_ipar_kozlekedes.json', encoding='utf-8')); EV = sorted(G, key=int)
    Mx = np.full((len(SOR), len(EV)), np.nan); SIG = np.zeros_like(Mx, bool)
    for j, e in enumerate(EV):
        for i, s in enumerate(SOR):
            if s in G[e]: o, lo, hi = G[e][s]['teher']; Mx[i, j] = o; SIG[i, j] = lo > 1 or hi < 1
    cm = LinearSegmentedColormap.from_list('d', ['#2c6aa0', '#7fb0d6', '#f0efec', '#e8935a', '#b8501f'])
    fig, ax = plt.subplots(figsize=(SZEL, 6.4), layout='constrained')
    im = ax.imshow(np.log2(Mx), cmap=cm, vmin=-1.1, vmax=1.1, aspect='auto')
    for i in range(len(SOR)):
        for j in range(len(EV)):
            if np.isnan(Mx[i, j]): continue
            dark = abs(np.log2(Mx[i, j])) > 0.65
            ax.text(j, i, nf(Mx[i, j], 2, L), ha='center', va='center', fontsize=9, color=('#fff' if dark else '#111') if SIG[i, j] else ('#eee' if dark else '#666'),
                    fontweight='bold' if SIG[i, j] else 'normal', fontstyle='normal' if SIG[i, j] else 'italic')
    ax.set_xticks(range(len(EV)), EV, rotation=90); ax.set_yticks(range(len(SOR)), [tord(x, 17) for x in SORN[L]]); ax.tick_params(length=0)
    ax.xaxis.tick_top()
    for sp in ax.spines.values(): sp.set_visible(False)
    cb = fig.colorbar(im, ax=ax, orientation='horizontal', fraction=0.045, pad=0.03, ticks=[-1, -0.5, 0, 0.5, 1])
    cb.ax.set_xticklabels([nf(x, 2, L).rstrip('0').rstrip(',').rstrip('.') for x in [0.5, 0.71, 1, 1.41, 2]]); cb.outline.set_visible(False); cb.set_label(tord(T43[L], 40))
    # Shows: 4.3 Ágazatok és teherforgalmi csomópontok, 1906–1950: hőtérkép, sorok tíz ágazat, oszlopok tíz év; narancs: a teherpályaudvar közelsége vonz, kék: taszít; félkövér a szignifikáns érték.
    # Methods:
    # 1. Évenként logisztikus modell az üzleti tételekre: tartozik-e a tétel az ágazatba, a teherpályaudvartól mért távolság kettes alapú logaritmusa szerint.
    # 2. Kontroll: távolság a Deák tértől, a Dunától, a személypályaudvaroktól és a kikötőktől (200g_ipar_kozlekedes.json).
    # 3. A szám az esélyhányados (két tizedesre kerekítve); félkövér, ha a 95%-os, 500 m-es cellákra blokkolt bootstrap-intervallum nem tartalmazza az 1-et.
    mentes(fig, f'{out}/200_abra4_agazatok_teherpalyaudvarok_{L}.png')
    return {SOR[i]: {EV[j]: (None if np.isnan(Mx[i, j]) else round(float(Mx[i, j]), 2)) for j in range(len(EV))} for i in range(len(SOR))}

def rajzol_mind(out, langs=LANGS):
    os.makedirs(out, exist_ok=True); ST = {}; plt.rcParams['savefig.bbox'] = 'standard'
    R = adat37(); D = adat38(R); E = adat14(D); K = adat54()
    for L in langs:
        ST[('1.1', L)] = abra11(R, L, out); ST[('1.2', L)] = abra12(R, L, out); ST[('1.3', L)] = abra13(D, L, out)
        ST[('1.4', L)] = abra14(E, L, out); ST[('1.5', L)] = abra15(D, L, out)
        ST[('3.2', L)] = abra32(K, 'kulso', L, out); ST[('3.4', L)] = abra32(K, 'belso', L, out); ST[('3.3', L)] = abra33(K, L, out)
        ST[('4.1', L)] = abra41(L, out); ST[('4.2', L)] = abra42(L, out); ST[('4.3', L)] = abra43(L, out)
    return ST
