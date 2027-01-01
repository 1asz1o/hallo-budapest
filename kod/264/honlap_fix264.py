# 264 – Háztulajdon (1926, 1931, 1933, 1938, 1942): a Mutató-lista témák szerint, három alcím alatt:
# Jelleg (beépítés), Tulajdon (tulajdonostípus, helyben lakás), Bérszint (bérjövedelem és szóródása).
# A Változások alfül listája marad időszakok szerint. Használat: honlap_fix264.py be.html ki.html hu|en|de|fr
import sys, re
be, ki, lang = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(be, encoding='utf-8').read()
FEJ = {'hu': ('Jelleg', 'Tulajdon', 'Bérszint'), 'en': ('Character', 'Ownership', 'Rent level'),
       'de': ('Charakter', 'Eigentum', 'Mietniveau'), 'fr': ('Caractère', 'Propriété', 'Niveau des loyers')}[lang]

def egy(regi, uj):
    global h
    n = h.count(regi); assert n == 1, (regi[:80], n); h = h.replace(regi, uj)

def re1(minta, csere):
    global h
    t = re.findall(minta, h); assert len(t) == 1, (minta[:80], len(t)); h = re.sub(minta, csere, h, count=1)

# stílus
egy('body.light .sect h3{color:var(--paper-muted)}',
    'body.light .sect h3{color:var(--paper-muted)}\n.sect h4.tema{font-size:12px;font-weight:600;margin:12px 0 4px;padding-bottom:2px;border-bottom:1px solid rgba(127,127,127,.25)}'
    '\n.sect h4.tema:first-of-type{margin-top:2px}\n.sect .temaal{font-size:11px;opacity:.75;margin:8px 0 2px}')

# témák és segédfüggvény a HAZ_MUTATO elé
SEG = ("const HAZ_TEMA={em:'j',villa:'j',kf:'j',lift:'j',uj:'j',ceg:'t',kozt:'t',uo:'t',tars:'t',helyben:'t',n:'t',ber:'b',b33:'b',ak17:'b',fr_gini:'b',fr_kev:'b',fr_tord:'b'};\n"
       "const HAZ_TEMA_FEJ={j:'" + FEJ[0] + "',t:'" + FEJ[1] + "',b:'" + FEJ[2] + "'};\n"
       "function hazTemak(M,_r,szur,bTold){   // a mutatók három témában (Jelleg, Tulajdon, Bérszint); üres téma kimarad\n"
       "  const e=Object.entries(M).filter(szur||(()=>true));\n"
       "  return ['j','t','b'].map(t=>{ const s=e.filter(([k])=>(HAZ_TEMA[k]||'t')===t), tt=t==='b'&&bTold?bTold:'';\n"
       "    return s.length||tt?`<h4 class=\"tema\">${HAZ_TEMA_FEJ[t]}</h4>${s.map(_r).join('')}${tt}`:''; }).join(''); }\n")
egy('const HAZ_MUTATO = {', SEG + 'const HAZ_MUTATO = {')

# 1933: a két blokk egy lesz; a „Városszövet” tördeltség-mutatói a Bérszint alá kerülnek, kis alcímmel
re1(r"\$\{Object\.entries\(HAZ_MUTATO\)\.filter\(\(\[k,m\]\)=>!m\.csop\)\.map\(_hr\)\.join\(''\)\}</div>\s*<div class=\"sect\"><h3>([^<]*)</h3>\$\{Object\.entries\(HAZ_MUTATO\)\.filter\(\(\[k,m\]\)=>m\.csop\)\.map\(_hr\)\.join\(''\)\}",
    lambda m: "${hazTemak(HAZ_MUTATO,_hr,([k,m])=>!m.csop,`<div class=\"temaal\">" + m.group(1) + "</div>${Object.entries(HAZ_MUTATO).filter(([k,m])=>m.csop).map(_hr).join('')}`)}")
# 1942, 1938
for M in ('H42M', 'H38M'):
    re1(r"(<div class=\"sect\"><h3>[^<]*</h3>)\$\{Object\.entries\(" + M + r"\)\.map\(_r\)\.join\(''\)\}",
        lambda m, M=M: m.group(1) + "${hazTemak(" + M + ",_r)}")
# 1926, 1931 (a változásmutató a Változások alfülön marad)
for M in ('H26M', 'H31M'):
    re1(r"(<div class=\"sect\"><h3>[^<]*</h3>)\$\{Object\.entries\(" + M + r"\)\.filter\(\(\[k\]\)=>!VALTOZAS_KULON\[k\]\)\.map\(_r\)\.join\(''\)\}",
        lambda m, M=M: m.group(1) + "${hazTemak(" + M + ",_r,([k])=>!VALTOZAS_KULON[k])}")
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, len(h))
