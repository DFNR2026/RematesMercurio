from base import *
import pickle
out={};tc=0
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); ro,_=E.unir_continuaciones(ro)
    L=[]
    for p in ro:
        r,m=K.construir_rollo(p); t=time.time(); a=K.cortar(r,m); tc+=time.time()-t
        L.append((r,[(x.texto,x.rol,x.anio,x.revisar,x.inicio) for x in a]))
    out[e]=L
pickle.dump(out,open(B/'rev'/f'cortes_{V}.pkl','wb')); print(V,'avisos',sum(len(x[1]) for l in out.values() for x in l),'t cortar',round(tc,2))
