exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
T=cargar(); usa_texto(); FORZ={}
def ia3(t,n,c=None,lecturas=2):
    if 'x' in FORZ:
        if FORZ['x']=='EXC': raise RuntimeError('caida')
        return FORZ['x']
    g=DR.leer_guardada(t,n)
    if not g: raise RuntimeError('nada')
    return g
DR.leer_con_ia=ia3
SD={'tipo':'sin_dato','calle':None,'numero':None,'unidad':None,'comuna':None,'frase_direccion':None,'frase_unidad':None,'frase_comuna':None}
OTRAS=['Rancagua','Valparaíso','Providencia','Maipú']
def trib_dir(t):
    m=re.search(r'(?:calle\s+)?([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)\s*,?\s*(?:N[°º.]*\s*|n[uú]mero\s*)?(1\.?409|\d{2,4})(?=\s*,?\s*(?:piso|\d+[°º]|,|\s))',t[:260]); return m
def cambios(nom,l,t,a):
    """nuevas dos lecturas (iguales entre sí) o None"""
    l=copy.deepcopy(l); x=l['inmuebles'][0]; ok=False
    if nom=='IA no responde': return 'EXC'
    if nom=='una sola lectura': return {'lecturas':[l],'errores':['x'],'uso':[]}
    if nom=='las dos dicen que no hay direccion': l['inmuebles']=[dict(SD) for _ in l['inmuebles']]; ok=True
    if nom=='una direccion de menos o de mas': l['inmuebles']=l['inmuebles']+[x]; ok=True
    if nom=='numero con una cifra cambiada' and x.get('numero'): x['numero']=re.sub(r'\d',lambda m:str((int(m[0])+1)%10),x['numero'],count=1); ok=True
    if nom=='sin el numero' and x.get('numero'): x['numero']=None; ok=True
    if nom=='numero de otra cosa de la misma frase' and x.get('numero'):
        o=[n for n in re.findall(r'\d{2,5}',x.get('frase_direccion') or '') if n.lstrip('0') not in [q.lstrip('0') for q in re.findall(r'\d+',x['numero'].replace('.',''))]]
        if o: x['numero']=o[0]; ok=True
    if nom=='frase larga y numero del departamento' and x.get('numero') and x.get('unidad'):
        n=re.findall(r'\d+',x['unidad']); f1=DR.buscar_frase(x.get('frase_direccion'),t); f2=DR.buscar_frase(x.get('frase_unidad'),t)
        if n and f1 and f2:
            i,j=sorted((t.find(f1),t.find(f2))); fin=max(t.find(f1)+len(f1),t.find(f2)+len(f2)); x['frase_direccion']=t[i:fin]; x['numero']=n[0]; ok=True
    if nom=='direccion del tribunal':
        m=trib_dir(t)
        if m: x.update(tipo='calle',calle=m[1],numero=m[2].replace('.',''),unidad=None,frase_unidad=None,frase_direccion=m[0]); ok=True
    if nom=='comuna del tribunal o del conservador':
        for m in re.finditer(r'(?:Juzgado|JUZGADO|Civil|Letras|Conservador de Bienes Raíces|CBR)[^.;]{0,25}?\s(?:de\s+|del\s+)?((?:San|Puente|Viña del|La|Los|Las)?\s?[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)',t):
            c=m[1].strip()
            if DR.norm(c) not in DR.norm(x.get('comuna') or '-') and c not in('Bienes','Civil','Letras','Raíces','Huérfanos') and len(c)>3: x['comuna']=c; x['frase_comuna']=t[max(0,m.end()-len(c)-3):m.end()]; ok=True; break
    if nom=='comuna de otra frase del aviso' :
        cs=[m for m in re.finditer(r'comuna\s+(?:de\s+)?((?:San|Puente|Viña del|La|Los|Las|El|Lo|Estación|Quinta|Padre|Cerro)?\s?[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)',t,re.I) if DR.norm(m[1]) not in DR.norm(x.get('comuna') or '-')]
        if cs: x['comuna']=cs[0][1].strip(); x['frase_comuna']=cs[0][0]; ok=True
    if nom=='sin comuna' and x.get('comuna'): x['comuna']=x['frase_comuna']=None; ok=True
    if nom=='sin la unidad' and x.get('unidad'): x['unidad']=x['frase_unidad']=None; ok=True
    if nom=='unidad es la bodega o el estacionamiento':
        m=re.search(r'(bodega|estacionamiento)\s+(?:n[uú]mero\s+|N[°º.]*\s*)?(\d+)',t,re.I)
        if m and x.get('unidad'): x['unidad']=f'{m[1].lower()} {m[2]}'; x['frase_unidad']=m[0]; ok=True
    if nom=='nombre de calle cortado' and x.get('calle') and len(DR.calle_clave(x['calle']).split())>1: x['calle']=x['calle'].rsplit(' ',1)[0]; ok=True
    if nom=='la llama terreno sin calle' and x.get('tipo')=='calle': x.update(tipo='sin_calle',calle=None,numero=None); ok=True
    if nom=='la llama terreno sin calle, sin unidad' and x.get('tipo')=='calle': x.update(tipo='sin_calle',calle=None,numero=None,unidad=None,frase_unidad=None); ok=True
    if nom=='calle de un deslinde':
        m=re.search(r'(?:al\s+)?(?:norte|sur|oriente|poniente)[^.;]{0,40}?\b((?:calle|pasaje|avenida)\s+[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][\wáéíóúñ]+)?)',t,re.I)
        if m: x.update(tipo='calle',calle=m[1],numero=None,frase_direccion=m[1],unidad=None,frase_unidad=None); ok=True
    if nom=='calle en ingles o campo vacio' : x['calle']=''; ok=x.get('tipo')=='calle'
    return {'lecturas':[l,copy.deepcopy(l)],'errores':[],'uso':[]} if ok else None
NOM=['IA no responde','una sola lectura','las dos dicen que no hay direccion','una direccion de menos o de mas','numero con una cifra cambiada','sin el numero','calle en ingles o campo vacio','numero de otra cosa de la misma frase','frase larga y numero del departamento','direccion del tribunal','calle de un deslinde','nombre de calle cortado','sin la unidad','unidad es la bodega o el estacionamiento','sin comuna','comuna del tribunal o del conservador','comuna de otra frase del aviso','la llama terreno sin calle','la llama terreno sin calle, sin unidad']
res={n:Counter() for n in NOM}; casos=Counter(); ej=defaultdict(list); cai=Counter()
for e,a,p,s in T:
    if a.texto not in SANAS or not a.rol: continue
    FORZ.clear(); h=filas(a.texto,e); k0=(a.rol,a.anio)
    if k0 not in h['f']: continue
    for n in NOM:
        c=cambios(n,SANAS[a.texto][0],a.texto,a)
        if c is None: continue
        FORZ['x']=c; casos[n]+=1
        try: r=filas(a.texto,e)
        except Exception as x: cai[(n,type(x).__name__)]+=1; continue
        for k,tab,ver,det in juzga(h,r):
            pr='P' if tab=='principal' else 'o'; res[n][(pr,ver)]+=1
            if ver.startswith('CALLADO') or ver=='sube a principal': ej[(n,pr,ver)].append((e,k,tab,det))
json.dump({'ej':{'|'.join(k):v for k,v in ej.items()}},open(B/f'e2_{V}.json','w'),ensure_ascii=False)
print('caidas',dict(cai))
for n in NOM:
    c=res[n]; g=lambda q,s: sum(v for (pp,ver),v in c.items() if pp==q and ver.startswith(s))
    print(f"{n:42} casos {casos[n]:5} | PRINCIPAL desap {g('P','CALLADO desap'):4} tabla {g('P','CALLADO cambia'):4} dato {g('P','CALLADO dato'):4} | con aviso {g('P','con obs')+g('P','a la')+g('P','incomp'):4} igual {g('P','igual'):4} | otras tablas callado {g('o','CALLADO'):4}")
