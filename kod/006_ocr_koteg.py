import sys,os,concurrent.futures as cf
sys_argv=sys.argv[:]; sys.argv=['x']; import ocr2
pdf,a,b,ncol,scale,out=sys_argv[1],int(sys_argv[2]),int(sys_argv[3]),int(sys_argv[4]),float(sys_argv[5]),sys_argv[6]
os.makedirs(out,exist_ok=True)
todo=[p for p in range(a,b+1) if not os.path.exists(f"{out}/p{p:04d}.json")]
print('todo',len(todo),flush=True)
with cf.ProcessPoolExecutor(2) as ex:
    for p in ex.map(ocr2.run,[(pdf,p,ncol,scale,out) for p in todo]): pass
print('ALLDONE')
