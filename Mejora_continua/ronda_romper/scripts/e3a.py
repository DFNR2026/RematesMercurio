exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
T=cargar(); DR.leer_con_ia=lambda t,n,c=None,lecturas=2:DR.leer_guardada(t,n) or (_ for _ in ()).throw(RuntimeError()); usa_texto()
for e,a,p,s in T:
    if a.rol=='4183': print(a.texto[:700],SANAS.get(a.texto)[0]); break
vis={}; com=Counter(); cor=Counter()
for e,a,p,s in T:
    if a.texto not in SANAS or not a.rol: continue
    r=E.procesar([[('B1',a.texto)]],e,cliente=None)
    if not r['causas']: continue
    t=F.aplicar([r],{},corte_de=_corte); av=r['causas'][0]['avisos'][0]; k=f'{a.rol}-{a.anio}'
    for tab in('principal','excluidas_cbr','descartados','apartadas'):
        for x in t[tab]: vis.setdefault((tab,k),(e,x,av))
    if t['terrenos_eliminados']: vis.setdefault(('eliminado',k),(e,{},av))
    for d in av['direcciones'] or []:
        c=(d.get('comuna') or '').strip()
        if c: com[(F._evaluar_comuna_rm(c)[0],c)]+=1
    if av['tribunal']: cor[(av['tribunal'],_corte(av['tribunal']))]+=1
print(Counter(k[0] for k in vis))
print('\nCOMUNAS FUERA parecidas a la RM (>=60) o con nombre RM adentro')
from rapidfuzz import fuzz
for (ok,c),n in sorted(com.items(),key=lambda x:-x[1]):
    if ok: 
        if F._normalizar_comuna(c) not in F._COMUNAS_RM_NORM: print('  DENTRO asimilada',c,n)
        continue
    nn=F._normalizar_comuna(c); m=max(F._COMUNAS_RM_NORM,key=lambda q:fuzz.ratio(nn,q)); pr=fuzz.ratio(nn,m)
    if pr>=66 or any(re.search(rf'\b{re.escape(q)}\b',nn) for q in F._COMUNAS_RM_NORM): print('  FUERA',c,n,'~',m,round(pr))
print('\nCORTE vacia o rara'); [print('  ',k,n) for k,n in cor.items() if not k[1]]
print('\nEXCLUIDAS por dominio con algun año <=2018 en el aviso (no rol, no ley)')
A=re.compile(r'(?<![\d.,-])((?:19|20)\d\d|[12]\.\d{3})(?![\d.,]*\d)')
from motor.numeros_texto import palabras_a_cifras
nex=0; lst=[]
for (tab,k),(e,x,av) in vis.items():
    if tab!='excluidas_cbr': continue
    nex+=1; t=palabras_a_cifras(av['texto']) or av['texto']
    ys=[(int(m[1].replace('.','')),t[max(0,m.start()-90):m.end()+25]) for m in A.finditer(t)]
    v=[y for y in ys if 1930<=y[0]<=2018]
    if v: lst.append((k,e,x['cbr_anio'],[(i['fojas'],i['numero'],i['anio']) for i in av['inscripciones']],v))
print(nex,'excluidas distintas, con año viejo en el texto',len(lst))
for l in lst: print('  ',l[0],l[1],'dominio leido',l[2],l[3]); [print('        ',y,'|',c) for y,c in l[4][:3]]
