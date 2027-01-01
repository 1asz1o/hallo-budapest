# honlap_fix279.py – 279: a statisztikai „lift” (megfigyelt ÷ véletlenül várható gyakoriság) helyett „gyakorisági arány”,
# a „cellaszám” helyett „a cellákban álló szám”; a felvonó jelentésű „lift” marad. Négy nyelv.
# Használat: python3 honlap_fix279.py <forrás lapok mappa> <cél mappa>
import sys, os, re, shutil

SRC, DST = sys.argv[1:3]
LANGS = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
# (régi, új, várt darabszám)
CSERE = {
 'hu': [
  ('A cellaszám a lift, a szín a z-érték', 'A cellákban álló szám a gyakorisági arány, a szín a z-érték', 1),
  ('a felirat a lift ott, ahol', 'a felirat a gyakorisági arány ott, ahol', 1),
  ('ln(lift a legfelső bérötödben ÷ lift a legalsóban)', 'ln(a legfelső bérötöd gyakorisági aránya ÷ a legalsóé)', 1),
  ('a felirat a lift, ahol |z| ≥ 2.', 'a felirat a gyakorisági arány, ahol |z| ≥ 2.', 2),
  ('Ágazatonként a lift: a cégtulajdonú', 'Ágazatonként a gyakorisági arány: a cégtulajdonú', 1),
  ('A lift a megfigyelt gyakoriság', 'A gyakorisági arány a megfigyelt gyakoriság', 6),
  ('a cellaszám csak 1,5 felett vagy 0,5 alatt látszik', 'a cellákban álló szám csak 1,5 felett vagy 0,5 alatt látszik', 1),
 ],
 'en': [
  ('The cell value is the lift,', 'The number in each cell is the frequency ratio,', 1),
  ('the label gives the lift where', 'the label gives the frequency ratio where', 3),
  ('ln(lift in the top rent quintile ÷ lift in the bottom quintile)', 'ln(frequency ratio in the top rent quintile ÷ in the bottom quintile)', 1),
  ('Lift by sector:', 'Frequency ratio by sector:', 1),
  ('Lift is the observed frequency', 'The frequency ratio is the observed frequency', 6),
 ],
 'de': [
  ('Der Zellwert ist der Lift,', 'Der Zellwert ist das Häufigkeitsverhältnis,', 1),
  ('die Beschriftung gibt den Lift an', 'die Beschriftung gibt das Häufigkeitsverhältnis an', 3),
  ('ln(Lift im obersten Mietertragsfünftel ÷ Lift im untersten)', 'ln(Häufigkeitsverhältnis: oberstes ÷ unterstes Mietertragsfünftel)', 1),
  ('Lift je Branche:', 'Häufigkeitsverhältnis je Branche:', 1),
  ('Der Lift ist die beobachtete Häufigkeit', 'Das Häufigkeitsverhältnis ist die beobachtete Häufigkeit', 1),
  ('Lift ist die beobachtete Häufigkeit', 'Das Häufigkeitsverhältnis ist die beobachtete Häufigkeit', 5),
 ],
 'fr': [
  ('La valeur de la cellule est le lift,', 'La valeur de la cellule est le rapport de fréquence,', 1),
  ('l’étiquette donne le lift là où', 'l’étiquette donne le rapport de fréquence là où', 3),
  ('ln(lift dans le quintile de loyer le plus élevé ÷ lift dans le plus bas)', 'ln(rapport de fréquence, quintile de loyer le plus élevé ÷ le plus bas)', 1),
  ('Lift par secteur :', 'Rapport de fréquence par secteur :', 1),
  ('Le lift est la fréquence observée', 'Le rapport de fréquence est la fréquence observée', 6),
  ("lift:{nev:'Lift (%)'", "lift:{nev:'Ascenseur (%)'", 1),   # a francia jelmagyarázatban a felvonó neve
 ],
}

if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, symlinks=False)
for lang, f in LANGS.items():
    p = os.path.join(DST, f); t = open(p, encoding='utf-8').read()
    for old, new, n in CSERE[lang]:
        c = t.count(old)
        if c != n: raise SystemExit(f'{lang}: {c} találat (várt {n}): {old}')
        t = t.replace(old, new)
    open(p, 'w', encoding='utf-8').write(t)
    rest = [t[max(0, m.start()-50):m.start()+40].replace('\n', ' ') for m in re.finditer(r'(?i)\blift\b', re.sub(r'base64,[A-Za-z0-9+/=]+', '', t))]
    print(lang, 'maradt „lift”:', len(rest))
    for r in rest: print('   ', r)
