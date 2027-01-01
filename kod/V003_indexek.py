import csv, json
Y=[1928,1929,1930,1931,1932,1933,1934]
S={
# saját mérések (178, V001)
'Közjegyzői cégokiratok (projekt, nyers)':{1928:543,1929:538,1930:448,1931:394,1932:365,1933:314,1934:326},
'Új házak, adómentesség kezdőéve (projekt, 1942-es kötet)':{1928:132,1929:100,1930:82,1931:94,1932:120,1933:106,1934:87},
# Szigeti
'Új lakóház-építkezések (Szigeti 16. tábla)':{1928:1039,1929:969,1930:817,1931:952,1932:1169,1933:1103},
'Építkezéssel keletkezett szobák (Szigeti 17. tábla)':{1928:17269,1929:16358,1930:9032,1931:9273,1932:11423,1933:9785},
'Ingatlan-adásvételek (Szigeti 97. o.)':{1928:2826,1929:2843,1930:2397,1931:2854,1932:3608},
'Cégbejegyzések (Szigeti 29. tábla)':{1928:670,1929:638,1930:493,1931:441,1932:496,1933:628},
'Cégtörlések (Szigeti 29. tábla)':{1928:1088,1929:1203,1930:849,1931:938,1932:555,1933:609},
'Új fizetésképtelenségek (Szigeti 27. tábla)':{1928:481,1929:592,1930:690,1931:868,1932:418,1933:189,1934:183},
'Üres üzlethelyiségek (Szigeti 31. tábla)':{1928:261,1929:459,1930:645,1931:1143,1932:2018,1933:2229},
'Üres bérlemények, IV. negyedév (Szigeti 100. o.)':{1928:677,1929:1621,1930:2182,1931:4489,1932:11186,1933:13523,1934:13497},
'Helyi telefonbeszélgetések (Szigeti 35. tábla)':{1928:82458,1929:94215,1930:104256,1931:104345,1932:107564,1933:103674},
'Távolsági telefon, kezdeményezett (Szigeti 35. tábla)':{1928:1293,1929:1465,1930:1431,1931:1285,1932:1183,1933:1145},
# nemzetközi
'Ausztria: csődök (StJb DR 1938)':{1929:581,1930:694,1931:816,1932:1093,1933:956,1934:703},
'Ausztria: kényszeregyezségek (StJb DR 1938)':{1929:1987,1930:2695,1931:3511,1932:4487,1933:3224,1934:1914},
}
rows=[]
for k,v in S.items():
    b=v[1929]
    rows.append([k]+[ (round(100*v[y]/b) if y in v else '') for y in Y]+[ ';'.join(f'{y}:{v[y]}' for y in Y if y in v)])
# a projekt új-ház sora már index
for r in rows:
    if r[0].startswith('Új házak, adómentesség'): pass
with open('/mnt/user-data/outputs/AI_BP_TELEFON/valsag/V003_indexsorok_1928_1934.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['mutato']+[str(y) for y in Y]+['nyers_ertekek'])
    w.writerows(rows)
for r in rows: print(r[:-1])
