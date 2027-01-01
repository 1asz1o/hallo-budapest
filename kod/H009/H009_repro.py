# H009 – az 1949→1950-es V001-párosítás reprodukciója és a párok kiírása
import sys, json, csv, pickle
sys.argv=[sys.argv[0]]
import V001 as V
A=V.betolt(1949); B=V.betolt(1950,cel=True)
mod,par=V.parosit(A,B); mods,_=V.parosit(A,B,szigoru=True)
nk=sum(not x['k'] for x in A); m=sum(x is not None for x in mod)
print(len(A),len(B),nk,m,mod.count('pontos'),mod.count('kozelito'),round(m/(len(A)-nk),3),round(sum(x is not None for x in mods)/(len(A)-nk),3))
print(V.kontroll_cim(A,B,mod),V.kontroll_tel(A,B,mod))
pickle.dump((A,B,mod,par),open('out/par.pkl','wb'))
