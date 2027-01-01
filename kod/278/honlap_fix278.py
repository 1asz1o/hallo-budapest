# honlap_fix278.py – 278: (1) a fülök „Röviden” kerete (div.bev276) szerkeszthető és menthető a lapon, mint a többi szakasz;
# (2) „mennyit hoztak a házak” helyett pontos szöveg az évi bérjövedelemről, négy nyelven.
# Használat: python3 honlap_fix278.py <forrás lapok mappa> <cél mappa>
import sys, os, shutil

SRC, DST = sys.argv[1:3]
LANGS = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}

KOD = [
 # a szerkesztő szakaszai: a felső szinten álló bevezető keret (vagy a mentett változata) saját szakasz, '#bev276' kulccsal
 ("if(n.nodeType===1&&(n.tagName==='H4'||n.tagName==='H3')){ cur={h:n,k:pk+htxt(n),n:[]}; out.push(cur); return; }",
  "if(par===c&&n.nodeType===1&&(n.classList.contains('bev276')||(n.classList.contains('edsec')&&/^#bev276\\|/.test(n.dataset.edk||'')))){ out.push({h:null,k:'#bev276',n:[n]}); cur=null; return; }   /* 278: a „Röviden” keret szerkeszthető */\n      "
  "if(n.nodeType===1&&(n.tagName==='H4'||n.tagName==='H3')){ cur={h:n,k:pk+htxt(n),n:[]}; out.push(cur); return; }"),
 # a panel rendezése: a mentett keret a bevezető helyén marad, nem kerül új alapkeret mellé
 ("if(K){ let fu=null; for(const el of rest){ if(el.classList.contains('bev276')){ bev=el; fu=null; continue; }",
  "if(K){ let fu=null; for(const el of rest){ if(el.classList.contains('bev276')||(el.classList.contains('edsec')&&/^#bev276\\|/.test(el.dataset.edk||''))){ bev=el; fu=null; continue; }"),
]

SZOVEG = {
 'hu': [
  ('Kik birtokolták Budapest házait 1926 és 1942 között, mennyit hoztak a házak, és kik laktak bennük?',
   'Kik birtokolták Budapest házait 1926 és 1942 között, mekkora évi bérjövedelmet közöltek a házakról az ingatlancímtárak, és kik laktak bennük?'),
  ('a legrészletesebb az 1933-as címtár (tulajdonos, emeletszám, bérjövedelem).',
   'a legrészletesebb az 1933-as címtár (tulajdonos, emeletszám, a házadó alapjául szolgáló évi bérjövedelem pengőben).'),
  ('Mennyit hozott egy ház, és milyen volt a környéke? Az érték közelítője az 1933-as címtár évi bérjövedelme; a forró pont-próba azt mutatja, hol tömörülnek a magas vagy az alacsony értékek erősebben, mint véletlenül várható.',
   'Mekkora évi bérjövedelmet közölt egy házról az 1933-as ingatlancímtár, és milyen volt a ház környéke? A bérjövedelem a házadó alapjául szolgáló évi összeg pengőben (az adóköteles és az adómentes rész együtt), nem a ténylegesen beszedett lakbér; a ház értékét csak közelíti. A forró pont-próba azt mutatja, hol tömörülnek a magas vagy az alacsony bérjövedelmű házak erősebben, mint véletlenül várható.'),
 ],
 'en': [
  ('Who owned the houses of Budapest between 1926 and 1942, what did the houses yield, and who lived in them?',
   'Who owned the houses of Budapest between 1926 and 1942, what annual rental income did the property directories record for the houses, and who lived in them?'),
  ('the most detailed is the 1933 directory (owner, number of storeys, rental income).',
   'the most detailed is the 1933 directory (owner, number of storeys, annual rental income in pengő on which the house tax was assessed).'),
  ('What did a house yield, and what were its surroundings like? Value is approximated by the annual rental income in the 1933 directory; the hot-spot test shows where high or low values cluster more strongly than chance would lead us to expect.',
   'What annual rental income did the 1933 property directory record for a house, and what were its surroundings like? The rental income is the annual amount in pengő on which the house tax was assessed (taxable and tax-exempt parts together), not the rent actually collected; it only approximates the value of the house. The hot-spot test shows where houses with high or low rental income cluster more strongly than chance would lead us to expect.'),
 ],
 'de': [
  ('Wem gehörten die Häuser Budapests zwischen 1926 und 1942, was warfen sie ab, und wer wohnte darin?',
   'Wem gehörten die Häuser Budapests zwischen 1926 und 1942, welchen jährlichen Mietertrag verzeichneten die Immobilienverzeichnisse für sie, und wer wohnte darin?'),
  ('am ausführlichsten ist das Verzeichnis von 1933 (Eigentümer, Geschosszahl, Mieteinnahmen).',
   'am ausführlichsten ist das Verzeichnis von 1933 (Eigentümer, Geschosszahl, jährlicher Mietertrag in Pengő, nach dem die Haussteuer bemessen wurde).'),
  ('Was warf ein Haus ab, und wie war seine Umgebung? Näherungswert ist der jährliche Mietertrag im Verzeichnis von 1933; der Hotspot-Test zeigt, wo sich hohe oder niedrige Werte stärker ballen, als zufällig zu erwarten wäre.',
   'Welchen jährlichen Mietertrag verzeichnete das Immobilienverzeichnis von 1933 für ein Haus, und wie war seine Umgebung? Der Mietertrag ist der jährliche Betrag in Pengő, nach dem die Haussteuer bemessen wurde (steuerpflichtiger und steuerfreier Teil zusammen), nicht die tatsächlich eingenommene Miete; den Wert des Hauses gibt er nur näherungsweise wieder. Der Hotspot-Test zeigt, wo sich Häuser mit hohem oder niedrigem Mietertrag stärker ballen, als zufällig zu erwarten wäre.'),
 ],
 'fr': [
  ('Qui possédait les immeubles de Budapest entre 1926 et 1942, que rapportaient-ils et qui y habitait ?',
   'Qui possédait les immeubles de Budapest entre 1926 et 1942, quel revenu locatif annuel les registres immobiliers indiquaient-ils pour eux, et qui y habitait ?'),
  ('le plus détaillé est l’annuaire de 1933 (propriétaire, nombre d’étages, revenu locatif).',
   'le plus détaillé est l’annuaire de 1933 (propriétaire, nombre d’étages, revenu locatif annuel en pengő servant d’assiette à l’impôt sur les maisons).'),
  ('Que rapportait un immeuble, et quel était son environnement ? La valeur est approchée par le revenu locatif annuel de l’annuaire de 1933 ; le test des points chauds montre où les valeurs élevées ou faibles se regroupent plus fortement que ne le voudrait le hasard.',
   'Quel revenu locatif annuel le registre immobilier de 1933 indiquait-il pour un immeuble, et quel était son environnement ? Ce revenu est le montant annuel en pengő sur lequel l’impôt sur les maisons était assis (parties imposable et exonérée réunies), non le loyer effectivement perçu ; il n’approche que la valeur de l’immeuble. Le test des points chauds montre où les immeubles à revenu locatif élevé ou faible se regroupent plus fortement que ne le voudrait le hasard.'),
 ],
}

if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, symlinks=False)
for lang, f in LANGS.items():
    p = os.path.join(DST, f); t = open(p, encoding='utf-8').read()
    for old, new in KOD + SZOVEG[lang]:
        c = t.count(old)
        if c != 1: raise SystemExit(f'{lang}: {c} találat: {old[:80]}')
        t = t.replace(old, new)
        print(lang, 'ok', old[:60])
    open(p, 'w', encoding='utf-8').write(t)
