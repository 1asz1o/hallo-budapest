# 259 – a két honlapi ábra négy nyelven (a felhőben futott cellák kódja, változtatás nélkül)
# bemenet: k259_7_abra_adat.json (a PC-n számolt összesítők); kimenet: results/259_abra1_*.png, 259_abra2_*.png
# 1. cella: első rajz és ellenőrzés; 2. cella: újrarajzolás 200 dpi-vel (ez adta a közölt ábrákat)

# ---- 1. cella ----
import os
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import json, textwrap, numpy as np, matplotlib.pyplot as plt, matplotlib.ticker as mt
from PIL import Image
A = json.load(open('/home/claude/k259/k259_7_abra_adat.json', encoding='utf-8'))
AGT = json.load(open('/home/claude/k259/agt.json', encoding='utf-8'))
apply_figure_style(sizes=(10, 9, 8))
def save_png(fig, path):
    fig.savefig(path, dpi=200)
    im = Image.open(path).convert('RGB').quantize(colors=64, method=Image.Quantize.MEDIANCUT); im.save(path, optimize=True)
L = {
 'hu': dict(a_t='Az 1936-os elit 1945 után is gyakrabban szerepelt a telefonkönyvben', a_y='szerepel a kötetben (%)', elit='elit', tobbi='többi előfizető',
            ev=['államosítás\n100 fő felett', 'államosítás\n10 fő felett'], xt=['1945\nokt.', '1947\njan.', '1948\nmárc.', '1949\ndec.', '1950\ndec.'],
            b_t='A cégjegyzők és a rangot viselők előnye 1948 és 1950 között fogyott', b_y='arány a többi előfizetőhöz (1 = azonos)',
            g=dict(cegjegyzo='cégjegyző (1935–1944)', jelentos='rangot jelző foglalkozás vagy több hívószám', tulajdonos='háztulajdonos', nagy_tulajdonos='nagy háztulajdonos', dr='dr. címmel'),
            merce='1929→36\nmérce', c_t='1950-ben az egészségügyiek, mérnökök és jogászok szerepeltek legtöbben', d_t='Az 1936-os lakcím kerülete szerint kisebb a szórás',
            x2='szerepel az 1950. decemberi kötetben (%)', ref='átlag {v}', ker='{k}.', dec=',', th=' '),
 'en': dict(a_t='Members of the 1936 elite were more often still listed after 1945', a_y='listed in the directory (%)', elit='elite', tobbi='other subscribers',
            ev=['nationalisation\nover 100 staff', 'nationalisation\nover 10 staff'], xt=['Oct\n1945', 'Jan\n1947', 'Mar\n1948', 'Dec\n1949', 'Dec\n1950'],
            b_t='The lead of company signatories and titled subscribers shrank in 1948–1950', b_y='ratio to other subscribers (1 = equal)',
            g=dict(cegjegyzo='company signatory (1935–1944)', jelentos='title-type occupation or several numbers', tulajdonos='house owner', nagy_tulajdonos='large house owner', dr='with “dr.” title'),
            merce='1929→36\nbench-\nmark', c_t='In 1950, health, engineering and law subscribers were most often still listed', d_t='By district of the 1936 address, differences are smaller',
            x2='listed in the December 1950 directory (%)', ref='average {v}', ker='{k}', dec='.', th=','),
 'de': dict(a_t='Angehörige der Elite von 1936 standen auch nach 1945 häufiger im Telefonbuch', a_y='im Verzeichnis enthalten (%)', elit='Elite', tobbi='übrige Teilnehmer',
            ev=['Verstaatlichung\nüber 100 Beschäftigte', 'Verstaatlichung\nüber 10 Beschäftigte'], xt=['Okt.\n1945', 'Jan.\n1947', 'März\n1948', 'Dez.\n1949', 'Dez.\n1950'],
            b_t='Der Vorsprung der Firmenzeichner und Titelträger schwand 1948–1950', b_y='Verhältnis zu den übrigen Teilnehmern (1 = gleich)',
            g=dict(cegjegyzo='Firmenzeichner (1935–1944)', jelentos='Titel im Beruf oder mehrere Nummern', tulajdonos='Hausbesitzer', nagy_tulajdonos='großer Hausbesitzer', dr='mit Titel „Dr.“'),
            merce='1929→36\nVergleich', c_t='1950 standen Gesundheits-, Ingenieur- und Rechtsberufe am häufigsten noch im Verzeichnis', d_t='Nach Bezirk der Adresse von 1936 sind die Unterschiede kleiner',
            x2='im Verzeichnis vom Dezember 1950 enthalten (%)', ref='Durchschnitt {v}', ker='{k}.', dec=',', th='.'),
 'fr': dict(a_t='Les membres de l’élite de 1936 figuraient plus souvent dans l’annuaire après 1945', a_y='présents dans l’annuaire (%)', elit='élite', tobbi='autres abonnés',
            ev=['nationalisation\nplus de 100 salariés', 'nationalisation\nplus de 10 salariés'], xt=['oct.\n1945', 'janv.\n1947', 'mars\n1948', 'déc.\n1949', 'déc.\n1950'],
            b_t='L’avance des signataires de sociétés et des titrés s’est réduite en 1948–1950', b_y='rapport aux autres abonnés (1 = égal)',
            g=dict(cegjegyzo='signataire de société (1935–1944)', jelentos='profession à titre ou plusieurs numéros', tulajdonos='propriétaire d’immeuble', nagy_tulajdonos='grand propriétaire', dr='avec le titre « dr »'),
            merce='1929→36\nréfé-\nrence', c_t='En 1950, santé, ingénierie et droit étaient le plus souvent encore présents', d_t='Selon l’arrondissement de l’adresse de 1936, les écarts sont plus faibles',
            x2='présents dans l’annuaire de décembre 1950 (%)', ref='moyenne {v}', ker='{k}e' , dec=',', th=' ')}
GC = dict(cegjegyzo=('#D55E00', 'o'), jelentos=('#CC79A7', 's'), tulajdonos=('#009E73', '^'), nagy_tulajdonos=('#0072B2', 'D'), dr=('#444444', 'v'))
X = np.array(A['datum']); EVT = [1948.23, 1949.99]
def pct(dec):
    return mt.FuncFormatter(lambda v, p: (f'{v*100:.0f}').replace('.', dec))
def nf(n, th): return f'{n:,}'.replace(',', th)
for lang, T in L.items():
    W = lambda s, w=62: '\n'.join(textwrap.wrap(s, w))
    # ---------- 1. ábra ----------
    # Shows: 259_abra1 (hu, en, de, fr): two panels; (a) share of 1936 subscribers listed 1945–1950, elite vs others; (b) ratio to others by group. Elite 16.0% vs 11.4% in Jan 1947, 21.4% vs 18.0% in Dec 1950; company signatories 1.68 to 1.40, titled 1.48 to 1.08.
    # Methods: 259_abra1_elit_megmaradas_hu.png, 259_abra1_elit_megmaradas_en.png, 259_abra1_elit_megmaradas_de.png, 259_abra1_elit_megmaradas_fr.png
    # 1. Cohort: personal subscribers of the 1936 phonebook who could be followed (16,190), grouped by house ownership (1933–1942), company signing in notarial deeds (1935–1944) and title words or several numbers in the 1936 entry.
    # 2. Each person was searched in the 1945, 1947, 1948, 1949 and 1950 directories by surname and exact given name, with the project's earlier name-matching rule.
    # 3. False hits were estimated by searching the same surname with a random other given name; the group's false-hit rate was subtracted: (found − false) / (1 − false).
    # 4. Error bars: 95% bootstrap intervals over persons (1,000 resamples). Panel b divides each group's rate by that of non-elite subscribers; hollow markers: the same ratio for 1929→1936.
    # 5. Dashed lines: nationalisation of firms over 100 staff (March 1948) and over 10 staff (December 1949).
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.4, 8.2), layout='constrained')
    for key, col, mk, lab in (('nem_elit', '#7A7A7A', 'o', T['tobbi']), ('elit', '#B2182B', 's', T['elit'])):
        v = np.array(A['jelen'][key]); ax1.errorbar(X, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], color=col, marker=mk, ms=5, lw=1.6, capsize=2.5)
    end_of_line_labels(ax1, [X, X], [np.array(A['jelen']['nem_elit'])[:, 0], np.array(A['jelen']['elit'])[:, 0]], [T['tobbi'], T['elit']], colors=['#7A7A7A', '#B2182B'], dx=0.02)
    for e, s in zip(EVT, T['ev']):
        ax1.axvline(e, color='#999999', ls='--', lw=0.9); ax2.axvline(e, color='#999999', ls='--', lw=0.9)
        ax1.text(e - 0.06, 0.245, s, ha='right', va='top', fontsize=8, color='#555555')
    ax1.set_ylim(0, 0.255); ax1.yaxis.set_major_formatter(pct(T['dec'])); ax1.set_ylabel(T['a_y'])
    ax1.set_xlim(1945.4, 1951.9); ax1.set_xticks(X); ax1.set_xticklabels(T['xt'])
    ax1.set_title(W(T['a_t'])); panel_letter(ax1, 'a')
    off = dict(cegjegyzo=-0.12, jelentos=-0.06, tulajdonos=0.0, nagy_tulajdonos=0.06, dr=0.12)
    xb = 1944.95
    for key, (col, mk) in GC.items():
        v = np.array(A['arany'][key])
        ax2.errorbar(X + off[key], v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], color=col, marker=mk, ms=5, lw=1.4, capsize=2, label=T['g'][key])
        if key in A['merce']: ax2.plot(xb + off[key], A['merce'][key], marker=mk, ms=6, mfc='white', mec=col, mew=1.4, ls='none')
    ax2.axhline(1, color='black', lw=0.8)
    ax2.set_xlim(1944.6, 1951.3); ax2.set_xticks([xb] + list(X)); ax2.set_xticklabels([T['merce']] + T['xt'])
    ax2.set_ylim(0, 2.3); ax2.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, p: f'{v:.1f}'.replace('.', T['dec']))); ax2.set_ylabel(W(T['b_y'], 40))
    ax2.set_title(W(T['b_t'])); panel_letter(ax2, 'b')
    ax2.legend(loc='outside lower center', ncols=2) if False else fig.legend(*ax2.get_legend_handles_labels(), loc='outside lower center', ncols=2)
    p1 = f'259_abra1_elit_megmaradas_{lang}.png'; save_png(fig, p1)
    print(lang, check_figure(fig, p1, final_width_in=6.4, min_pt=8, pictures=(lang == 'hu')))
    plt.close(fig)
    # ---------- 2. ábra ----------
    # Shows: 259_abra2 (hu, en, de, fr): dot plots of the share of 1936 subscribers listed in Dec 1950, by 1936 sector (a) and 1936 district (b), groups of 50+; health 33.3%, transport 9.5%; district VII 22.7%, IX 13.8%; average 18.6%.
    # Methods: 259_abra2_agazat_kerulet_hu.png, 259_abra2_agazat_kerulet_en.png, 259_abra2_agazat_kerulet_de.png, 259_abra2_agazat_kerulet_fr.png
    # 1. Same cohort, matching and false-hit correction as figure 1, for the December 1950 directory.
    # 2. Persons grouped by the sector and the district of their 1936 phonebook entry; groups with fewer than 50 persons and unknown values left out.
    # 3. Dots: corrected share; bars: 95% bootstrap intervals over persons (500 resamples), cut at zero. Dashed line: the whole cohort.
    S = A['bontas1950']['agazat']; K = A['bontas1950']['ker']
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 9.2), layout='constrained', gridspec_kw=dict(height_ratios=[len(S), len(K) + 1.5]))
    for ax, rows, labf in ((a1, S, lambda r: (r[0] if lang == 'hu' else AGT[lang].get(r[0], r[0]))), (a2, K, lambda r: T['ker'].format(k=r[0]))):
        y = np.arange(len(rows))
        v = np.array([[r[2], r[3], r[4]] for r in rows])
        ax.errorbar(v[:, 0], y, xerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt='o', color='#2B5C8A', ms=4.5, capsize=2, lw=1.2)
        ax.axvline(A['mind1950'], color='#B2182B', ls='--', lw=1)
        ax.set_yticks(y); ax.set_yticklabels([f'{labf(r)} ({nf(r[1], T["th"])})' for r in rows])
        ax.xaxis.set_major_formatter(pct(T['dec'])); ax.set_xlim(0, 0.47); ax.set_ylim(-0.7, len(rows) - 0.3)
        ax.grid(axis='x', color='#e6e6e6', lw=0.6); ax.set_axisbelow(True)
    a1.text(A['mind1950'] + 0.005, len(S) - 0.6, T['ref'].format(v=f"{A['mind1950']*100:.1f}%".replace('.', T['dec'])), color='#B2182B', fontsize=8, va='top')
    a1.set_title(W(T['c_t'])); a2.set_title(W(T['d_t'])); a2.set_xlabel(T['x2'])
    panel_letter(a1, 'a'); panel_letter(a2, 'b')
    p2 = f'259_abra2_agazat_kerulet_{lang}.png'; save_png(fig, p2)
    print(lang, check_figure(fig, p2, final_width_in=6.4, min_pt=8, pictures=(lang == 'hu')))
    plt.close(fig)

# ---- 2. cella ----
plt.rcParams['savefig.dpi'] = 200
for lang, T in L.items():
    W = lambda s, w=62: '\n'.join(textwrap.wrap(s, w))
    # Shows: 259_abra1 (hu, en, de, fr): two panels; (a) share of 1936 subscribers listed 1945–1950, elite vs others; (b) ratio to others by group. Elite 16.0% vs 11.4% in Jan 1947, 21.4% vs 18.0% in Dec 1950; company signatories 1.68 to 1.40, titled 1.48 to 1.08.
    # Changed: saved at 200 dpi with the layout check set to the same resolution.
    # Methods: 259_abra1_elit_megmaradas_hu.png, 259_abra1_elit_megmaradas_en.png, 259_abra1_elit_megmaradas_de.png, 259_abra1_elit_megmaradas_fr.png
    # 1. Cohort: personal subscribers of the 1936 phonebook who could be followed (16,190), grouped by house ownership (1933–1942), company signing in notarial deeds (1935–1944) and title words or several numbers in the 1936 entry.
    # 2. Each person was searched in the 1945, 1947, 1948, 1949 and 1950 directories by surname and exact given name, with the project's earlier name-matching rule.
    # 3. False hits were estimated by searching the same surname with a random other given name; the group's false-hit rate was subtracted: (found − false) / (1 − false).
    # 4. Error bars: 95% bootstrap intervals over persons (1,000 resamples). Panel b divides each group's rate by that of non-elite subscribers; hollow markers: the same ratio for 1929→1936.
    # 5. Dashed lines: nationalisation of firms over 100 staff (March 1948) and over 10 staff (December 1949).
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.4, 8.2), layout='constrained')
    for key, col, mk in (('nem_elit', '#7A7A7A', 'o'), ('elit', '#B2182B', 's')):
        v = np.array(A['jelen'][key]); ax1.errorbar(X, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], color=col, marker=mk, ms=5, lw=1.6, capsize=2.5)
    end_of_line_labels(ax1, [X, X], [np.array(A['jelen']['nem_elit'])[:, 0], np.array(A['jelen']['elit'])[:, 0]], [T['tobbi'], T['elit']], colors=['#7A7A7A', '#B2182B'], dx=0.02)
    for e, s in zip(EVT, T['ev']):
        ax1.axvline(e, color='#999999', ls='--', lw=0.9); ax2.axvline(e, color='#999999', ls='--', lw=0.9)
        ax1.text(e - 0.06, 0.245, s, ha='right', va='top', fontsize=8, color='#555555')
    ax1.set_ylim(0, 0.255); ax1.yaxis.set_major_formatter(pct(T['dec'])); ax1.set_ylabel(T['a_y'])
    ax1.set_xlim(1945.4, 1951.9); ax1.set_xticks(X); ax1.set_xticklabels(T['xt'])
    ax1.set_title(W(T['a_t'])); panel_letter(ax1, 'a')
    off = dict(cegjegyzo=-0.12, jelentos=-0.06, tulajdonos=0.0, nagy_tulajdonos=0.06, dr=0.12); xb = 1944.95
    for key, (col, mk) in GC.items():
        v = np.array(A['arany'][key])
        ax2.errorbar(X + off[key], v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], color=col, marker=mk, ms=5, lw=1.4, capsize=2, label=T['g'][key])
        if key in A['merce']: ax2.plot(xb + off[key], A['merce'][key], marker=mk, ms=6, mfc='white', mec=col, mew=1.4, ls='none')
    ax2.axhline(1, color='black', lw=0.8)
    ax2.set_xlim(1944.6, 1951.3); ax2.set_xticks([xb] + list(X)); ax2.set_xticklabels([T['merce']] + T['xt'])
    ax2.set_ylim(0, 2.3); ax2.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, p: f'{v:.1f}'.replace('.', T['dec']))); ax2.set_ylabel(W(T['b_y'], 40))
    ax2.set_title(W(T['b_t'])); panel_letter(ax2, 'b')
    fig.legend(*ax2.get_legend_handles_labels(), loc='outside lower center', ncols=2)
    p1 = f'259_abra1_elit_megmaradas_{lang}.png'; save_png(fig, p1)
    print(lang, check_figure(fig, p1, final_width_in=6.4, min_pt=8, pictures=(lang == 'hu')))
    plt.close(fig)
    # Shows: 259_abra2 (hu, en, de, fr): dot plots of the share of 1936 subscribers listed in Dec 1950, by 1936 sector (a) and 1936 district (b), groups of 50+; health 33.3%, transport 9.5%; district VII 22.7%, IX 13.8%; average 18.6%.
    # Changed: narrower panel titles so the figure keeps its 6.4 in width; the average label moved off the data; saved at 200 dpi.
    # Methods: 259_abra2_agazat_kerulet_hu.png, 259_abra2_agazat_kerulet_en.png, 259_abra2_agazat_kerulet_de.png, 259_abra2_agazat_kerulet_fr.png
    # 1. Same cohort, matching and false-hit correction as figure 1, for the December 1950 directory.
    # 2. Persons grouped by the sector and the district of their 1936 phonebook entry; groups with fewer than 50 persons and unknown values left out.
    # 3. Dots: corrected share; bars: 95% bootstrap intervals over persons (500 resamples), cut at zero. Dashed line: the whole cohort.
    S = A['bontas1950']['agazat']; K = A['bontas1950']['ker']
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 9.2), layout='constrained', gridspec_kw=dict(height_ratios=[len(S), len(K) + 1.5]))
    for ax, rows, labf in ((a1, S, lambda r: (r[0] if lang == 'hu' else AGT[lang].get(r[0], r[0]))), (a2, K, lambda r: T['ker'].format(k=r[0]))):
        y = np.arange(len(rows)); v = np.array([[r[2], r[3], r[4]] for r in rows])
        ax.errorbar(v[:, 0], y, xerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt='o', color='#2B5C8A', ms=4.5, capsize=2, lw=1.2)
        ax.axvline(A['mind1950'], color='#B2182B', ls='--', lw=1)
        ax.set_yticks(y); ax.set_yticklabels([f'{labf(r)} ({nf(r[1], T["th"])})' for r in rows])
        ax.xaxis.set_major_formatter(pct(T['dec'])); ax.set_xlim(0, 0.47); ax.set_ylim(-0.7, len(rows) - 0.3)
        ax.grid(axis='x', color='#e6e6e6', lw=0.6); ax.set_axisbelow(True)
    a1.text(A['mind1950'] + 0.008, 0, T['ref'].format(v=f"{A['mind1950']*100:.1f}%".replace('.', T['dec'])), color='#B2182B', fontsize=8, va='center')
    a1.set_title(W(T['c_t'], 34)); a2.set_title(W(T['d_t'], 34)); a2.set_xlabel(T['x2'])
    panel_letter(a1, 'a'); panel_letter(a2, 'b')
    p2 = f'259_abra2_agazat_kerulet_{lang}.png'; save_png(fig, p2)
    print(lang, check_figure(fig, p2, final_width_in=6.4, min_pt=8, pictures=(lang == 'hu')))
    plt.close(fig)
