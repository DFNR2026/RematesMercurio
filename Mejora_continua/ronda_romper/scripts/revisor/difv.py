import pickle
def L(f): return pickle.load(open(f,'rb'))
a,b,v=L('cortes_pub.pkl'),L('cortes_t14.pkl'),L('v1/cortes_t14.pkl')
def cu(d,e): return [[(i[4],i[3]) for i in x[1]] for x in d[e]]
n=nv=0
for e in a:
  for x,y,w in zip(a[e],b[e],v[e]):
    R=x[0]; sa={i[4] for i in x[1]}; sb={i[4] for i in y[1]}; sw={i[4] for i in w[1]}
    for p in sorted(sb^sa): n+=1; print(e,'MAS  ' if p in sb else 'MENOS',R[max(0,p-35):p],'||',R[p:p+45],'' if (p in sw)==(p in sb) else '<< cambia contra v1')
    for p in sorted(sw^sb): nv+=1; print(e,'V1->V2','agrega' if p in sb else 'QUITA',R[max(0,p-35):p],'||',R[p:p+45])
    ra={i[4]:i[3] for i in x[1]}; rb={i[4]:i[3] for i in y[1]}
    for p in ra.keys()&rb.keys():
        if ra[p]!=rb[p]: print(e,'REVISAR',p,ra[p],'=>',rb[p])
print('cortes distintos',n,'contra v1',nv)
