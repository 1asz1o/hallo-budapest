import cv2,numpy as np,json,glob,subprocess,os,sys,collections
import weak
sys.argv=['x']; import ocr2,cols29
PDF=glob.glob('/mnt/user-data/outputs/AI_BP_TELEFON/01_forras_pdf/1929*/*.pdf')[0]; V='/home/claude/work/vis'
weak.T='/home/claude/work/full/1929_v41_base.csv'
R=weak.load(); byid={r['id']:r for r in R}
ys=collections.defaultdict(list)
for r in R:
    if not r['szulo']: ys[(r['page'],r['col'])].append(int(r['id'].split('-')[3]))
for k in ys: ys[k].sort()
_cache={}
def pageimg(pg):
    if pg not in _cache:
        _cache.clear(); tmp=f'/tmp/mt_{pg}'; subprocess.run(['pdfimages','-f',str(pg),'-l',str(pg),'-png',PDF,tmp],check=True)
        fs=sorted(glob.glob(tmp+'-*.png'),key=os.path.getsize); raw=cv2.imread(fs[-1],0); [os.remove(f) for f in fs]
        im=cv2.resize(raw,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); im,_=ocr2.deskew(im)
        cuts=cols29.rule_columns(im,3) or ocr2.columns(im,3); _cache[pg]=(im,cuts)
    return _cache[pg]
def crop(eid):
    _,pg,col,y=eid.split('-')[:4]; pg=int(pg); col=int(col); y=int(y); im,cuts=pageimg(pg)
    L=ys[(str(pg),str(col))]; nxt=[v for v in L if v>y]; y1=min(nxt[0] if nxt else y+160,y+230)
    return im[max(0,y-5):y1+2,max(0,cuts[col-1]-30):cuts[col]+34]
def make(batch,n0,per=28):
    q=json.load(open(V+'/queue2.json'))[n0:n0+per]; q.sort(key=lambda x:x[0]); cols=[[],[]]; hs=[0,0]; W=690; ids=[]
    for i,(eid,why) in enumerate(q):
        c=crop(eid); c=cv2.copyMakeBorder(c,3,3,46,max(0,W-46-c.shape[1]),cv2.BORDER_CONSTANT,value=255)[:, :W]
        cv2.putText(c,str(i+1),(4,26),cv2.FONT_HERSHEY_SIMPLEX,0.75,0,2); cv2.line(c,(0,0),(W,0),150,1)
        k=0 if hs[0]<=hs[1] else 1; cols[k].append((i,c)); hs[k]+=c.shape[0]; ids.append(eid)
    H=max(hs); out=np.full((H,W*2+10),255,np.uint8)
    for k in (0,1):
        y=0
        for i,c in cols[k]: out[y:y+c.shape[0],k*(W+10):k*(W+10)+W]=c; y+=c.shape[0]
    cv2.imwrite(f'{V}/m{batch:03d}.png',out); json.dump(ids,open(f'{V}/m{batch:03d}.json','w')); return out.shape
if __name__=='__main__':
    a,b=int(os.environ['A']),int(os.environ['B'])
    for bt in range(a,b): print(bt,make(bt,(bt-12)*28))
