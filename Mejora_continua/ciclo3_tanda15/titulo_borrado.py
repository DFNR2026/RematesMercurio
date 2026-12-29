s=open(__import__('pathlib').Path.home()/'rr/tr/e1b.py').read().split("NOM=['pagina")[0]; exec(s)
import motor.edicion as ED2
C=Counter(); ej=[]
def roles(ro): return {(r[1],r[2]) for x in ro for a in K.cortar(*K.construir_rollo(x)) for r in K.roles_en(a.texto)}
from motor.navegacion_logica import CORNISA
t0=time.time()
for e in EDS:
    b,cu=base(e); ro0,_=E.paginas_desde_captura(CAPS/e); sanos=roles(ro0)
    enc=sum(len(r)>1 for r in ro0)
    for i in range(len(b)):
      for modo in ('titulo borrado','titulo borrado y flechas'):
        ps=copy.deepcopy(b); 
        if not ps[i][4]: continue
        it=[x for x in ps[i][4]['items'] if str(x[0]).strip() not in('1616','Remates de','propiedades')]
        ps[i][4]['items']=it; ps[i][3]='\n'.join(str(x[0]) for x in it)
        if modo.endswith('flechas') and i+1<len(b) and b[i+1][0]==b[i][0]:
            for q,txt in((i-1,f"MÁS AVISOS ECONÓMICOS CLASIFICADOS EN PÁGINA {b[i][0]} {b[i][1]}"),):
                if q>=0: ps[q][3]+='\n'+txt; ps[q][4]['items'].append([txt,30,20,90,7])
        L2=[]
        for c,n,k,t,g in ps:
            p=N.analizar_pagina(N.Pagina(c,n,k,t)); p.geo=g; L2.append(p)
        r=N.ordenar(L2,sin_leer=L.CUERPOS_SIN_LECTURA)
        import motor.orden_columnas as OC
        ro=[[(p.nombre,OC.texto_por_posicion(p.geo) if p.geo and OC.texto_por_posicion(p.geo) else p.texto) for p in x] for x in r.rollos]
        falt=sanos-roles(ro)
        aviso=bool(ED2.seccion_cortada(ro,cu)) or any('Hueco' in a or 'Ninguna' in a for a in r.alarmas)
        C[modo,'pierde' if falt else 'no pierde','avisa' if aviso else 'CALLA']+=1
        if falt and not aviso: ej.append((e,b[i][0]+str(b[i][1]),modo,len(falt)))
print(V,dict(C),round(time.time()-t0)); print(ej[:12])
