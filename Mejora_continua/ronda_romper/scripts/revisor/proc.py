from base import *
import pickle
i0,i1=int(sys.argv[1]),int(sys.argv[2])
import functools
_corte=functools.lru_cache(5000)(F.buscar_corte)
E._extraer=functools.lru_cache(200000)(E._extraer)
out={}
for e in EDS[i0:i1]:
    ro,al=E.paginas_desde_captura(CAPS/e); t=time.time()
    r=E.procesar(ro,e,cliente=None); tp=time.time()-t
    a=F.aplicar([r],{},corte_de=_corte)
    ro2,_=E.unir_continuaciones(ro); 
    out[e]=dict(r=r,a=a,tp=tp)
pickle.dump(out,open(B/'rev'/f'proc_{Path(V).name}_{i0}.pkl','wb')); print(V,i0,sum(x['tp'] for x in out.values()),max(x['tp'] for x in out.values()))
