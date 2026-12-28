import json,sys
a,b=(json.load(open(x)) for x in sys.argv[1:3]); lim=int(sys.argv[3]) if len(sys.argv)>3 else 40
for s in ('alarmas','colores','avisos','filas'):
    n=0
    for k in sorted(set(a[s])|set(b[s])):
        x,y=a[s].get(k),b[s].get(k)
        if x!=y:
            n+=1
            if n<=lim:
                if isinstance(x,dict) and isinstance(y,dict): print(s,k,{q:(x.get(q),y.get(q)) for q in set(x)|set(y) if x.get(q)!=y.get(q) and q!='texto'})
                else: print(s,k,'ANTES' if y is None else 'NUEVO' if x is None else 'CAMBIO',str({q:v for q,v in (x or y).items() if q!='texto'} if isinstance(x or y,dict) else (x,y))[:300])
    print('==',s,n,'distintos de',len(b[s]))
