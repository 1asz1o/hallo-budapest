# Kötet-OCR: a kötet minden részfájlját oldalanként OCR-ezi (ocr2), globális oldalszámmal; folytatható
import sys,os,glob,re,json,subprocess,concurrent.futures as cf
sys_argv=sys.argv[:]; sys.argv=['x']; import importlib,os as _o; ocr2=importlib.import_module(_o.environ.get("OCRMOD","ocr3"))
src,out,ncol=sys_argv[1],sys_argv[2],int(sys_argv[3]); scale=float(sys_argv[4]) if len(sys_argv)>4 else 2
os.makedirs(out,exist_ok=True)
def one(a):
    pdf,lp,gp=a; tmp=f"{out}/_t{gp:04d}"; os.makedirs(tmp,exist_ok=True)
    ocr2.run((pdf,lp,ncol,scale,tmp))
    d=json.load(open(f"{tmp}/p{lp:04d}.json")); d['page']=gp; d['src']=os.path.basename(pdf)
    json.dump(d,open(f"{out}/p{gp:04d}.json",'w'),ensure_ascii=False); os.remove(f"{tmp}/p{lp:04d}.json"); os.rmdir(tmp); return gp
jobs=[]
for pdf in sorted(glob.glob(src+'/*.pdf')):
    m=re.search(r'_p(\d{4})-(\d{4})\.pdf$',pdf); a,b=int(m[1]),int(m[2])
    for gp in range(a,b+1):
        if int(os.environ.get("PMIN","0"))<=gp<=int(os.environ.get("PMAX","9999")) and not os.path.exists(f"{out}/p{gp:04d}.json"): jobs.append((pdf,gp-a+1,gp))
print('todo',len(jobs),flush=True)
with cf.ProcessPoolExecutor(2) as ex:
    for i,g in enumerate(ex.map(one,jobs)):
        if i%10==0: print(i,g,flush=True)
print('ALLDONE',flush=True)
