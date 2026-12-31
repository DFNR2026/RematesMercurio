import pickle,re
def L(v):
    d={}
    for i in (0,25,50): d.update(pickle.load(open(f'proc_{v}_{i}.pkl','rb')))
    return d
a,b=L('pub'),L('t14')
from collections import Counter
print({v:Counter({k:sum(len(x['a'][k]) for x in d.values()) for k in ('principal','excluidas_cbr','descartados','sin_rol','apartadas','ya_informadas','terrenos_eliminados')}) for v,d in (('pub',a),('t14',b))})
print({v:Counter({k:sum(len(x['r'][k]) for x in d.values()) for k in ('partidores','voluntarias','policia_local','no_civiles')}) for v,d in (('pub',a),('t14',b))})
for e in a:
    for t in ('principal','excluidas_cbr','descartados','sin_rol','apartadas','terrenos_eliminados'):
        f=lambda d:Counter(repr([ (k,y.get(k)) for k in ('rol','año','tribunal','direccion','comuna','fojas','observaciones','motivo','demandante','demandado','pagina','cbr_anio')] if isinstance(y,dict) else y) for y in d[e]['a'][t])
        x,y=f(a),f(b)
        for k in (x-y): print(e,t,'PUB',k)
        for k in (y-x): print(e,t,'T14',k)
    if a[e]['r']['alarmas']!=b[e]['r']['alarmas']: print(e,'ALARMAS',a[e]['r']['alarmas'],b[e]['r']['alarmas'])
