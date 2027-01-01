# 183c – az 1936-os szaknévsor kimeneti táblái (tételek, rovatok, betűrendes ágazat) és az egyezés a foglalkozásból becsült ágazattal
import json,csv,collections,sys
EV=int(sys.argv[1]) if len(sys.argv)>1 else 1936; D=f'/home/claude/work/sz{str(EV)[2:]}'; NR='183' if EV==1936 else ('197' if EV==1947 else '184')
E=json.load(open(f'{D}/sz{EV}_vegleges.json'));S=json.load(open(f'/home/claude/work/site/data/elofizetok_{EV}.json'))
M=S['mezok'];iA,iF,iR,iID=(M.index(k) for k in ('agazat','foglalkozas_agazat','rovatok','id'));AG=S['agazatok']
O='/mnt/user-data/outputs/AI_BP_TELEFON/07_szaknevsor/'
with open(O+f'{NR}_BPTEL_{EV}_szaknevsor_tetelek.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['sz_id','oldal','hasab','rovat','alrovat','alrovat_ervenyes','rovat_hatalyos','rovat1929','agazat','szamok','nev','kerulet','cim','kapcs_id','ocr_conf','szoveg'])
    for k,e in enumerate(E,1):
        w.writerow([f'SZ{str(EV)[2:]}-{k:05d}',e['oldal'],e['hasab'],e['rovat'],e['alrovat'],int(e['alrovat_ervenyes']),e['rovat_hatalyos'],e['rovat1929'],e['agazat'],' '.join(e['szamok']),e['nev'],e['kerulet'],e['cim'],S['tetelek'][e['kapcs_index']][iID] if e['kapcs_index'] is not None else '',e['conf'],e['szoveg']])
G=collections.defaultdict(list)
for e in E: G[(e['rovat'],e['rovat_hatalyos'])].append(e)
with open(O+f'{NR}_BPTEL_{EV}_szaknevsor_rovatok.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['fo_rovat','rovat_hatalyos','agazat','rovat1929','tetelszam','oldal_tol','oldal_ig','kapcsolt_arany'])
    for (r,h),L in sorted(G.items()):
        ph=[e for e in L if e['szamok']]
        w.writerow([r,h,collections.Counter(e['agazat'] for e in L).most_common(1)[0][0],L[0]['rovat1929'],len(L),min(e['oldal'] for e in L),max(e['oldal'] for e in L),round(sum(e['kapcs_index'] is not None for e in ph)/len(ph),2) if ph else ''])
egy=ossz=0
with open(O+f'{NR}_BPTEL_{EV}_betu_agazat.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['id','agazat','agazat_forras','rovatok'])
    for r in S['tetelek']:
        sz=str(r[iR]).startswith('szaknévsor')
        w.writerow([r[iID],AG[r[iA]],'szaknevsor' if sz else 'foglalkozas',r[iR] if sz else ''])
        if False and AG[r[iF]]!='Besorolatlan' and AG[r[iA]]!='Besorolatlan': ossz+=1;egy+=AG[r[iF]]==AG[r[iA]]
st=json.load(open(f'{D}/183b_stat.json' if EV==1936 else f'{D}/184b_stat_{EV}.json'));
json.dump(st,open(f'{D}/183b_stat.json' if EV==1936 else f'{D}/184b_stat_{EV}.json','w'),ensure_ascii=False,indent=1)
print(len(G))

p=[(e['agazat'],AG[S['tetelek'][e['kapcs_index']][iF]]) for e in E if e['kapcs_index'] is not None and e['agazat']!='Besorolatlan' and e.get('rovat_hatalyos',1)]
p=[x for x in p if x[1]!='Besorolatlan']; st['egyezes_foglalkozasbecsles']=round(sum(a==b for a,b in p)/len(p),3); st['egyezes_n']=len(p)
json.dump(st,open(f'{D}/183b_stat.json' if EV==1936 else f'{D}/184b_stat_{EV}.json','w'),ensure_ascii=False,indent=1); print(st['egyezes_foglalkozasbecsles'],st['egyezes_n'])
