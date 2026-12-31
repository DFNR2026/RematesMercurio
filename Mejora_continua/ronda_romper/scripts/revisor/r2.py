from base import *
import pickle
from collections import Counter
civ,el=pickle.load(open('avisos.pkl','rb'))
# R2 aislada: ¿vería trae_otro_civil a cada aviso civil real pegado tras un partidor con mínimo?
pre="ANTE EL JUEZ PARTIDOR Pedro Soto, rematará el inmueble de calle Uno 1, Maipú. Mínimo 1.000 UF. Bases correo pedro@abogados.cl "
mal=[(e,a) for e,a in civ if not E.trae_otro_civil(pre+a[0])]
c=Counter(); ej={}
for e,a in mal:
    t=a[0]; k=[]
    ts=list(E._OTRO_CIVIL.finditer(t))
    if not ts: k.append('sin juzgado reconocido')
    else:
        if not any(re.search(r"\b(?:remat|subast)\w*",t[x.start():][:700],re.I) for x in ts): k.append('sin remat en 700')
        if not re.search('m[ií]nim[oa]',t[ts[0].start():],re.I): k.append('sin minimo')
        if not K.roles_en(t[ts[0].start():]): k.append('rol antes del juzgado')
    k=' + '.join(k) or 'combinado'; c[k]+=1; ej.setdefault(k,[]).append((e,a[1],a[2],t[:300]))
print('R2 no ve',len(mal),'de',len(civ),c)
for k,v in ej.items():
    print('##',k)
    for x in v[:5]: print('  ',x)
pickle.dump(mal,open('r2mal.pkl','wb'))
