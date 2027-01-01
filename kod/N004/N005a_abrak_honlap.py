# N005a – a „A háló időben” rész két új ábrája a honlapra, négy nyelven, belső lépésszámok nélkül
# 1) bérötöd-lejtő ágazatonként három kötetpárban; 2) tőkeáramlás: csak a mindhárom kötetben egybehangzó mutatók
import json
import pandas as pd, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = '/home/claude/N004/'; IMG = OUT + 'honlap_img/'
import os; os.makedirs(IMG, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
TR = json.load(open(OUT + 'agazat_forditas.json')); TR['hu'] = {k: k for k in TR['en']}
L = {
 'hu': dict(t1='Ki lakott drága és olcsó házakban? A rétegződés tartóssága, 1929–1942\nSzemélyes előfizetők, kerületen belüli összevetés',
            s=['telefonkönyv 1929 × házak 1933', 'telefonkönyv 1936 × házak 1933', 'telefonkönyv 1936 × házak 1942 (I–X. ker.)'],
            x='ln(lift a legfelső bérötödben ÷ lift a legalsóban)\n← olcsó házakban gyakoribb   |   drága házakban gyakoribb →',
            f1='Az ágazatok sorrendje két időpont között: Spearman-ρ = {a} (azonos házak), {b} (az 1942-es bérrangsorral). © 2026 Ferenczi László, CC BY 4.0',
            t2='Tőkeáramlás: hol laktak a más kerületben házat birtokló magántulajdonosok?',
            p1='A lokalizált magántulajdonosok közül\nmás kerületben birtokol (%)', p2='Áramlás a belső (IV–IX.) és a külső\nkerületek között (ingatlan)', io='belsőből külsőbe', oi='külsőből belsőbe',
            f2='1933: régi tízkerületes beosztás; 1938, 1942: új beosztás, az 1942-es kötet csak az I–X. kerületet tartalmazza (1938 itt ugyanerre szűkítve). A lakcím kerületének egyszerűsített hozzárendelése miatt csak az irány és a nagyságrend összevethető. © 2026 Ferenczi László, CC BY 4.0'),
 'en': dict(t1='Who lived in expensive and cheap houses? Persistence of stratification, 1929–1942\nPersonal subscribers, comparison within districts',
            s=['phonebook 1929 × houses 1933', 'phonebook 1936 × houses 1933', 'phonebook 1936 × houses 1942 (districts I–X)'],
            x='ln(lift in the top rent quintile ÷ lift in the bottom quintile)\n← more frequent in cheap houses   |   more frequent in expensive houses →',
            f1='Rank order of sectors between two dates: Spearman ρ = {a} (same houses), {b} (with the 1942 rent ranking). © 2026 László Ferenczi, CC BY 4.0',
            t2='Capital flows: where did private owners of houses in other districts live?',
            p1='Share of located private owners\nowning in another district (%)', p2='Flows between inner (IV–IX) and outer\ndistricts (properties)', io='inner to outer', oi='outer to inner',
            f2='1933: old ten-district division; 1938, 1942: new division; the 1942 volume covers districts I–X only (1938 restricted accordingly). Owner residences are assigned to districts in a simplified way, so only direction and magnitude are comparable. © 2026 László Ferenczi, CC BY 4.0'),
 'de': dict(t1='Wer wohnte in teuren und billigen Häusern? Beständigkeit der Schichtung, 1929–1942\nPrivate Teilnehmer, Vergleich innerhalb der Bezirke',
            s=['Telefonbuch 1929 × Häuser 1933', 'Telefonbuch 1936 × Häuser 1933', 'Telefonbuch 1936 × Häuser 1942 (Bezirke I–X)'],
            x='ln(Lift im obersten Mietertragsfünftel ÷ Lift im untersten)\n← häufiger in billigen   |   häufiger in teuren Häusern →',
            f1='Rangfolge der Branchen zwischen zwei Zeitpunkten: Spearman-ρ = {a} (dieselben Häuser), {b} (mit der Mietrangfolge von 1942). © 2026 László Ferenczi, CC BY 4.0',
            t2='Kapitalströme: Wo wohnten private Eigentümer von Häusern in anderen Bezirken?',
            p1='Anteil der lokalisierten Privateigentümer\nmit Besitz in einem anderen Bezirk (%)', p2='Ströme zwischen inneren (IV–IX) und äußeren\nBezirken (Liegenschaften)', io='von innen nach außen', oi='von außen nach innen',
            f2='1933: alte Einteilung in zehn Bezirke; 1938, 1942: neue Einteilung; der Band 1942 umfasst nur die Bezirke I–X (1938 entsprechend eingeschränkt). Die Wohnbezirke der Eigentümer sind vereinfacht zugeordnet; vergleichbar sind nur Richtung und Größenordnung. © 2026 László Ferenczi, CC BY 4.0'),
 'fr': dict(t1='Qui habitait les maisons chères et bon marché ? Persistance de la stratification, 1929–1942\nAbonnés particuliers, comparaison au sein des arrondissements',
            s=['annuaire 1929 × immeubles 1933', 'annuaire 1936 × immeubles 1933', 'annuaire 1936 × immeubles 1942 (arr. I–X)'],
            x='ln(lift dans le quintile de loyer le plus élevé ÷ lift dans le plus bas)\n← immeubles bon marché   |   immeubles chers →',
            f1='Ordre des secteurs entre deux dates : ρ de Spearman = {a} (mêmes immeubles), {b} (avec le classement des loyers de 1942). © 2026 László Ferenczi, CC BY 4.0',
            t2='Flux de capitaux : où habitaient les propriétaires privés d’immeubles situés dans d’autres arrondissements ?',
            p1='Part des propriétaires privés localisés\npossédant dans un autre arrondissement (%)', p2='Flux entre arrondissements intérieurs (IV–IX)\net extérieurs (immeubles)', io='de l’intérieur vers l’extérieur', oi='de l’extérieur vers l’intérieur',
            f2='1933 : ancienne division en dix arrondissements ; 1938, 1942 : nouvelle division ; le volume de 1942 ne couvre que les arr. I–X (1938 restreint de même). L’arrondissement de résidence est attribué de façon simplifiée : seuls le sens et l’ordre de grandeur sont comparables. © 2026 László Ferenczi, CC BY 4.0'),
}
S = json.load(open(OUT + 'N004b2_stat.json')); r = S['lejto']['szemelyes']
D = pd.DataFrame(r['lejto']).T.sort_values('1929x1933')
C = json.load(open(OUT + 'N004c_stat.json'))
col = ['#33415c', '#d1495b', '#edae49']
for lg, T in L.items():
    fig, ax = plt.subplots(figsize=(7.6, 6.2)); y = np.arange(len(D))
    for c, off, cl, lab in zip(D.columns, (-0.22, 0, 0.22), col, T['s']):
        ax.scatter(D[c], y + off, s=30, color=cl, label=lab, zorder=3)
    for i in y: ax.plot(D.iloc[i].values, [i - 0.22, i, i + 0.22], color='#bbb', lw=0.8, zorder=2)
    ax.axvline(0, color='#666', lw=0.8); ax.set_yticks(y); ax.set_yticklabels([TR[lg][k] for k in D.index]); ax.set_xlabel(T['x'])
    ax.legend(loc='upper left', fontsize=7.5, frameon=False)
    fig.suptitle(T['t1'], x=0.01, ha='left', fontsize=10)
    fig.text(0.01, 0.005, T['f1'].format(a=str(r['rho_1929_1936']).replace('.', ',' if lg in ('hu', 'de', 'fr') else '.'), b=str(r['rho_1929_1936_42']).replace('.', ',' if lg in ('hu', 'de', 'fr') else '.')), fontsize=6.4, color='#666')
    fig.tight_layout(rect=(0, 0.02, 1, 0.94)); fig.savefig(IMG + f'halo_idoben_berotod_{lg}.png', dpi=170); plt.close(fig)
    # tőkeáramlás: robusztus mutatók
    ev = ['1933', '1938', '1942']; keys = ['1933', '1938_I_X', '1942']
    share = [C[k]['lokalizalt_kozul_masik_kerulet'] * 100 for k in keys]
    io = [C[k]['belso_kulso']['belsobol_kulsobe'] for k in keys]; oi = [C[k]['belso_kulso']['kulsobol_belsobe'] for k in keys]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.9))
    axs[0].bar(ev, share, color='#33415c', width=0.55)
    for i, v in enumerate(share): axs[0].text(i, v + 0.4, f'{v:.0f}', ha='center')
    axs[0].set_ylim(0, 30); axs[0].set_title(T['p1'], loc='left', fontsize=8.5)
    x = np.arange(3); axs[1].bar(x - 0.18, io, 0.36, color='#33415c', label=T['io']); axs[1].bar(x + 0.18, oi, 0.36, color='#d1495b', label=T['oi'])
    axs[1].set_xticks(x); axs[1].set_xticklabels(ev); axs[1].legend(frameon=False, fontsize=7.5); axs[1].set_title(T['p2'], loc='left', fontsize=8.5)
    for a in axs: a.spines[['top', 'right']].set_visible(False)
    fig.suptitle(T['t2'], x=0.01, ha='left', fontsize=10)
    import textwrap
    fig.text(0.01, 0.005, '\n'.join(textwrap.wrap(T['f2'], 165)), fontsize=6.3, color='#666')
    fig.tight_layout(rect=(0, 0.07, 1, 0.93)); fig.savefig(IMG + f'halo_idoben_tokearamlas_{lg}.png', dpi=170); plt.close(fig)
print(os.listdir(IMG))
