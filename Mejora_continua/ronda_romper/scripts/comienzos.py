exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
from motor.partidor import es_partidor
# tramo de 14 a 30 caracteres sin minusculas, con 10+ letras, que termina en minuscula pegada (palabra partida) o en espacio + minuscula/mayuscula+minuscula
RUN=re.compile(r"(?:(?<=\s)|^)[^a-záéíóúñ\s][^a-záéíóúñ]{12,60}(?=[a-záéíóúñ])")
def comienzos(t):
    out=[]
    for m in RUN.finditer(t):
        s=m.group(0); let=re.findall(r'[A-ZÁÉÍÓÚÑ]',s)
        pal=re.findall(r'[A-ZÁÉÍÓÚÑ]{3,}',s)
        if len(let)>=12 and len(pal)>=2 and 15<=len(s)<=36: out.append((m.start(),t[m.start():m.end()+12]))
    return out
if __name__=='__main__':
    # calidad del detector. en avisos sanos el comienzo del aviso debe dar uno
    tot=ok=0; sos={}
    for e in EDS:
        ro,al=E.paginas_desde_captura(CAPS/e); ro,_=E.unir_continuaciones(ro)
        for p in ro:
            for a in K.cortar(*K.construir_rollo(p)):
                c=comienzos(a.texto); tot+=1; ok+=bool(c and c[0][0]<45)
                ex=[x for x in c if x[0]>60]
                if ex: 
                    tr=(X.tribunal(a.texto)['tribunal'] or {}).get('valor'); el='PARTIDOR' if es_partidor(tr,a.texto) else 'otro' 
                    k=(ex[0][1][:22]); sos.setdefault((el,k),[]).append((e,a,ex,tr))
    print('avisos',tot,'con comienzo detectado',ok)
    for (el,k),v in sorted(sos.items(),key=lambda x:(x[0][0],-len(x[1]))):
        e,a,ex,tr=v[0]; print(el,len(v),'dias',sorted({x[0][5:] for x in v})[:6],a.roles,tr,'|',a.texto[:40],'||',[(p,s,a.texto[max(0,p-25):p]) for p,s in ex][:3],'rev' if a.revisar else '')
