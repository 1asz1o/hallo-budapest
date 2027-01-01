# 246 – a cégfülek „Ábrák” része: az ábrák a fülön, beágyazva jelennek meg; a kép kattintásra nagyítva
# nyílik (a lapon belüli nagyítóban), a PDF letöltésként. Az új lapon nyíló (target="_blank") képlinkek a
# beágyazott oldalon nem töltődtek be, ezért mind a négy nyelven megszűnnek.
import re, sys
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site243/pub/'
ZOOMFN = "function hbZoom(u){ const z=document.getElementById('zoom'); z.querySelector('img').src=u; z.style.display='grid'; }\n"
IMGSTYLE = 'width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in'
LI = re.compile(r'<li><a href="([^"]+)\.png" target="_blank" rel="noopener">(.*?)</a> \(<a href="[^"]+\.pdf" target="_blank" rel="noopener">PDF</a>\)(?:<br><span class="abraal">(.*?)</span>)?</li>', re.S)
YR = re.compile(r'<li>([^<]*?): \$\{TEMA_EVEK\.cegek\.map\(x=>`<a href="([^"]*?)\$\{x\.ev\}\.png" target="_blank" rel="noopener">\$\{x\.ev\}</a>`\)\.join\(\' · \'\)\}</li>')

def cegabra(block):
    h4 = re.match(r'const CEGABRA=`(<h4>[^<]*</h4>)<ul class="abrak">', block).group(1)
    figs = []
    for p, title, cap in LI.findall(block):
        f = (f'<p class="abracim"><b>{title}</b> (<a href="{p}.pdf" download>PDF</a>)</p>'
             f'<img src="{p}.png" alt="{title}" style="{IMGSTYLE}" loading="lazy" onclick="hbZoom(this.src)">')
        if cap: f += f'<p class="abraal">{cap}</p>'
        figs.append(f)
    assert len(figs) == 4, len(figs)
    lab, pre = YR.search(block).groups()
    yrs = (f'<p class="muted">{lab}: ${{TEMA_EVEK.cegek.map(x=>`<a href="#" onclick="event.preventDefault();hbZoom(\'{pre}${{x.ev}}.png\')">${{x.ev}}</a>`).join(\' · \')}}</p>')
    js = 'const CEGABRA_F=[' + ','.join('`' + f + '`' for f in figs) + '];\n'
    js += 'function cegAbra(kihagy){ return `' + h4 + '`+CEGABRA_F.filter((f,i)=>i+1!==kihagy).join(\'\')+`' + yrs + '`; }\n'
    js += 'const CEGABRA=cegAbra(0);'
    return js

bad = 0
for f in ['index.html', 'en/index.html', 'de/index.html', 'fr/index.html']:
    s = open(B + f, encoding='utf-8').read()
    i = s.find('const CEGABRA='); j = s.find('</ul>`;', i) + len('</ul>`;')
    if i < 0 or j < len('</ul>`;'): print('HIBA: nincs CEGABRA', f); bad += 1; continue
    s = s[:i] + ZOOMFN + cegabra(s[i:j]) + s[j:]
    # a Változások alfül a 2. ábrát már a szövegben mutatja: ott a listából kimarad
    n = len(re.findall(r'</p>`\+CEGABRA\+', s))
    vi = s.find('async function viewCegValt'); vj = s.find('\nasync function', vi + 10)
    body = s[vi:vj]
    if body.count('+CEGABRA+') != 1: print('HIBA: viewCegValt', f, body.count('+CEGABRA+')); bad += 1
    s = s[:vi] + body.replace('+CEGABRA+', '+cegAbra(2)+') + s[vj:]
    # beágyazott képek: a körülöttük lévő, új lapon nyíló link helyett nagyítás kattintásra
    s, k1 = re.subn(r'<a href="((?:\.\./)?img/[^"]+\.png)" target="_blank" rel="noopener">(<img [^>]*?)style="([^"]*)"([^>]*)></a>',
                    lambda m: f'{m.group(2)}style="{m.group(3)};cursor:zoom-in"{m.group(4)} onclick="hbZoom(this.src)">', s)
    # PDF: letöltés
    s, k2 = re.subn(r'<a href="((?:\.\./)?img/[^"]+\.pdf)" target="_blank" rel="noopener">', r'<a href="\1" download>', s)
    left = re.findall(r'<a href="(?:\.\./)?img/[^"]*" target="_blank"', s)
    print(f, 'képlink→nagyítás', k1, 'pdf→letöltés', k2, 'maradt', len(left))
    if left: bad += 1
    open(B + f, 'w', encoding='utf-8').write(s)
print('hibák:', bad)
