import pickle
for m in ('igual','sinpunto','sincola'):
    T=pickle.load(open(f'par2_t14_{m}.pkl','rb'))
    for q,(k,k2,A,B,J,cu) in T.items():
        for r,v in {**A[0],**B[0]}.items():
            w=J[0].get(r); 
            if q[0]==q[1]: continue
            st=None
            if w is None: st='FALTA' if not any(z[2] for z in J[0].values()) else None
            elif w[2]: pass
            elif w[0]!=v[0]: st='TRIB %s -> %s'%(v[0],w[0])
            elif w[1]!=v[1]: st='INSCR'
            if st: print(m,k,k2,r,st,len(cu),'|',cu[0][:50],'|',cu[1][:50] if len(cu)>1 else '')
