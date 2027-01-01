"""B015 – ábra: a politikai ügyek vádlottjainak foglalkozási megoszlása korszakonként (álló, 4 nyelv, lépésszám nélkül)."""
import json, sys, os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
M = [('ipari munkás, iparos segéd', ['ipari munkás, iparos segéd'], '#566573'),
     ('napszámos, segédmunkás, fuvaros', ['napszámos, segédmunkás, fuvaros'], '#99a3a4'),
     ('mezőgazdaság', ['mezőgazdaság'], '#7d9a3c'),
     ('alkalmazott', ['kereskedelmi és vendéglátó alkalmazott', 'vasutas, postás, közalkalmazott'], '#45b39d'),
     ('hivatalnok', ['hivatalnok, tisztviselő'], '#2e86c1'),
     ('kereskedő', ['kereskedő, kisárus, önálló iparos'], '#b9770e'),
     ('vezető', ['gazdasági vezető, igazgató'], '#6c3483'),
     ('értelmiség', ['tanító, tanár', 'újságíró, író, művész', 'jogász, orvos, mérnök, pap'], '#c0392b'),
     ('katona', ['katona, rendőr'], '#1b2631'),
     ('háztartás', ['házmester, portás, cseléd, háztartás'], '#e6b0aa'),
     ('egyéb', ['tanuló, egyetemi hallgató', 'nyugdíjas', 'foglalkozás nélküli, eltartott, magánzó', 'egyéb'], '#d5d8dc')]
ROWS = ['1919–1920', '1921–1932', '1933–1944', '1945–1949 népbíróság', '1945–1949 államrend (1946:VII.)', '1950–1956']
L = {
 'hu': dict(t='Kiket vádoltak politikai ügyekben?', a='Foglalkozási megoszlás (a foglalkozással ismert vádlottak %-a)',
            g=['ipari munkás, iparos segéd', 'napszámos, segédmunkás, fuvaros', 'mezőgazdaság', 'kereskedelmi, közlekedési, postai alkalmazott', 'hivatalnok, tisztviselő',
               'kereskedő, kisárus, önálló iparos', 'gazdasági vezető, igazgató', 'értelmiségi (tanár, újságíró, jogász, orvos, pap)', 'katona, rendőr', 'háztartás, házmester, cseléd', 'egyéb, nyugdíjas, tanuló, eltartott'],
            r=['1919–1920\n(1919-es ügyek)', '1921–1932', '1933–1944', '1945–1949\nnépbíróság', '1945–1949\n1946:VII. tc.', '1950–1956'],
            b='Munkások és értelmiségiek: politikai vs. egyéb büntetőügyek', mu='munkás, napszámos', er='értelmiségi', pol='politikai ügy', nem='egyéb büntetőügy',
            f='Politikai ügy: izgatás, szervezkedés, államellenes és 1919-es ügyek; 1945–49-ben a népbírósági és az 1946:VII. tc. szerinti ügyek. A sorok mellett: vádlott / foglalkozás ismert. 1957 után a foglalkozás alig ismert (3%), ezért kimarad. Forrás: BFL Büntetőügyek.'),
 'en': dict(t='Who was prosecuted in political cases?', a='Occupational distribution (% of defendants with known occupation)',
            g=['industrial worker, journeyman', 'day labourer, carter', 'agriculture', 'commercial, transport, postal employee', 'clerk, official',
               'merchant, small trader, master craftsman', 'business manager, director', 'professional (teacher, journalist, lawyer, doctor, priest)', 'soldier, police', 'household, caretaker, servant', 'other, pensioner, student, dependant'],
            r=['1919–1920\n(1919 cases)', '1921–1932', '1933–1944', '1945–1949\npeople’s courts', '1945–1949\nAct VII/1946', '1950–1956'],
            b='Workers and professionals: political vs. other criminal cases', mu='worker, day labourer', er='professional', pol='political case', nem='other criminal case',
            f='Political case: incitement, organising, offences against the state and 1919 cases; in 1945–49 people’s-court cases and cases under Act VII/1946. Beside rows: defendants / occupation known. After 1957 occupations are rarely recorded (3%) and are omitted. Source: BFL criminal cases.'),
 'de': dict(t='Wer wurde in politischen Verfahren angeklagt?', a='Berufsverteilung (% der Angeklagten mit bekanntem Beruf)',
            g=['Industriearbeiter, Geselle', 'Tagelöhner, Fuhrmann', 'Landwirtschaft', 'Handels-, Verkehrs-, Postangestellter', 'Beamter, Angestellter',
               'Kaufmann, Kleinhändler, Meister', 'Unternehmensleiter, Direktor', 'Akademiker (Lehrer, Journalist, Jurist, Arzt, Pfarrer)', 'Soldat, Polizei', 'Haushalt, Hausmeister, Dienstbote', 'Sonstige, Rentner, Schüler, Angehörige'],
            r=['1919–1920\n(Verfahren zu 1919)', '1921–1932', '1933–1944', '1945–1949\nVolksgerichte', '1945–1949\nGesetz VII/1946', '1950–1956'],
            b='Arbeiter und Akademiker: politische vs. andere Strafsachen', mu='Arbeiter, Tagelöhner', er='Akademiker', pol='politisches Verfahren', nem='andere Strafsache',
            f='Politisches Verfahren: Aufwiegelung, Organisierung, Staatsdelikte und Verfahren zu 1919; 1945–49 Volksgerichts- und Verfahren nach Gesetz VII/1946. Neben den Zeilen: Angeklagte / Beruf bekannt. Nach 1957 kaum Berufsangaben (3 %), daher ausgelassen. Quelle: BFL Strafsachen.'),
 'fr': dict(t='Qui a été poursuivi dans les affaires politiques ?', a='Répartition professionnelle (% des accusés à profession connue)',
            g=['ouvrier, compagnon', 'journalier, charretier', 'agriculture', 'employé du commerce, des transports, des postes', 'employé de bureau, fonctionnaire',
               'commerçant, petit marchand, maître artisan', 'dirigeant d’entreprise, directeur', 'professions intellectuelles (enseignant, journaliste, juriste, médecin, prêtre)', 'militaire, police', 'ménage, concierge, domestique', 'autres, retraités, élèves, personnes à charge'],
            r=['1919–1920\n(affaires de 1919)', '1921–1932', '1933–1944', '1945–1949\ntribunaux populaires', '1945–1949\nloi VII/1946', '1950–1956'],
            b='Ouvriers et intellectuels : affaires politiques et autres affaires pénales', mu='ouvrier, journalier', er='intellectuel', pol='affaire politique', nem='autre affaire pénale',
            f='Affaire politique : incitation, organisation, atteintes à l’État et affaires de 1919 ; en 1945–49, affaires des tribunaux populaires et de la loi VII/1946. À côté des lignes : accusés / profession connue. Après 1957 les professions sont rarement notées (3 %) et sont omises. Source : BFL affaires pénales.'),
}
def grp(d, keys): return sum(d.get(k, 0) for k in keys)
for lang, t in L.items():
    fig, ax = plt.subplots(2, 1, figsize=(6.4, 13), gridspec_kw={'height_ratios': [1.7, 1]})
    a = ax[0]; y = np.arange(len(ROWS))
    left = np.zeros(len(ROWS))
    for j, (_, keys, col) in enumerate(M):
        v = np.array([grp(R['sorok'][r]['megoszlas'], keys) for r in ROWS])
        a.barh(y, v, left=left, color=col, label=t['g'][j], height=.72)
        for i in range(len(ROWS)):
            if v[i] >= 7: a.text(left[i] + v[i] / 2, y[i], f'{v[i]:.0f}', ha='center', va='center', fontsize=7.5, color='white' if j not in (1, 9, 10) else '#222')
        left += v
    for i, r in enumerate(ROWS):
        d = R['sorok'][r]; a.text(101, i, f"{d['vadlott']:,} / {d['foglalkozassal']:,}".replace(',', ' ' if lang != 'en' else ','), va='center', fontsize=7)
    a.set_yticks(y); a.set_yticklabels(t['r'], fontsize=8.5); a.invert_yaxis(); a.set_xlim(0, 118); a.set_xticks([0, 25, 50, 75, 100])
    a.legend(fontsize=7.4, frameon=False, loc='upper left', bbox_to_anchor=(-.32, -.04), ncol=2); a.set_title(t['a'], fontsize=11, loc='left')
    a.spines[['top', 'right']].set_visible(False)
    a = ax[1]; w = .2
    mp = [grp(R['sorok'][r]['megoszlas'], M[0][1] + M[1][1]) for r in ROWS]; mn = [grp(R['sorok'][r]['nem_politikai'], M[0][1] + M[1][1]) for r in ROWS]
    ep = [grp(R['sorok'][r]['megoszlas'], M[7][1]) for r in ROWS]; en = [grp(R['sorok'][r]['nem_politikai'], M[7][1]) for r in ROWS]
    a.bar(y - 1.5 * w, mp, w, color='#566573', label=f"{t['mu']} · {t['pol']}"); a.bar(y - .5 * w, mn, w, color='#c5cacd', label=f"{t['mu']} · {t['nem']}")
    a.bar(y + .5 * w, ep, w, color='#c0392b', label=f"{t['er']} · {t['pol']}"); a.bar(y + 1.5 * w, en, w, color='#f1b6ae', label=f"{t['er']} · {t['nem']}")
    a.set_xticks(y); a.set_xticklabels([r.replace('\n', '\n') for r in t['r']], fontsize=7); a.set_ylabel('%'); a.set_ylim(0, 75)
    a.legend(fontsize=7.5, frameon=False, loc='upper right', ncol=2); a.set_title(t['b'], fontsize=11, loc='left'); a.spines[['top', 'right']].set_visible(False)
    fig.suptitle(t['t'], fontsize=15, x=.02, ha='left'); fig.text(.02, .006, t['f'], fontsize=7.2, wrap=True)
    plt.tight_layout(rect=[0, .045, 1, .97]); plt.savefig(f'{OUT}/bunos_politikai_foglalkozas_{lang}.png', dpi=110); plt.close()
print('ok')
