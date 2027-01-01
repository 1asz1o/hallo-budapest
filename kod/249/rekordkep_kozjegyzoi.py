# 249 – BFL közjegyzői okirat: egy 1929-es rekord újrarajzolva, a személyes adatok kitakarva.
# Bemenet: 11_adatbazis/kozjegyzoi_nyers/047_kozjegyzoi_cegjegyzes_1929.json (Hungaricana-keresés, 2026-11-18)
# Futtatás: python3 -I rekordkep_kozjegyzoi.py <bemenet.json> <kimenet_mappa>
import sys, json
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2].rstrip('/') + '/'
d = json.load(open(src, encoding='utf-8'))
# az első 1929-es rekord a leggyakoribb irattípussal, amelynek első résztvevője „kereskedő”
U = 'jegyzőkönyv aláíráshitelesítésről cégjegyzési címpéldányon'
r = next(x for x in d['rekordok'] if x.get('e') == '1929' and x.get('u') == U and x['p'] and x['p'][0].get('s') == 'kereskedő')
p0 = r['p'][0]
F = '/usr/share/fonts/truetype/dejavu/'
fb, fr, fs, ft = (ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 17), ImageFont.truetype(F + 'DejaVuSans.ttf', 17),
                  ImageFont.truetype(F + 'DejaVuSans.ttf', 14), ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 19))
BG, LINE, LAB, VAL, MASK, MTX = (248, 247, 243), (215, 210, 198), (70, 70, 70), (34, 34, 34), (205, 198, 182), (116, 106, 91)
sorok = [('Levéltári jelzet', None, 290), ('Irat', r['u'], 0), ('Évszám', r['e'], 0), ('Résztvevők száma', str(len(r['p'])), 0),
         ('Résztvevő neve', None, 120), ('Foglalkozás / minőség', p0['s'], 0), ('Lakcím', None, 245)]
W, top, rh = 820, 54, 34
H = top + rh * len(sorok) + 48
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
dr.rectangle([0, 0, W - 1, H - 1], outline=LINE)
dr.text((18, 18), 'BFL Közjegyzői okiratok – egy rekord mezői', font=ft, fill=VAL)
for i, (lab, val, mw) in enumerate(sorok):
    y = top + i * rh
    dr.line([18, y, W - 18, y], fill=LINE)
    dr.text((18, y + 8), lab, font=fb, fill=LAB)
    if val is None:
        dr.rectangle([288, y + 7, 288 + mw, y + 27], fill=MASK, outline=(150, 140, 120)); dr.text((296, y + 9), 'kitakarva', font=fs, fill=MTX)
    else:
        dr.text((288, y + 8), val, font=fr, fill=VAL)
y = top + rh * len(sorok); dr.line([18, y, W - 18, y], fill=LINE)
dr.text((18, y + 14), 'Egy 1929-es rekord, újrarajzolva; a mezőnevek magyarázó címkék, a személyes adatok kitakarva.', font=fs, fill=(110, 110, 110))
im.save(out + 'bfl_kozjegyzoi.png'); im.save(out + 'bfl_kozjegyzoi.jpg', quality=62, optimize=True)
print('rekord év', r['e'], '| résztvevők', len(r['p']), '| méret', im.size)
