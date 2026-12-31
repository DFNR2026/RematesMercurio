exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
# cada cuanto se equivoca UNA lectura (la otra, comprobada, dice otra cosa), por tipo de error
C=Counter(); n=0; ej=defaultdict(list)
for f in (B/'datos/ia').glob('*.json'):
    g=json.loads(f.read_text()); 
    if len(g['lecturas'])<2: continue
    a,b=(l.get('inmuebles') or [] for l in g['lecturas'][:2]); n+=1
    if len(a)!=len(b): C['cantidad distinta']+=1; continue
    for x,y in zip(a,b):
        C['inmuebles']+=1
        if x['tipo']!=y['tipo']: C['tipo '+'/'.join(sorted((x['tipo'],y['tipo'])))]+=1
        elif DR.norm(x['comuna'])!=DR.norm(y['comuna']): C['comuna distinta' if x['comuna'] and y['comuna'] else 'una sin comuna']+=1; ej['comuna'].append((x['comuna'],y['comuna']))
        elif DR.calle_clave(x['calle'])!=DR.calle_clave(y['calle']): C['calle distinta']+=1
        elif DR.numeros_clave(x['numero'])!=DR.numeros_clave(y['numero']): C['numero distinto']+=1
        elif DR.unidad_clave(x['unidad'])!=DR.unidad_clave(y['unidad']): C['unidad distinta']+=1
print(n,dict(C)); print(ej['comuna'][:12])
