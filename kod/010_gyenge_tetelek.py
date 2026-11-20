import csv,random,json,collections,re
T='/mnt/user-data/outputs/AI_BP_TELEFON/04_adat_ocr/009_BPTEL_1929-05_tetelek_ocr_v4.csv'
def load(): return list(csv.DictReader(open(T,encoding='utf-8-sig'),delimiter=';'))
def reason(r):
    if r['type']=='szam_nelkul': return 'blokk' if len(r['raw'])>=28 and int(r['conf'])>=50 and re.match(r'^[\W_]*[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]',r['raw']) else ''
    if r['type'] not in('fo','al'): return ''
    if r['szam_bizonytalan']=='2': return 'szam_hianyzik'
    if r['szam_bizonytalan']=='1': return 'szam_bizonytalan'
    if not r['utca']: return 'cim_hianyzik'
    if not r['kerulet'] and not (r['telepules'] and r['telepules']!='Budapest'): return 'kerulet_hianyzik'
    if int(r['conf'])<55: return 'alacsony_conf'
    return ''
if __name__=='__main__':
    R=load(); W=[(r['id'],reason(r)) for r in R if reason(r) and not r['szulo']]
    print(len(W),collections.Counter(x[1] for x in W))
    random.seed(1929); random.shuffle(W); json.dump(W,open('/home/claude/work/vis/queue.json','w'))
