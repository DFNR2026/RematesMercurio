exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
import modulo1_mercurio as M1
from motor import lector_mercurio as L, navegacion_logica as N
M1._cliente_haiku=lambda:(None,None); M1._setup_logging=lambda:Path('x'); M1.log.setLevel(logging.CRITICAL)
tmp=Path(tempfile.mkdtemp()); L.CAPTURAS=tmp/'cap'
def base(ed):
    c=CAPS/ed; nav=json.loads((c/'navegacion.json').read_text()); out=[]
    for p in nav['paginas_con_remates']:
        g=c/(p['archivo'][:-4]+'.geo.json'); m=re.match(r'([A-Z])(\d+)',p['pagina'])
        out.append([m[1],int(m[2]),p['id'],(c/p['archivo']).read_text(encoding='utf-8'),json.loads(g.read_text()) if g.exists() else None])
    return out,nav.get('cuerpos')
def correr(pags,cu,fecha):
    ps=[]
    for c,n,i,t,g in pags:
        p=N.analizar_pagina(N.Pagina(c,n,i,t)); p.geo=g; ps.append(p)
    r=N.ordenar(ps,sin_leer=L.CUERPOS_SIN_LECTURA); car=L.CAPTURAS/fecha
    if car.exists(): shutil.rmtree(car)
    car.mkdir(parents=True); rs=L.guardar_paginas(car,ps,r.rollos)
    inf={'fecha':fecha,'paginas_leidas':len(ps),'paginas_con_remates':rs,'rollos':[[p.nombre for p in x] for x in r.rollos],'alarmas':r.alarmas,'notas':r.notas,'cuerpos':cu}
    (car/'navegacion.json').write_text(json.dumps(inf,ensure_ascii=False)); M1._leer=lambda f,u:inf
    res={}; o=M1.procesar
    def cap(*a,**k): res['r']=o(*a,**k); return res['r']
    M1.procesar=cap
    try: M1.extraer_mercurio([fecha])
    finally: M1.procesar=o
    if 'r' not in res: return {'f':{},'sr':[],'fallo':['codigo 3 o 5'],'elim':0}
    x=resumen(res['r']); x['fallo']=[f for f in (M1.obtener_metricas().get('fallos') or [])]; return x
M1._cargar_causas_historico=lambda:{}
_ia0=ia
def ia2(t,n,c=None,lecturas=2):
    g=DR.leer_guardada(t,n)
    if g and len(g['lecturas'])>=2: return g
    sh=[t[i:i+30] for i in range(0,max(1,len(t)-30),90)]
    CAND[:]=[s for s in ED if any(q in s for q in sh)]
    return _ia0(t,n)
DR.leer_con_ia=ia2; E.DR.leer_con_ia=ia2
def bordes(g):
    it=[i for i in g['items'] if i and str(i[0]).strip()]; an=[i for i in it if re.fullmatch(r'1[5-9]\d\d',str(i[0]).strip())]
    if not an: return []
    y=max(a[2] for a in an); b=[]
    for x in sorted(a[1] for a in an if a[2]>=y-5):
        if not b or x-b[-1]>15: b.append(x)
    return b
def col(i,b):
    c=[k for k,x in enumerate(b) if x<=i[1]+3]; return c[-1] if c else 0
def pone(p,items): p[4]=dict(p[4],items=items); p[3]='\n'.join(str(i[0]) for i in items)
rnd=random.Random(5)
def con_1616(p,b):
    """columnas donde hay avisos de remates (entre la primera y la última cornisa 1616 de la página)"""
    k=[col(i,b) for i in p[4]['items'] if str(i[0]).strip()=='1616']; return list(range(min(k),max(k)+1)) if k else []
def dana(nom,p):
    if not p[4]: return None
    b=bordes(p[4]); it=p[4]['items']
    if len(b)<3: return None
    cs=con_1616(p,b)
    if not cs: return None
    c=rnd.choice(cs); de=[i for i in it if col(i,b)==c and i[2]<max(x[2] for x in it if str(x[0]).strip()=='1616')+5]
    if nom=='pagina sin posiciones': p[4]=None; return True
    if nom=='columnas desordenadas, con posiciones': 
        o=list(range(len(b))); rnd.shuffle(o); pone(p,sorted(it,key=lambda i:o.index(col(i,b)))); return True
    if nom=='columnas desordenadas, sin posiciones':
        o=list(range(len(b))); rnd.shuffle(o); pone(p,sorted(it,key=lambda i:o.index(col(i,b)))); p[4]=None; return True
    if nom=='falta una columna entera': s={id(i) for i in de}; pone(p,[i for i in it if id(i) not in s]); return True
    if nom=='falta una columna, queda su cornisa': 
        s={id(i) for i in de if str(i[0]).strip() not in('1616','Remates de','propiedades')}; pone(p,[i for i in it if id(i) not in s]); return True
    if nom=='falta la mitad de abajo de una columna':
        ym=sorted(i[2] for i in de)[len(de)//2]; s={id(i) for i in de if i[2]<ym}; pone(p,[i for i in it if id(i) not in s]); return True
    if nom=='falta un bloque de 10 renglones':
        r=sorted(de,key=lambda i:-i[2]); k=rnd.randrange(3,max(4,len(r)-12)); s={id(i) for i in r[k:k+10]}; pone(p,[i for i in it if id(i) not in s]); return True
    if nom=='una columna sin su cornisa 1616': pone(p,[i for i in it if not(col(i,b)==c and str(i[0]).strip()=='1616')]); return True
    if nom=='una columna corrida 5 puntos': pone(p,[([i[0],i[1]-5]+list(i[2:])) if col(i,b)==c else i for i in it]); return True
NOM=['pagina sin posiciones','columnas desordenadas, con posiciones','columnas desordenadas, sin posiciones','falta una columna entera','falta una columna, queda su cornisa','falta la mitad de abajo de una columna','falta un bloque de 10 renglones','una columna sin su cornisa 1616','una columna corrida 5 puntos']

_res0=DR.resolver; MEMO={}
def res_m(l,t,n):
    k=(t,n,json.dumps(l,sort_keys=True))
    if k not in MEMO: MEMO[k]=_res0(l,t,n)
    return copy.deepcopy(MEMO[k])
DR.resolver=res_m
import pickle
def prep():
    f=B/f'prep_{V}.pkl'
    if f.exists(): return pickle.load(open(f,'rb'))
    lim=[]
    for e in EDS:
        ro,_=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None)
        if r['ia']['sin_ia']==0: lim.append(e)
        for c in r['causas']:
            for a in c['avisos']:
                g=DR.leer_guardada(a['texto'],a['n_remates'])
                if g: SANAS[a['texto']]=g['lecturas']
    pickle.dump((lim,SANAS),open(f,'wb')); return lim,SANAS
if __name__=='__main__':
    P=int(os.environ.get('PARTE','0')); Q=int(os.environ.get('DE','1')); TM=float(os.environ.get('TM','150')); t0=time.time()
    lim,s=prep(); SANAS.update(s); D1=B/f'e1b_{V}'; D1.mkdir(exist_ok=True)
    for e in lim[P::Q]:
        sal=D1/f'{e}.json'
        if sal.exists(): continue
        if time.time()-t0>TM: print('queda'); break
        rnd.seed(e); MEMO.clear(); casos=Counter(); marc=Counter(); ped=Counter(); res={n:Counter() for n in NOM}; ej=defaultdict(list)
        b,cu=base(e); ro,_=E.paginas_desde_captura(CAPS/e); ED=[a.texto for x in ro for a in K.cortar(*K.construir_rollo(x))]
        h=correr(copy.deepcopy(b),cu,e); casos['sana']+=1; marc['sana']+=bool(h['fallo'])
        for n in NOM:
            for i in range(len(b)):
                ps=copy.deepcopy(b)
                if not dana(n,ps[i]): continue
                r=correr(ps,cu,e); casos[n]+=1; marc[n]+=bool(r['fallo']); alg=False
                for k,tab,ver,det in juzga(h,r):
                    pr='P' if tab=='principal' else 'o'; res[n][(pr,ver)]+=1
                    if ver.startswith('CALLADO'): ej[(n,pr,ver)].append((e,k,tab,b[i][0]+str(b[i][1])+' '+det)); alg|=pr=='P'
                ped[n]+=alg
        json.dump({'casos':dict(casos),'marc':dict(marc),'ped':dict(ped),'res':{n:{'|'.join(k):v for k,v in c.items()} for n,c in res.items()},'ej':{'|'.join(k):v for k,v in ej.items()}},open(sal,'w'),ensure_ascii=False)
