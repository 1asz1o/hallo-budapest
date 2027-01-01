
# 243 – két független olvasat összevetése + kézi javítások beépítése
import pandas as pd, re, json
exec(open('nyar_compare.py',encoding='utf-8').read().split("O=json.load")[0])
exec('def nz'+open('nyar_compare.py',encoding='utf-8').read().split('def nz')[1])   # nz, fz, parts, check
O=json.load(open(r'C:\Users\ffuk\Downloads\AI_BP_TELEFON\24_nyari_lakcimek\munka\ocr2_v2.json',encoding='utf-8'))
C=pd.read_csv('nyar/olvasat_adat_v2.csv',sep=';',dtype=str).fillna('')
exec(open('nyar_tisztit.py',encoding='utf-8').read())
C['nyar_olv']=C.nyar_olv.map(tisztit); C['tel_olv']=C.tel_olv.map(tisztit)
J=json.load(open('nyar/javitasok.json',encoding='utf-8'))
rows=[]
for r in C.itertuples():
    res=check(r)
    ny=res['nyar']; tl=res['tel']
    ny_ok=(ny is None) or (ny[0]>=0.75 and ny[1]); tl_ok=(tl is None) or (tl[0]>=0.75 and tl[1])
    st='egyezik' if (ny_ok and tl_ok) else 'elter'
    d=dict(id=r.id,vol=r.vol,tipus2=r.tipus2,nyar=r.nyar_olv,tel=r.tel_olv,ny_s=ny[0] if ny else '',ny_h=ny[1] if ny else '',tl_s=tl[0] if tl else '',tl_h=tl[1] if tl else '',statusz=st)
    if r.id in J:
        j=J[r.id]; d['statusz']='kezi_javitva' if any(k in j for k in ('nyar','tel','tipus')) else 'kezi_ok'
        if j.get('ujravag'): d['statusz']='ujravagni'
        for k in ('nyar','tel'):
            if k in j: d[k]=j[k]
        if 'tipus' in j: d['tipus2']=j['tipus']
        d['megj']=j.get('megj','')
    rows.append(d)
E=pd.DataFrame(rows)
E.to_csv('nyar/ellenorzes.csv',sep=';',index=False,encoding='utf-8')
print(pd.crosstab(E.vol,E.statusz,margins=True).to_string())
