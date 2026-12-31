import pickle
from collections import Counter
for m in ('igual','sinpunto','sincola'):
    P=pickle.load(open(f'par2_pub_{m}.pkl','rb')); T=pickle.load(open(f'par2_t14_{m}.pkl','rb')); c=Counter(); ej={}
    def ver(x):
        k,k2,A,B,J,cu=x; esp={**A[0],**B[0]}; o={}
        for r,v in esp.items():
            w=J[0].get(r)
            if w is None:
                o[r]='falta+sinrol' if J[1]>A[1]+B[1] else ('falta, obs de otro' if any(z[2] for z in J[0].values()) else 'FALTA CALLADA')
            elif w[2]: o[r]='obs pegado'
            elif w[:2]!=v[:2]: o[r]='sin tribunal' if not w[0] else ('TRIB AJENO' if w[0]!=v[0] else 'inscripcion ajena')
            else: o[r]='bien'
        return o
    for q in P:
        a,b=ver(P[q]),ver(T[q])
        for r in b:
            c[('pub',a.get(r))]+=1; c[('t14',b[r])]+=1
            if a.get(r)!=b[r]:
                c[('cambio',a.get(r),b[r])]+=1; ej.setdefault((a.get(r),b[r]),[]).append((r,T[q][0],T[q][1],P[q][5],T[q][5]))
    print('##',m); [print('  ',k,v) for k,v in sorted(c.items(),key=str)]
    for k,v in ej.items():
        if k[1]!='bien': print('  *',k,len(v),v[:2])
