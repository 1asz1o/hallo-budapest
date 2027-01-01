import csv,json,sys,glob
from chk import R
def merge(y,pages):
    L={};Rr={}
    for p in pages:
        rows=R(f'{y}_{p}.tsv')
        if not rows: continue
        tgt=L if 'nev' in rows[0] else Rr
        for r in rows: tgt[int(r['no'])]=r
    out=[]
    for n in sorted(set(L)|set(Rr)):
        d=dict(L.get(n,{})); d.update({k:v for k,v in Rr.get(n,{}).items() if k!='no'}); d['no']=n
        out.append(d)
    return out
if __name__=='__main__':
    y=sys.argv[1]; pages=sorted(int(f.split('_')[1].split('.')[0]) for f in glob.glob(f'{y}_*.tsv'))
    out=merge(y,pages); json.dump(out,open(f'kezi_{y}.json','w'),ensure_ascii=False)
    print(y,len(out),'sor; bal nélkül:',[d['no'] for d in out if 'nev' not in d],'jobb nélkül:',[d['no'] for d in out if 'folyo' not in d][:20])
