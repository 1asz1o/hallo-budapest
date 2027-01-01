# 247 – (1) szerzői szerkesztő 2. változat: formázósáv, HTML-nézet, szakaszonkénti mentés;
#       (2) a panelrendező szerkesztés közben szünetel, és a szerkesztő által átnevezett alcímet eredeti neve szerint sorolja;
#       (3) Technikatörténet: a számformátum-táblázat és a kötetek megjegyzései nyitva, az év számformája alatt
#           (nem a csukott „Részletesen” blokkban); az 1945–47-es ábra kétszer szereplő képaláírása egyszer.
import re, sys
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site243/pub/'
ED = open('/mnt/user-data/outputs/AI_BP_TELEFON/03_kod/247/szerkeszto_v2.js', encoding='utf-8').read().rstrip('\n')
TECH = {'index.html': ['Számformátumok', 'A kötetek megjegyzései'], 'en/index.html': ['Number formats', 'Notes in the volumes'],
        'de/index.html': ['Nummernformate', 'Anmerkungen der Bände'], 'fr/index.html': ['Formats de numéros', 'Remarques des volumes']}
CSERE = [
 ("const run=()=>{ mo.disconnect(); try{ nrmRun(full); nrmCtrl(); nrmLeg(); }catch(e){ console.warn('nrm',e); } full=false; go(); };",
  "const run=()=>{ mo.disconnect(); try{ if(!document.body.classList.contains('ed-szerk')){ nrmRun(full); nrmCtrl(); nrmLeg(); } }catch(e){ console.warn('nrm',e); } full=false; go(); };"),
 ("for(const s of secs){ const t=s.h.textContent.trim(); let r=NRM_R[t]||'ev';",
  "for(const s of secs){ const t=(s.h.dataset.nrm||s.h.textContent).trim(); let r=NRM_R[t]||'ev'; const sz=!!s.h.dataset.edh;"),
 ("    if(r==='evk'){ s.h.textContent=NRM_T.nev.evk; r='ev'; }",
  "    if(r==='evk'){ if(!sz) s.h.textContent=NRM_T.nev.evk; r='ev'; }"),
 ("    else if(NRM_T.nev[r]&&r!=='reszl') s.h.textContent=NRM_T.nev[r];",
  "    else if(NRM_T.nev[r]&&r!=='reszl'&&!sz) s.h.textContent=NRM_T.nev[r];"),
 ("    if(/^1[89]\\d\\d\\s?:\\s*/.test(s.h.textContent)){",
  "    if(!sz&&/^1[89]\\d\\d\\s?:\\s*/.test(s.h.textContent)){"),
]
bad = 0
for f, (h1, h2) in TECH.items():
    s = open(B + f, encoding='utf-8').read()
    i = s.find('/* Halló, Budapest! – szerzői szövegszerkesztő'); j = s.find('</script>', i)
    if i < 0 or j < 0: print('HIBA szerkesztő', f); bad += 1; continue
    s = s[:i] + ED + '\n' + s[j:]
    for a, b in CSERE:
        if s.count(a) != 1: print('HIBA csere', f, s.count(a), a[:60]); bad += 1; continue
        s = s.replace(a, b)
    for h in (h1, h2):
        a = f'"{h}": "reszl"'
        if s.count(a) != 1: print('HIBA NRM_R', f, h, s.count(a)); bad += 1; continue
        s = s.replace(a, f'"{h}": "ev"')
    vi = s.find('async function viewTech'); vj = s.find('\n/* ---', vi)
    body = s[vi:vj]
    body2, k = re.subn(r'(<p class="abraal">)(.*?)(</p>) \((<a href="[^"]+\.pdf" download>PDF</a>)\)<br><span class="abraal">.*?</span>',
                       r'\1\2 (\4)\3', body, flags=re.S)
    if k != 1: print('HIBA képaláírás', f, k); bad += 1
    s = s[:vi] + body2 + s[vj:]
    open(B + f, 'w', encoding='utf-8').write(s)
    print(f, 'kész')
print('hibák:', bad)
