# 250 – Háztulajdonosi címtárak (1926, 1931, 1938, 1942) és a Cégmutató (1921) lapkivágata:
# a személynevek kitakarása (szín: az i1933-as kivágat maszkja), vágás, JPEG.
import sys, numpy as np
from PIL import Image, ImageDraw
D = sys.argv[1] if len(sys.argv) > 1 else '.'
MASK = (206, 199, 181)
# (forrásfájl, vágás (x0,y0,x1,y1) a nyers képen, [(sáv y0, y1, x0, x1), ...] a nyers kép koordinátáiban)
K = {
 'i1926': ('i1926_raw.png', None, [(156, 195, 114, 579), (276, 314, 112, 411), (355, 392, 111, 363)]),
 'i1931': ('i1931_raw.png', (0, 85, 820, 514), [
    (93, 114, 38, 278), (146, 172, 37, 263), (199, 220, 83, 305), (226, 246, 39, 78), (252, 272, 38, 222),
    (305, 331, 40, 279), (332, 351, 42, 234), (384, 409, 41, 226), (411, 437, 42, 234), (438, 463, 41, 187), (490, 510, 42, 207),
    (93, 114, 455, 645), (146, 169, 455, 686), (198, 219, 455, 687), (251, 272, 457, 700), (277, 303, 458, 655),
    (332, 352, 457, 585), (357, 382, 458, 734), (384, 410, 459, 643), (438, 457, 458, 660), (463, 483, 459, 669), (489, 510, 458, 675)]),
 'i1938': ('i1938_raw.png', (0, 0, 905, 404), [(c - 21, c + 21, 26, x1) for c, x1 in
    ((52, 434), (94, 343), (136, 397), (176, 313), (218, 389), (260, 435), (300, 395), (342, 383), (384, 328))]),
 # (1938: a sáv a teljes sortávolság, a g, y szárai és az ékezetek miatt)
 'i1942': ('i1942_raw.png', None, [(188, 226, 110, 447), (271, 311, 110, 487), (404, 439, 113, 582), (488, 527, 113, 438)]),
 'cm1921': ('cm1921_raw.png', (38, 12, 1100, 350), [(97, 137, 299, 585), (97, 137, 635, 950), (97, 137, 1002, 1051),
    (144, 182, 82, 370), (140, 178, 403, 707), (136, 172, 739, 1052)]),
}
def extent(g, t, y0, y1, x0, x1):
    # a sávon belüli tintás sorok; a maszk a sávon nem lóg túl (a szomszéd sor látszik)
    rows = np.where((g[y0:y1, x0:x1] < t).sum(1) > 0)[0]
    return (y0 + rows.min(), y0 + rows.max() + 1) if len(rows) else (y0, y1)
for k, (f, crop, boxes) in K.items():
    im = Image.open(f'{D}/{f}').convert('RGB'); g = np.asarray(im.convert('L')).astype(float); t = np.median(g) - 50
    dr = ImageDraw.Draw(im)
    for (y0, y1, x0, x1) in boxes:
        a, b = extent(g, t, y0, y1, x0, x1)
        dr.rectangle([x0 - 3, a - 1, x1 + 3, b + 1], fill=MASK)
    if crop: im = im.crop(crop)
    im.save(f'{D}/{k}.jpg', quality=82, optimize=True); print(k, im.size)
