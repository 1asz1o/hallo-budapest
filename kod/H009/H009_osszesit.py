# H009 – összesítés: becsült valódi egyéves megmaradás a tiszta személyi mintán
# becslés = (névpárosítás + (szövegtalálat/elveszett − hamis arány)/(1 − hamis arány) × elveszett) / n
import json
K=json.load(open('out/H009_kontroll.json')); N=json.load(open('out/H009_nyers_kereses.json')); H=json.load(open('out/H009_hamis_talalat.json'))
ki={}
for p in K:
    n=N[p]['szemely_n']; ms=N[p]['nevparositas']; lost=n-ms; hit=N[p]['szovegben_pontos']+N[p]['szovegben_kozelito']
    fp=H[p]['arany']; valodi=max(0,(hit/lost-fp)/(1-fp))*lost
    ki[p]=dict(teljes_minta_V001=K[p]['arany'],szemely_n=n,nevparositas=K[p]['szemely_arany'],
               hivoszammal=K[p]['szemely_arany_javitott'],szoveggel_nyers=N[p]['arany_szoveggel'],hamis_arany=fp,
               becsult_valodi=round((ms+valodi)/n,3),azonos_hivoszam_a_parokon=K[p]['azonos_szam_arany'])
    print(p,ki[p])
json.dump(ki,open('out/H009_stat.json','w'),ensure_ascii=False,indent=1)
