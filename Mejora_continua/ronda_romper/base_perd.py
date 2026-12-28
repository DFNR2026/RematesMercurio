# IA simulada que siempre responde sin_dato si no hay guardada, para ver si el informe queda "completo"
exec(open(__import__('pathlib').Path.home()/'auditoria/agente/h.py').read())
_o=DR.leer_con_ia
SD={'tipo':'sin_dato','calle':None,'numero':None,'unidad':None,'comuna':None,'frase_direccion':None,'frase_unidad':None,'frase_comuna':None}
def ia(t,n,c=None,lecturas=2):
    try: g=_o(t,n,None)
    except RuntimeError: g={}
    if len(g.get('lecturas') or [])>=2: return g
    l={'inmuebles':[dict(SD) for _ in range(n)]}
    if isinstance((g0 or [None])[0],list): l=l['inmuebles']
    return {'lecturas':[l,l],'errores':[],'uso':[]}
import glob
g0=json.loads(open(glob.glob(str(DR.CARPETA_RESPUESTAS)+'/*.json')[0]).read()).get('lecturas')
DR.leer_con_ia=ia
def rol(r): return {(k[0],k[1]) for k in r['filas']}
from collections import defaultdict
def quita_cornisa(p):
    p[3]=re.sub(r'(?m)^\s*1616\s*$','',p[3])
    if p[4] and p[4].get('items'): 
        for x in p[4]['items']:
            if str(x[0]).strip()=='1616': x[0]=''
def vacia(p): p[3]=''; p[4]={'ancho':1,'alto':1,'items':[]}
def frase(p):
    p[3]='Entrevista\nViene de página B 4\n'+p[3]
    if p[4] and p[4].get('items'): p[4]['items']=[['Entrevista',20,900,50,9],['Viene de página B 4',20,890,50,9]]+p[4]['items']
def igual_num(p,ps):
    q=[x for x in ps if x[0]==p[0] and x[1]==p[1]+1]
    if not q: return False
    q[0][1]=p[1]
for nom,op in (('sin cornisa 1616 en una pagina',quita_cornisa),('pagina leida con texto vacio',vacia),('noticia con flecha a B4 en pagina con remates',frase),('dos paginas con el mismo numero',igual_num)):
    n=calla=conp=0; sinnota=0; mx=0; tot=0; ej=None; caidas=0; codigo5=0;cambio=0
    for e in EDS:
        b=base(e); r0=correr(b,e,excel=False)
        for i in range(len(b)):
            ps=copy.deepcopy(b)
            if op is igual_num:
                if op(ps[i],ps) is False: continue
            else: op(ps[i])
            if op is frase: ps+= [['B',4,'n4','Noticia cualquiera.\n'*50,None]]
            n+=1
            try: r=correr(ps,e,excel=False)
            except Exception as x: caidas+=1; continue
            per=rol(r0)-rol(r); nf=[f for f in r['fallos'] if f not in r0['fallos']]
            difs={k for k in set(r0['filas'])|set(r['filas']) if r0['filas'].get(k)!=r['filas'].get(k)}
            if difs: cambio+=1
            if per: conp+=1
            if per and not nf:
                calla+=1; sinnota+= not [x for x in r['notas'] if x not in r0['notas']]; codigo5+= not r['rollos']; tot+=len(per)
                pn=len([k for k,v in r0['filas'].items() if (k[0],k[1]) in per and v[0]=='principal'])
                if len(per)>mx: mx=len(per); ej=(e,b[i][0]+str(b[i][1]),r['rollos'],'perdidas',len(per),'de principal',pn,'notas',[x for x in r['notas'] if x not in r0['notas']])
    print(nom,'| casos',n,'caidas',caidas,'con cambio de filas',cambio,'con causas perdidas',conp,'perdidas sin aviso de incompleto',calla,'total causas',tot,'sin siquiera nota',sinnota,'edicion queda sin seccion (codigo 5)',codigo5,'\n   peor',ej)
# detalle de la flecha falsa
for e in ('2026-12-19','2026-10-13','2026-12-18','2026-10-11'):
    b=base(e); r0=correr(b,e); ps=copy.deepcopy(b); c=b[0][0]; p=[x for x in ps if x[0]==c][-1]; frase(p); ps.append(['B',4,'n4','Noticia cualquiera del ministro.\n'*50,None]); r=correr(ps,e)
    print(e,p[0],p[1],r['rollos'],'fallos+',[f for f in r['fallos'] if f not in r0['fallos']],'cortados',r0['cortados'],r['cortados'])
    for k in sorted(set(r0['filas'])|set(r['filas']),key=str):
        if r0['filas'].get(k)!=r['filas'].get(k): print('    ',k,'\n       antes',r0['filas'].get(k),'\n       ahora',r['filas'].get(k))
    print('    sin rol',[x for x in r['sin_rol'] if x not in r0['sin_rol']],'Excel',Path(r['ruta']).name)
