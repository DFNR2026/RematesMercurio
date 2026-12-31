import json
from pathlib import Path
from collections import Counter
a,b=(json.load(open(Path.home()/f'rr/comp_{v}.json')) for v in('pub','t14')); C=Counter(); D={}
for k in sorted(set(a['filas'])|set(b['filas'])):
    x,y=a['filas'].get(k),b['filas'].get(k)
    if x!=y: C[(x and x[0],y and y[0])]+=1; D.setdefault((k.split('/')[1].split('|')[0],x and x[0],y and y[0]),[]).append(k[:10])
print(C); [print(k,v) for k,v in D.items()]
print('avisos',sum(v[0] for v in a['n'].values()),sum(v[0] for v in b['n'].values()),'partidores',sum(v[1] for v in a['n'].values()),sum(v[1] for v in b['n'].values()),'sin ia',sum(v[5] for v in a['n'].values()),sum(v[5] for v in b['n'].values()),'alarmas distintas',[e for e in a['n'] if a['n'][e][6]!=b['n'][e][6]])
