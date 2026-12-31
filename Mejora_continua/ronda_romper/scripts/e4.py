exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
import openpyxl, modulo5_reporte as M5
M5.log.setLevel(logging.CRITICAL); tmp=Path(tempfile.mkdtemp()); M5.REPORTES_DIR=str(tmp)
DR.leer_con_ia=lambda t,n,c=None,lecturas=2:DR.leer_guardada(t,n) or (_ for _ in ()).throw(RuntimeError())
def lee(ruta):
    ws=openpyxl.load_workbook(ruta)['Remates']; filas=[]; form=0
    for r in ws.iter_rows():
        v=[c.value for c in r]; form+=sum(1 for c in r if c.data_type=='f' ); filas.append(['' if x is None else str(x) for x in v])
    return filas,form
def revisa(causas,m):
    """busca cada causa y cada dato en la celda que le toca. devuelve lista de problemas"""
    pro=[]
    try: ruta=M5.generar_reporte(causas,metricas=m)
    except Exception as x: return [f'CAIDA {type(x).__name__} {str(x)[:80]}']
    try: f,form=lee(ruta)
    except Exception as x: return [f'NO ABRE {type(x).__name__}']
    if form: pro.append(f'{form} celdas quedan como fórmula')
    n=len(causas)
    prin=f[1:1+n]
    for c in causas:
        g=[r for r in prin if r[0]==str(c['rol']) and r[1]==str(c['año']) and r[3]==str(c['tribunal'] or '')]
        if not g: pro.append('causa que no está'); continue
        r=max(g,key=lambda q:sum(str(c.get(k) or '')[:50] in ' '.join(q) for k in('demandado','comuna')))
        for i,k in ((4,'demandante'),(5,'demandado'),(8,'comuna')):
            if r[i]!=str(c.get(k) or ''): pro.append(f'{k} distinto')
        if str(c.get('observaciones') or '') not in r[9]: pro.append('Observación cortada o distinta')
        nd=re.findall(r'\d+',str(c.get('direccion') or '')); ne=re.findall(r'\d+',r[6]+' '+r[7])
        pal=lambda t:set(re.findall(r'[a-záéíóúñü]{3,}',t.lower()))
        if set(nd)-set(ne): pro.append(('número de la dirección perdido',c['direccion'],r[6],r[7]))
        fal=pal(str(c.get('direccion') or ''))-pal(r[6]+' '+r[7])-{'departamento','calle','avenida','avda','camino','pasaje','psje','pje'}
        if fal: pro.append(('palabra de la dirección perdida',fal,c['direccion'],r[6],r[7]))
        if 'departamento' in str(c['direccion']).lower() and 'dpto' not in (r[7]+r[6]).lower() and 'departamento' not in (r[7]+r[6]).lower(): pro.append(('departamento perdido',c['direccion'],r[6],r[7]))
    todo='\n'.join('|'.join(r) for r in f[1+n:])
    for tab,ks in (('excluidos_cbr',('rol','año','tribunal')),('descartados',('rol','año','motivo')),('ya_informadas',('rol','publicado')),('apartadas',('rol','motivo')),('sin_rol',('tribunal','caratula','pagina'))):
        for x in m.get(tab) or []:
            if not any(all(str(x.get(k) or '') in r or not x.get(k) for k in ks) for r in f[1+n:]): pro.append(f'falta una fila en {tab}')
    return pro
def met(t): return {'ediciones':['2026-12-01'],'fallos':[],'excluidos_cbr':t['excluidas_cbr'],'descartados':t['descartados'],'sin_rol':t['sin_rol'],'apartadas':t['apartadas'],'ya_informadas':t['ya_informadas']}
P=Counter(); ej={}; tot=0; todas=[]
for e in EDS:
    ro,_=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None); t=F.aplicar([r],{},corte_de=_corte); t['ya_informadas']=[]
    p=revisa(t['principal'],met(t)); tot+=len(t['principal']); todas.append(t)
    for q in p: k=q if isinstance(q,str) else q[0]; P[k]+=1; ej.setdefault(k,[]).append((e,q))
print('REAL',len(EDS),'Excel,',tot,'causas en la principal. problemas',dict(P))
for k,v in ej.items(): 
    vis=set()
    for x in v:
        if str(x[1]) not in vis: vis.add(str(x[1])); 
    for s in list(vis)[:12]: print('   ',s[:330])
base=max(todas,key=lambda t:len(t['principal']))
def caso(nom,f):
    t=copy.deepcopy(base); 
    for tab in('principal','sin_rol','apartadas','descartados','excluidas_cbr'):
        for x in t[tab]: f(x)
    p=revisa(t['principal'],met(t)); print(f'{nom:46}',Counter(q if isinstance(q,str) else q[0] for q in p) or 'todo está')
C=('demandante','demandado','direccion','comuna','observaciones','caratula','motivo','tribunal')
def pon(ks,g): return lambda x:[x.__setitem__(k,g(x.get(k))) for k in ks if k in x]
print()
caso('sin cambios',lambda x:None)
caso('empieza con =',pon(('demandante','demandado','caratula'),lambda v:'='+(v or 'x')))
caso('dirección que empieza con =',pon(('direccion',),lambda v:'='+(v or 'x')))
caso('empieza con + - @',pon(('demandante','demandado','comuna'),lambda v:'+'+(v or 'x')))
caso('texto de 40.000 letras en el demandado',pon(('demandado',),lambda v:'a'*40000))
caso('texto de 40.000 letras en Observaciones',pon(('observaciones',),lambda v:'b'*40000))
caso('todo vacío menos el rol',pon(('demandante','demandado','direccion','comuna','observaciones','tribunal','caratula'),lambda v:''))
caso('todo None menos el rol',pon(('demandante','demandado','direccion','comuna','observaciones','tribunal','caratula'),lambda v:None))
caso('saltos de renglón y tabuladores',pon(('demandado','direccion'),lambda v:(v or '')+'\n\tuno\r\ndos'))
caso('caracter invisible en el demandado',pon(('demandado',),lambda v:(v or '')+'\x0b'))
caso('emoji y letras raras',pon(('demandado',),lambda v:(v or '')+' ☂ Ω 漢 \u200b\ufeff'))
caso('#N/A como nombre',pon(('demandado',),lambda v:'#N/A'))
caso('nombre que es solo un número',pon(('demandado',),lambda v:'00123'))
t=base; 
for n in (0,1,100,400):
    cs=[dict(copy.deepcopy(base['principal'][i%len(base['principal'])]),rol=str(5000+i)) for i in range(n)]
    p=revisa(cs,met(t)); print(f'{n} causas en la principal'.ljust(46),Counter(q if isinstance(q,str) else q[0] for q in p) or 'todo está')
t0={k:[] for k in base}; print('todo vacío, sin ninguna tabla'.ljust(46),revisa([],met(t0)) or 'todo está')
