exec(open(__import__('pathlib').Path.home()/'auditoria/agente/h.py').read())
import traceback,signal
from collections import Counter
seed,tmax=int(sys.argv[2]),float(sys.argv[3]); rnd=random.Random(seed)
FRASES=["Viene de página B 4","Vienen de pág. C 3","MÁS AVISOS ECONÓMICOS CLASIFICADOS EN PÁGINA B 5","1616 Remates de propiedades","Más información en página D 2","Económicos Clasificados","viene de la página A 1","1616","Rol C-1-2025","1635\nLocales"]
def setx(p,t):
    p[3]=t
def m_vacia(ps): p=rnd.choice(ps); p[3]=''; p[4]=rnd.choice([None,{'ancho':1,'alto':1,'items':[]}])
def m_geo(ps):
    for p in ps:
        if rnd.random()<.6: p[4]=rnd.choice([None,{},{'items':None},{'items':[]}])
def m_geo_rota(ps):
    p=rnd.choice(ps)
    if p[4] and p[4].get('items'):
        it=p[4]['items']; p[4]['items']=[[x[0],rnd.choice([0,x[1],-5,x[1]]),rnd.choice([x[2],0,x[2]]),x[3],x[4]] for x in it]; rnd.random()<.3 and rnd.shuffle(p[4]['items'])
def linea(ps,f):
    p=rnd.choice(ps); ls=p[3].split('\n'); it=(p[4] or {}).get('items') if p[4] else None
    ls=f(ls); p[3]='\n'.join(ls)
    if it is not None and p[4]: p[4]['items']=[y for y in f2(it,f)]
def f2(it,f):
    s=[x[0] for x in it]; n=f(list(s)); 
    return [[n[i] if i<len(n) else '']+list(it[min(i,len(it)-1)][1:]) for i in range(len(n))]
def m_frase(ps):
    fr=rnd.choice(FRASES); pos=rnd.random(); linea(ps,lambda ls: ls[:int(pos*len(ls))]+fr.split('\n')+ls[int(pos*len(ls)):])
def m_cornisa(ps):
    a,b=rnd.choice([('1616','16 16'),('Remates de','Remates'),('propiedades','propie-'),('1616','')]); allp=rnd.random()<.3
    linea(ps,lambda ls:[ (b if l.strip()==a else l) for l in ls])
def m_num(ps): rnd.choice(ps)[1]=rnd.choice(ps)[1]
def m_num2(ps): rnd.choice(ps)[1]+=rnd.choice([-1,1,20])
def m_quita(ps): len(ps)>1 and ps.pop(rnd.randrange(len(ps)))
def m_sub(ps):
    pat,rep=rnd.choice([(r'(?i)\brol\b','R0l'),(r'(?i)c-?\s?\d+-20\d\d',''),(r'20\d\d','2099'),(r'20\d\d','1899'),(r'20\d\d','20'),(r'(?i)comuna','co'),(r'\d','9'),(r'\d','0'),(r'\.',''),(r'(?i)juzgado','JUZG'),(r'°','º'),(r'-','–'),(r'(?i)fojas','fs.'),(r'[aeiou]','á'),(r'(?i)m[ií]nimo','MÍNIMO MÍNIMO'),(r',',''),(r'\b\d+\b','mil doscientos veintiuno'),(r'\b\d+\b','99999999999999999999'),(r'(?i)con','/'),(r'(?i) y ',' '),(r'\d{4}','un mil cien millones mil mil'),(r'(?i)año','año cero')])
    pr=rnd.choice([.02,.2,1]); f=lambda ls:[re.sub(pat,lambda m: rep if rnd.random()<pr else m[0],l) for l in ls]
    st=rnd.getstate(); linea(ps,f)
def m_borra(ps):
    q=rnd.choice([.01,.1,.5]); sd=rnd.random(); 
    def f(ls):
        r=random.Random(sd); return [l for l in ls if r.random()>q]
    linea(ps,f)
def m_corta(ps):
    k=rnd.randint(1,2000); linea(ps,lambda ls: ls[:-k] if rnd.random()<.5 else ls[k:])
def m_larga(ps):
    k=rnd.choice([3,10]); linea(ps,lambda ls: ls*k if len(ls)<9000 else ls)
def m_pega(ps): linea(ps,lambda ls:[' '.join(ls)] if rnd.random()<.5 else [''.join(ls)])
def m_noticia(ps):
    for _ in range(rnd.randint(1,4)): ps.append([rnd.choice('BCDF'),rnd.randint(1,20),'n%d'%rnd.randint(0,99999),"El ministro dijo 1998.\n"*30+rnd.choice(FRASES)+"\n"+rnd.choice(FRASES),None])
def m_dup(ps): p=copy.deepcopy(rnd.choice(ps)); p[2]+='x'; p[0]=rnd.choice(['G',p[0]]); ps.append(p)
MUT=[v for k,v in list(globals().items()) if k.startswith('m_')]
class TO(Exception): pass
def al(*a): raise TO('lento')
signal.signal(signal.SIGALRM,al)
import glob
_G=[json.loads(open(x).read())['lecturas'] for x in glob.glob(str(DR.CARPETA_RESPUESTAS)+'/*.json')[:600]]
_o=DR.leer_con_ia
def ia(t,n,c=None,lecturas=2):
    try: return _o(t,n,None)
    except RuntimeError: pass
    x=rnd.random()
    if x<.05: raise RuntimeError('caida')
    if x<.1: return {'lecturas':[],'errores':['APIError: x'],'uso':[]}
    a=copy.deepcopy(rnd.choice(_G)); b=copy.deepcopy(rnd.choice(_G)) if x<.4 else copy.deepcopy(a)
    ls=[a[0],b[-1]]
    for l in ls:
        for i in l['inmuebles']:
            if rnd.random()<.6:                       # frases sacadas del propio aviso
                k=rnd.randrange(max(1,len(t)-80)); fr=t[k:k+rnd.randint(5,120)]
                i['frase_direccion']=fr; i['calle']=' '.join(fr.split()[:3]) or None; i['numero']=(re.findall(r'\d+',fr) or [None])[0]
            for q in list(i):
                if rnd.random()<.05 and q!='tipo': i[q]=rnd.choice([None,'','   ','.','N°'])
        if rnd.random()<.1: l['inmuebles']=[]
        if rnd.random()<.1: l['inmuebles']=l['inmuebles']*3
    if rnd.random()<.5: ls[1]=copy.deepcopy(ls[0])
    return {'lecturas':ls,'errores':[],'uso':[{'entrada':1,'salida':None}]}
DR.leer_con_ia=ia
shutil.copy(R/'causas_ojv.xlsx',tmp/'h.xlsx'); HX=str(tmp/'h.xlsx'); M5.CAUSAS_XLSX=HX
HIST={}
M1._cargar_causas_historico=lambda: HIST
C=Counter(); ej={}; t0=time.time(); n=0; lentos=[]
B={e:base(e) for e in EDS}
while time.time()-t0<tmax:
    e=rnd.choice(EDS); ps=copy.deepcopy(B[e]); ms=[rnd.choice(MUT) for _ in range(rnd.randint(1,5))]
    for m in ms:
        try: m(ps)
        except Exception as x: C['mut '+m.__name__+type(x).__name__]+=1
    n+=1; t=time.time(); signal.alarm(25)
    from datetime import timedelta
    try:
        r=correr(ps,e); signal.alarm(0); C['filas']+=len(r['filas']); C['ya']+=len(r['m'].get('ya_informadas') or []); C['apart']+=len(r['m'].get('apartadas') or []); C['excel']+=bool(r['ruta'])
        if rnd.random()<.03: M5.actualizar_historial(r['causas'],r['m'].get('ya_informadas')); C['hist']+=1
        for c in r['causas']:
            if rnd.random()<.3: HIST.setdefault(M1._clave_causa(c['rol'],c['año'],c['tribunal']),[]).append((date.fromisoformat(e)-timedelta(days=rnd.randint(0,9))).isoformat())
        if len(HIST)>3000: HIST.clear()
    except Exception as x:
        signal.alarm(0); tb=traceback.extract_tb(x.__traceback__); l=[f for f in tb if '/agente/'+V in f.filename][-1]
        k=f"{type(x).__name__} {Path(l.filename).name}:{l.lineno}"; C[k]+=1
        if k not in ej: ej[k]=(e,[m.__name__ for m in ms],str(x)[:200]); 
    if time.time()-t>8: lentos.append((e,[m.__name__ for m in ms],round(time.time()-t,1)))
print(V,seed,'corridas',n,dict(C)); [print(k,v) for k,v in ej.items()]; print('lentos',lentos[:6]); shutil.rmtree(tmp)
