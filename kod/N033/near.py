import numpy as np, json
S=np.load('/tmp/segs.npy'); N=json.load(open('/tmp/segn.json'))
def near(lon,lat,k=5):
    x1,y1,x2,y2=S[:,0],S[:,1],S[:,2],S[:,3]
    cx=np.cos(np.radians(47.5))
    px,py=(lon-x1)*cx,(lat-y1); dx,dy=(x2-x1)*cx,(y2-y1)
    L=dx*dx+dy*dy+1e-18; t=np.clip((px*dx+py*dy)/L,0,1)
    d=np.hypot(px-t*dx,py-t*dy)*111000
    o=np.argsort(d); out=[];seen=set()
    for i in o:
        n=N[i]
        if n in seen: continue
        seen.add(n); out.append((n,int(d[i])))
        if len(out)==k: break
    return out
