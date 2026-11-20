import cv2,numpy as np,subprocess,os,sys,json,csv,io,shutil,glob,time
sys.argv=['x']; import ocr2,cols29,parse3,parse2,evalg
os.environ['TESSDATA_PREFIX']='/home/claude/work/tessdata'
B='/home/claude/work/t/bench'
def prep(raw,cfg):
    im=raw
    if cfg.get('denoise'): im=cv2.fastNlMeansDenoising(im,None,cfg['denoise'],7,21)
    s=cfg.get('scale',2)
    im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4 if cfg.get('lanczos') else cv2.INTER_CUBIC)
    if cfg.get('clahe'): im=cv2.createCLAHE(clipLimit=cfg['clahe'],tileGridSize=(8,8)).apply(im)
    if cfg.get('unsharp'):
        g=cv2.GaussianBlur(im,(0,0),cfg.get('usigma',2)); im=cv2.addWeighted(im,1+cfg['unsharp'],g,-cfg['unsharp'],0)
    if cfg.get('bin')=='adapt': im=cv2.adaptiveThreshold(im,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,cfg.get('bs',41),cfg.get('C',12))
    if cfg.get('bin')=='otsu': im=cv2.threshold(im,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)[1]
    if cfg.get('norm'):
        bg=cv2.medianBlur(im,51); im=cv2.normalize(cv2.divide(im,bg,scale=255),None,0,255,cv2.NORM_MINMAX)
    return im
def tsv_lines(img,psm,extra=()):
    p=f'/tmp/exp_{os.getpid()}.png'; cv2.imwrite(p,img)
    t=subprocess.run(['tesseract',p,'-','-l','hun','--psm',str(psm),'-c','tessedit_create_tsv=1',*extra],capture_output=True,text=True).stdout
    lines={}
    for r in csv.DictReader(io.StringIO(t),delimiter='\t',quoting=csv.QUOTE_NONE):
        if r['level']!='5' or not r['text'].strip(): continue
        k=(int(r['block_num']),int(r['par_num']),int(r['line_num'])); d=lines.setdefault(k,dict(words=[],wl=[],wb=[],l=10**9,t=10**9,b=0,r=0,conf=[]))
        l,tp,wd,ht=int(r['left']),int(r['top']),int(r['width']),int(r['height'])
        d['words'].append(r['text']); d['wl'].append(l); d['wb'].append([l,tp,wd,ht,float(r['conf'])]); d['l']=min(d['l'],l); d['t']=min(d['t'],tp); d['b']=max(d['b'],tp+ht); d['r']=max(d['r'],l+wd); d['conf'].append(float(r['conf']))
    L=[dict(text=' '.join(d['words']),wl=d['wl'],wb=d['wb'],l=d['l'],t=d['t'],b=d['b'],r=d['r'],conf=round(sum(d['conf'])/len(d['conf']),1)) for d in lines.values()]
    L.sort(key=lambda d:d['t']); return L
def page(raw,pg,cfg,out):
    base=cv2.resize(raw,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); base,ang=ocr2.deskew(base)
    cuts=ocr2.columns(base,3) if cfg.get('oldcut') else (cols29.rule_columns(base,3) or ocr2.columns(base,3))
    im=prep(raw,cfg); s=cfg.get('scale',2)/2
    if abs(ang)>=0.05:
        H,W=im.shape; M=cv2.getRotationMatrix2D((W/2,H/2),ang,1); im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderValue=255)
    res=[]; m=cfg.get('margin',(4,2))
    for i in range(3):
        x0=int((cuts[i]+(m[0] if i else 0))*s); x1=int((cuts[i+1]-(m[1] if i<2 else 0))*s)
        L=tsv_lines(im[:,x0:x1],cfg.get('psm',6),cfg.get('extra',()))
        if s!=1:
            for l in L:
                for k in ('l','t','b','r'): l[k]=int(l[k]/s)
                l['wl']=[int(x/s) for x in l['wl']]
        res.append(dict(col=i+1,x0=x0,x1=x1,lines=L))
    json.dump(dict(page=pg,cols=res),open(f'{out}/p{pg:04d}.json','w'),ensure_ascii=False)
def run(name,cfg,pages=(120,210,400)):
    out=f'/home/claude/work/t/exp/{name}'; shutil.rmtree(out,ignore_errors=True); os.makedirs(out); t0=time.time()
    for pg in pages: page(cv2.imread(f'{B}/raw_p{pg}.png',0),pg,cfg,out)
    st=evalg.score(parse3.rows('1929',out)); st['sec/page']=round((time.time()-t0)/len(pages),1)
    print(name.ljust(22),{k:st[k] for k in ('szam','nev','ker','utca','hsz','cim','mind','sec/page')},flush=True); return st
if __name__=='__main__':
    C={'A_oldcut_s2':dict(oldcut=1),'B_rule_s2':dict(),'C_rule_s3':dict(scale=3),'D_rule_s2.5':dict(scale=2.5),
       'E_s3_unsharp':dict(scale=3,unsharp=1.0),'F_s3_clahe':dict(scale=3,clahe=2.0),'G_s3_adapt':dict(scale=3,bin='adapt',bs=61,C=15),
       'H_s3_norm':dict(scale=3,norm=1),'I_s3_psm4':dict(scale=3,psm=4),'J_s3_lanczos':dict(scale=3,lanczos=1),'K_s4':dict(scale=4),'L_s3_denoise':dict(scale=3,denoise=7)}
    for n in sys_argv[1:] if (sys_argv:=os.environ.get('EXPS','').split()) else C: run(n,C[n])
