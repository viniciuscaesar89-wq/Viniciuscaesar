# plano de cortes: remove pausas longas, mantém respiros curtos. Saída em quadros do original (30 qps)
import json
P="3.82-4.13 7.21-7.94 9.08-9.59 12.00-12.34 14.87-15.28 16.33-17.05 21.00-21.67 25.34-25.80 26.44-26.91 30.56-31.15 37.60-38.68 40.57-40.89 42.19-42.68 48.24-48.73 49.47-50.04 50.78-51.36 53.13-53.74 59.04-59.55 61.06-61.45 65.42-65.89 69.18-69.76 72.28-73.00 73.76-74.18 76.29-76.78 79.35-79.74 80.95-81.31 81.75-82.19 84.45-88.32 90.91-91.21 94.48-94.95 98.26-98.53 101.16-101.53"
K=[];a=1.27
for p in P.split():
    s,e=map(float,p.split('-'))
    K.append((a,s+.11)); a=e-.08
K.append((a,102.72))
F=[(round(x*30),round(y*30)) for x,y in K]
json.dump(F,open('cortes.json','w'))
print(len(F),'trechos',sum(b-a for a,b in F)/30,'s')
