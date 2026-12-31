from mini import *
civ,el=pickle.load(open('avisos.pkl','rb')); A=[a[0] for e,a in civ]+[a[0] for k,e,a in el]
print('colas reales que _A_MEDIAS bloquearia',[t[-25:] for t in A if K._A_MEDIAS.search(t[-19:]+' ')])
for r in ('9218','1109','35144'):
    a=next(x for e,x in civ if x[1]==r); print(r,a[2],a[0][:110])
