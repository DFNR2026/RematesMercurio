exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
# comunas de la RM con erratas de imprenta. Las que quedan fuera descartan la causa sin aviso
import itertools
rnd=random.Random(1); 
def er(c):
    out={}
    out['una letra menos']=[c[:i]+c[i+1:] for i in range(1,len(c)) if c[i]!=' ']
    out['una letra cambiada']=[c[:i]+q+c[i+1:] for i in range(1,len(c)) if c[i]!=' ' for q in 'eo' if q!=c[i]]
    out['una letra repetida']=[c[:i]+c[i]+c[i:] for i in range(1,len(c)) if c[i]!=' ']
    out['dos letras cruzadas']=[c[:i]+c[i+1]+c[i]+c[i+2:] for i in range(1,len(c)-1) if ' ' not in c[i:i+2] and c[i]!=c[i+1]]
    out['palabras pegadas']=[c.replace(' ','')] if ' ' in c else []
    out['espacio de más']=[c[:i]+' '+c[i:] for i in range(2,len(c)-1) if ' ' not in c[i-1:i+1]]
    out['con Centro, Región o Santiago al final']=[c+' Centro',c+' Región Metropolitana',c+' Santiago',c+' RM']
    out['abreviada']={'Puente Alto':['Pte. Alto','Pte Alto'],'San Bernardo':['S. Bernardo','Sn. Bernardo'],'Santiago':['Stgo','Stgo.'],'Pedro Aguirre Cerda':['P. Aguirre Cerda','PAC','P.A.C.'],'Estación Central':['Est. Central'],'Providencia':['Prov.']}.get(c,[])
    return out
tot=Counter(); fu=Counter(); ej=defaultdict(list)
for c in F._COMUNAS_RM:
    for k,v in er(c).items():
        for x in v:
            tot[k]+=1
            if not F._evaluar_comuna_rm(x)[0]: fu[k]+=1; ej[k].append(x)
for k in tot: print(f'{k:42} {fu[k]:4} de {tot[k]:4} quedan FUERA de la RM', rnd.sample(ej[k],min(6,len(ej[k]))))
# ¿cuántas comunas reales distintas aparecen y existe alguna fuera que no sea comuna de Chile? 
