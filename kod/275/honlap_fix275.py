#!/usr/bin/env python3
"""275 – Válságjelenségek fül a honlapon (hu, en, de, fr).

Használat: python3 honlap_fix275.py <be_mappa> <ki_mappa> <abra_mappa>
  be_mappa:   a közzétett lapok másolata (index.html, en/, de/, fr/)
  ki_mappa:   ide íródnak a módosított lapok
  abra_mappa: 275_idovonal_{hu,en,de,fr}.png

Teendők nyelvenként:
  1. CSS: új ikonszín (.ico.z);
  2. menü: „Válságjelenségek” a Közös csoport elején (#valsag);
  3. útvonal: 'valsag' az engedélyezett nézetek közé, valsag:viewValsag a nézettérképbe;
  4. viewValsag(): szöveges lap az idővonal-ábrával (adat-URI) és kilenc fordulóponttal.
"""
import base64, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content275 import L, TP_HASH

NBSP = '\u00a0'
LAPOK = [('hu', 'index.html'), ('en', 'en/index.html'), ('de', 'de/index.html'), ('fr', 'fr/index.html')]
BOX = 'margin:14px 0;padding:10px 12px;border-left:3px solid #9ECAE1'


def tipo(s, lang):
    """Nyelvi tipográfia: hu/fr ezres tagolás nem törő szóközzel; fr: nem törő szóköz ? : ; % előtt."""
    if lang in ('hu', 'fr'):
        s = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', NBSP, s)
    if lang == 'fr':
        s = re.sub(r' ([?:;%»])', NBSP + r'\1', s)
        s = s.replace('« ', '«' + NBSP)
    return s


def esc(s, lang):
    s = tipo(s, lang)
    assert '`' not in s and '${' not in s and '\\' not in s, s
    return html.escape(s, quote=False)


def lap(lang, img_b64):
    c = L[lang]
    e = lambda s: esc(s, lang)
    lab = [e(x) for x in c['lab']]
    p = [f'<div class="in"><h2>{e(c["h2"])}</h2>']
    for par in c['intro']:
        p.append(f'<p>{e(par)}</p>')
    p.append(f'<img src="data:image/png;base64,{img_b64}" alt="{html.escape(tipo(c["alt"], lang), quote=True)}" '
             f'style="width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)">')
    p.append(f'<p class="muted">{e(c["cap"])}</p>')
    assert len(c['tp']) == 9
    for i, tp in enumerate(c['tp']):
        assert len(tp['h']) == len(TP_HASH[i]), (lang, i)
        links = ' · '.join(f'<a href="#{hsh}">{e(lbl)}</a>' for hsh, lbl in zip(TP_HASH[i], tp['h']))
        li = ''.join(f'<li>{e(x)}</li>' for x in tp['d'])
        p.append(f'<div class="sect" data-k275="{i + 1}" style="{BOX}"><h3 style="margin:0 0 6px">{e(tp["t"])}</h3>'
                 f'<p><b>{lab[0]}</b> {e(tp["bg"])}</p>'
                 f'<p style="margin:6px 0 2px"><b>{lab[1]}</b></p><ul style="margin:0 0 6px 18px;padding:0">{li}</ul>'
                 f'<p><b>{lab[2]}</b> {links}</p>'
                 f'<p><b>{lab[3]}</b> {e(tp["m"])}</p>'
                 f'<p class="muted"><b>{lab[4]}</b> {e(tp["k"])}</p></div>')
    p.append(f'<p class="muted">{e(c["copy"])}</p>')
    p.append('</div>')
    body = '\n  '.join(p)
    ctrl = e(c['ctrl'])
    return ("/* 275: Válságjelenségek – tematikus portfólió a meglévő elemzésekből, történeti háttérrel */\n"
            "function viewValsag(){\n"
            f"  base(true); document.getElementById('ctrl').innerHTML='<div class=\"sect\"><p class=\"muted\">{ctrl}</p></div>';\n"
            "  const p=document.getElementById('page'); p.style.display='block';\n"
            f"  p.innerHTML=`{body}`;\n"
            "}\n")


def egyszer(t, regi, uj, mit):
    n = t.count(regi)
    assert n == 1, f'{mit}: {n} találat'
    return t.replace(regi, uj)


def main(be, ki, abra):
    for lang, rel in LAPOK:
        t = open(os.path.join(be, rel), encoding='utf-8').read()
        assert 'viewValsag' not in t and '#valsag' not in t
        b64 = base64.b64encode(open(os.path.join(abra, f'275_idovonal_{lang}.png'), 'rb').read()).decode()
        c = L[lang]
        t = egyszer(t, '.ico.b{background:#ecc9c9;color:#7a1f2b}',
                    '.ico.b{background:#ecc9c9;color:#7a1f2b}.ico.z{background:#f3e3b0;color:#6b4e00}', 'css')
        m = f'<a href="#valsag" data-v="valsag"><span class="ico z">↯</span><span>{esc(c["menu"][0], lang)}<small>{esc(c["menu"][1], lang)}</small></span></a>'
        t = egyszer(t, '    <a href="#torteneti-terkepek" data-v="torteneti-terkepek">',
                    f'    {m}\n    <a href="#torteneti-terkepek" data-v="torteneti-terkepek">', 'menü')
        t = egyszer(t, "'cegek-valtozasok','bunos-varos'].includes(v)?v:'varos'",
                    "'cegek-valtozasok','bunos-varos','valsag'].includes(v)?v:'varos'", 'engedélyezett nézetek')
        t = egyszer(t, "'bunos-varos':viewBunos", "'bunos-varos':viewBunos,valsag:viewValsag", 'nézettérkép')
        t = egyszer(t, 'function viewModszer(){', lap(lang, b64) + 'function viewModszer(){', 'viewValsag')
        os.makedirs(os.path.dirname(os.path.join(ki, rel)) or ki, exist_ok=True)
        open(os.path.join(ki, rel), 'w', encoding='utf-8').write(t)
        print(lang, rel, len(t))


if __name__ == '__main__':
    main(*sys.argv[1:4])
