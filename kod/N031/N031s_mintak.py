# N031s – szemrevételezéses minta: kivágások a lapképből a visszaállított nevekhez
import pandas as pd, sys, re
exec(open('N031k_kivagas.py').read())
from PIL import Image
NC={1929:3,1936:4,1945:4,1946:4,1947:4,1948:4,1949:4,1950:4}
def minta(df,elotag,n=24,mag=7,seed=1):
    s=df.sample(min(n,len(df)),random_state=seed); rec=[]
    for _,r in s.iterrows():
        p=r.nyers_id.split('-'); k=r.nyers_id[:4]; rz=r.resz if k in ('1945','1946') else ''
        f=f'kiv/{elotag}_{len(rec):02d}.png'
        try: ok=kivag(k,rz,int(p[1]),r.szam,(2 if rz in ('1945-10','1945-10p') else NC[r.ev]),int(p[2]),f,y_nyers=(int(re.sub(r'\D','',p[3]) or 0) if r.ev!=1929 else None),fent=mag)
        except Exception as e: ok=False
        if ok: rec.append((f,r.ev,r.nev,r.get('modszer'),r.szam))
    d=pd.DataFrame(rec,columns=['f','ev','nev','modszer','szam'])
    for part in range(0,len(d),8):
        ims=[Image.open(x) for x in d.f[part:part+8]]
        W=max(i.width for i in ims); H=sum(i.height+8 for i in ims)
        c=Image.new('L',(W,H),255); y=0
        for i in ims: c.paste(i,(0,y)); y+=i.height+8
        c.save(f'kiv/{elotag}_osszes_{part//8}.png')
    return d
