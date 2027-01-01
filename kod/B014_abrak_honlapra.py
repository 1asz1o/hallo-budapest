"""B014 – A B011 (telefon, háztulajdon) és B012 (cégelit a bíróság előtt) ábráinak honlapra szánt,
álló formátumú, négynyelvű változata, belső lépésszám nélkül.
Kimenet: out/bunos_telefon_haz_{hu,en,de,fr}.png, out/bunos_cegelit_{hu,en,de,fr}.png"""
import json, os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
OUT = '/home/claude/b014/out'; os.makedirs(OUT, exist_ok=True)
R11 = json.load(open('/home/claude/b011/out/B011_eredmenyek.json')); R12 = json.load(open('/home/claude/b012/out/B012_eredmenyek.json'))
K = ['1919–1920', '1921–1944', '1945–1949', '1950–1957']
FG = ['ipari munkás, segéd', 'hivatalnok, tisztviselő', 'kereskedő, önálló iparos', 'újságíró, író, művész', 'jogász, orvos, mérnök']
RT = ['rt. igazgatóság', 'rt./kft. cégjegyző', 'egyéb cég jegyzője (szövetkezet, kkt., egyéni cég)', 'egyéni cégtulajdonos (saját néven)']
VT = ['háborús és népellenes bűntett (népbíróság)', 'igazolási eljárás', 'a demokratikus államrend elleni (1946:VII.)', 'egyéb']
L = {
 'hu': dict(t1='Kinek volt telefonja, háza?', a='A címmel ismert vádlottak közül (%)', s1='saját nevén telefon a lakcímén', s2='családtag nevén telefon', s3='a ház tulajdonosa',
            nt='nincs tulajdonosi jegyzék', b='Saját nevén telefon, foglalkozás szerint (%)',
            fg=['ipari munkás, segéd', 'hivatalnok, tisztviselő', 'kereskedő, önálló iparos', 'újságíró, író, művész', 'jogász, orvos, mérnök'],
            f1='Párosítás: azonos név és azonos lakcím, a forrás legfeljebb 7 évre az ügytől. Véletlen névpárosítással ≤0,02%. Forrás: BFL Büntetőügyek; telefonkönyvek 1906–1950; háztulajdonosi jegyzékek 1926–1942.',
            t2='A háború előtti cégelit a bíróság előtt', c='1945–1949-ben vádlott lett (a csoport %-a)',
            rt=['rt. igazgatósági tag, igazgató', 'rt./kft. cégjegyző', 'szövetkezet, kkt., egyéni cég jegyzője', 'egyéni cég tulajdonosa', 'összevetés: 1936-os telefon-\nelőfizetők (nem elit)'],
            d='Milyen eljárásban? (1945–1949, %)', mind='minden vádlott', elit='a cégelit tagjai',
            vt=['háborús, népellenes bűntett\n(népbíróság)', 'igazolási eljárás', 'demokratikus államrend\nelleni', 'egyéb'],
            e='A cégelit aránya a vádlottak között, évenként (%)',
            f2='Elit: 1920–1944 közjegyzői cégjegyzési okiratok szereplői. Névpárosítás ritka nevekre; kb. kétharmaduk valódi, ezért az arányok felülbecsültek – a lényeg az összevetéshez mért különbség. Forrás: BFL Büntetőügyek, BFL közjegyzői iratok.'),
 'en': dict(t1='Who had a telephone, or a house?', a='Share of defendants with a known address (%)', s1='telephone in own name at address', s2='telephone in a family member’s name', s3='owner of the house',
            nt='no owner register', b='Telephone in own name, by occupation (%)',
            fg=['industrial worker', 'clerk, official', 'merchant, master craftsman', 'journalist, writer, artist', 'lawyer, doctor, engineer'],
            f1='Matching: same name and same address, source within 7 years of the case. Random name pairing gives ≤0.02%. Sources: BFL criminal cases; telephone directories 1906–1950; house-owner registers 1926–1942.',
            t2='The pre-war business elite in court', c='Became a defendant in 1945–1949 (% of group)',
            rt=['joint-stock co. board member, director', 'company signatory (Rt./Kft.)', 'cooperative, partnership, sole firm signatory', 'sole proprietor', 'comparison: 1936 telephone\nsubscribers (non-elite)'],
            d='In what kind of proceedings? (1945–1949, %)', mind='all defendants', elit='business elite',
            vt=['war crimes, crimes against\nthe people (people’s court)', 'screening (igazolás)', 'against the democratic\norder', 'other'],
            e='Business elite among defendants, by year (%)',
            f2='Elite: persons in notarial company-signature deeds 1920–1944. Name matching on rare names; about two-thirds are genuine, so rates are overestimated – what matters is the difference to the comparison group. Sources: BFL criminal cases, BFL notarial records.'),
 'de': dict(t1='Wer hatte Telefon oder ein Haus?', a='Anteil der Angeklagten mit bekannter Adresse (%)', s1='Telefon auf eigenen Namen an der Adresse', s2='Telefon auf ein Familienmitglied', s3='Eigentümer des Hauses',
            nt='kein Eigentümerverzeichnis', b='Telefon auf eigenen Namen, nach Beruf (%)',
            fg=['Industriearbeiter', 'Beamter, Angestellter', 'Kaufmann, Meister', 'Journalist, Schriftsteller, Künstler', 'Jurist, Arzt, Ingenieur'],
            f1='Abgleich: gleicher Name und gleiche Adresse, Quelle höchstens 7 Jahre vom Verfahren entfernt. Zufällige Namenspaarung ≤0,02 %. Quellen: BFL Strafsachen; Telefonbücher 1906–1950; Hausbesitzerverzeichnisse 1926–1942.',
            t2='Die Wirtschaftselite der Vorkriegszeit vor Gericht', c='1945–1949 angeklagt (% der Gruppe)',
            rt=['AG-Vorstand, Direktor', 'Firmenzeichner (AG/GmbH)', 'Zeichner von Genossenschaft, OHG, Einzelfirma', 'Einzelunternehmer', 'Vergleich: Telefonteilnehmer\n1936 (keine Elite)'],
            d='In welchem Verfahren? (1945–1949, %)', mind='alle Angeklagten', elit='Wirtschaftselite',
            vt=['Kriegs- und Volksverbrechen\n(Volksgericht)', 'Überprüfungsverfahren', 'gegen die demokratische\nOrdnung', 'sonstige'],
            e='Anteil der Wirtschaftselite an den Angeklagten, nach Jahr (%)',
            f2='Elite: Personen in notariellen Firmenzeichnungsurkunden 1920–1944. Namensabgleich bei seltenen Namen; etwa zwei Drittel echt, daher überschätzte Raten – entscheidend ist der Abstand zur Vergleichsgruppe. Quellen: BFL Strafsachen, BFL Notariatsakten.'),
 'fr': dict(t1='Qui avait le téléphone, ou un immeuble ?', a='Part des accusés à adresse connue (%)', s1='téléphone à son nom à l’adresse', s2='téléphone au nom d’un proche', s3='propriétaire de l’immeuble',
            nt='pas de registre des propriétaires', b='Téléphone à son nom, selon la profession (%)',
            fg=['ouvrier', 'employé, fonctionnaire', 'commerçant, maître artisan', 'journaliste, écrivain, artiste', 'juriste, médecin, ingénieur'],
            f1='Appariement : même nom et même adresse, source à moins de 7 ans de l’affaire. Appariement aléatoire des noms : ≤0,02 %. Sources : BFL affaires pénales ; annuaires 1906–1950 ; registres des propriétaires 1926–1942.',
            t2='L’élite économique d’avant-guerre devant les tribunaux', c='Accusés en 1945–1949 (% du groupe)',
            rt=['administrateur, directeur de SA', 'signataire de société (SA/SARL)', 'signataire de coopérative, SNC, entreprise individuelle', 'entrepreneur individuel', 'comparaison : abonnés au\ntéléphone 1936 (hors élite)'],
            d='Dans quelle procédure ? (1945–1949, %)', mind='tous les accusés', elit='élite économique',
            vt=['crimes de guerre et contre\nle peuple (tribunal populaire)', 'procédure d’épuration', 'contre l’ordre\ndémocratique', 'autres'],
            e='Part de l’élite économique parmi les accusés, par année (%)',
            f2='Élite : personnes des actes notariés de signature sociale 1920–1944. Appariement des noms rares ; environ deux tiers sont exacts, d’où des taux surestimés – l’essentiel est l’écart avec le groupe de comparaison. Sources : BFL affaires pénales, actes notariés BFL.'),
}
def clean(a): a.spines[['top', 'right']].set_visible(False)
for lang, t in L.items():
    dec = (lambda v: f'{v:.1f}'.replace('.', ',')) if lang in ('hu', 'de', 'fr') else (lambda v: f'{v:.1f}')
    # ---- 1. telefon, ház
    fig, ax = plt.subplots(2, 1, figsize=(6.4, 11), gridspec_kw={'height_ratios': [1, 1.25]})
    a = ax[0]; x = np.arange(4)
    s1 = [R11['korszak'][k]['telefon']['arany'] for k in K]; s2 = [R11['korszak'][k]['haztartas_telefon']['arany'] for k in K]
    s3 = [R11['korszak'][k]['haztulajdonos']['arany'] for k in K]
    a.bar(x - .27, s1, .27, color='#1f5f8b', label=t['s1']); a.bar(x, s2, .27, color='#7fb3d5', label=t['s2'])
    a.bar(x + .27, [v or 0 for v in s3], .27, color='#b9770e', label=t['s3'])
    for i, v in enumerate(s1): a.text(i - .27, v + .12, dec(v), ha='center', fontsize=8.5)
    a.text(3 + .27, .15, t['nt'], rotation=90, fontsize=7, ha='center', va='bottom', color='#777')
    a.set_xticks(x); a.set_xticklabels(K); a.set_ylim(0, 7.5); a.legend(fontsize=8.5, frameon=False, loc='upper left'); a.set_title(t['a'], fontsize=12, loc='left'); clean(a)
    a = ax[1]; cols = ['#566573', '#45b39d', '#b9770e', '#8e44ad', '#c0392b']; w = .16
    for j, g in enumerate(FG):
        vals = [(R11['foglalkozas'][k].get(g) or {}).get('arany') for k in K]
        a.bar(x + (j - 2) * w, [v or 0 for v in vals], w, color=cols[j], label=t['fg'][j])
    a.set_xticks(x); a.set_xticklabels(K); a.legend(fontsize=8.5, frameon=False, loc='upper left'); a.set_title(t['b'], fontsize=12, loc='left'); a.set_ylim(0, 30); clean(a)
    fig.suptitle(t['t1'], fontsize=15, x=.02, ha='left'); fig.text(.02, .006, t['f1'], fontsize=7.3, wrap=True)
    plt.tight_layout(rect=[0, .045, 1, .97]); plt.savefig(f'{OUT}/bunos_telefon_haz_{lang}.png', dpi=110); plt.close()
    # ---- 2. cégelit
    D = R12['korszak']['1945–1949']
    fig, ax = plt.subplots(3, 1, figsize=(6.4, 13.5), gridspec_kw={'height_ratios': [1.1, 1, .8]})
    a = ax[0]; vals = [D['reteg_perben'][r]['arany'] for r in RT] + [D['kontroll_1936_telefon']['arany']]
    y = np.arange(5) * 1.6; a.barh(y, vals, .75, color=['#8e1b1b'] * 4 + ['#999999'])
    for i, v in enumerate(vals): a.text(v + .2, y[i], dec(v), va='center', fontsize=9); a.text(0, y[i] - .48, t['rt'][i].replace('\n', ' '), fontsize=8.5, va='bottom')
    a.set_yticks([]); a.invert_yaxis(); a.set_ylim(y[-1] + .6, -1.1); a.set_xlim(0, 20); a.set_title(t['c'], fontsize=12, loc='left'); clean(a)
    a = ax[1]; y = np.arange(4) * 1.5
    a.barh(y - .2, [D['vadtipus'][v]['mindenki'] for v in VT], .4, color='#999999', label=t['mind'])
    a.barh(y + .2, [D['vadtipus'][v]['elit'] for v in VT], .4, color='#8e1b1b', label=t['elit'])
    for i, v in enumerate(VT): a.text(0, y[i] - .45, t['vt'][i].replace('\n', ' '), fontsize=8.5, va='bottom')
    a.set_yticks([]); a.set_ylim(y[-1] + .6, -1.0); a.set_xlim(0, 52); a.legend(fontsize=8.5, frameon=False, loc='lower right'); a.set_title(t['d'], fontsize=12, loc='left'); clean(a)
    a = ax[2]; ev = D['evek']; Y = sorted(ev); v = [100 * ev[k]['elit'] / ev[k]['mindenki'] for k in Y]
    a.bar(range(len(Y)), v, color='#8e1b1b'); a.set_xticks(range(len(Y))); a.set_xticklabels(Y)
    for i, z in enumerate(v): a.text(i, z + .08, dec(z), ha='center', fontsize=9)
    a.set_ylim(0, 5.2); a.set_title(t['e'], fontsize=12, loc='left'); clean(a)
    fig.suptitle(t['t2'], fontsize=15, x=.02, ha='left'); fig.text(.02, .006, t['f2'], fontsize=7.3, wrap=True)
    plt.tight_layout(rect=[0, .045, 1, .97]); plt.savefig(f'{OUT}/bunos_cegelit_{lang}.png', dpi=110); plt.close()
print(sorted(os.listdir(OUT)))
