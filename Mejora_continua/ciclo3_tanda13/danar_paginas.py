import sys,os,re,json,copy,tempfile,logging
from pathlib import Path
raiz=Path(sys.argv[1]).resolve(); caps=Path(sys.argv[2]).resolve(); sys.path.insert(0,str(raiz)); os.chdir(raiz)
from motor.navegacion_logica import Pagina,analizar_pagina,ordenar
from motor import lector_mercurio as L
from motor.edicion import paginas_desde_captura, procesar
import modulo1_mercurio as M
logging.disable(50); M._setup_logging=lambda: None
tmp=Path(tempfile.mkdtemp()); L.CAPTURAS=tmp
def corre(ps,cu,e):
    qs=[]
    for c,n,i,t,g in ps:
        q=Pagina(c,n,i,t); analizar_pagina(q); q.geo=g; qs.append(q)
    r=ordenar(qs,L.CUERPOS_SIN_LECTURA); d=tmp/e; d.mkdir(exist_ok=True)
    pg=L.guardar_paginas(d,qs,r.rollos); inf={'paginas_con_remates':pg,'rollos':[[p.nombre for p in x] for x in r.rollos],'alarmas':r.alarmas,'notas':r.notas,'cuerpos':cu,'paginas_leidas':len(qs)}
    (d/'navegacion.json').write_text(json.dumps(inf)); M._leer=lambda f,u:inf
    M.extraer_mercurio([e],dry_run=True); m=M.obtener_metricas()
    if not r.rollos: return set(),m['fallos'],True
    x=procesar(paginas_desde_captura(d)[0],e,usar_ia=False)
    return {(c['rol'],c['año']) for c in x['causas']},m['fallos'],False
def vacia(p): p[3]=''; p[4]={'ancho':1,'alto':1,'items':[]}
def sin1616(p):
    p[3]=re.sub(r'(?m)^\s*1616\s*$','',p[3])
    for x in (p[4] or {}).get('items') or []:
        if str(x[0]).strip()=='1616': x[0]=''
B=[]
for c in sorted(caps.iterdir()):
    j=c/'navegacion.json'
    if not j.exists(): continue
    n=json.load(open(j,encoding='utf-8')); ps=[]
    for p in n['paginas_con_remates']:
        g=c/p['archivo'].replace('.txt','.geo.json')
        ps.append([p['pagina'][0],int(p['pagina'][1:]),p['id'],(c/p['archivo']).read_text(encoding='utf-8'),json.load(open(g,encoding='utf-8')) if g.exists() else None])
    B.append((c.name,ps,n['cuerpos']))
k=int(sys.argv[3]); N=int(sys.argv[4]); lim=B[k::N]; base={}; falsos=[]
for e,ps,cu in lim:
    s,f,_=corre(copy.deepcopy(ps),cu,e); base[e]=s
    if f: falsos.append((e,f))
print(len(lim),'ediciones sanas. Marcadas incompletas sin motivo',len(falsos),falsos[:5])
for nom,op in (('vacia',vacia),('sin 1616',sin1616),('numero repetido',None)):
    n=per=calla=cod5=ok_marca=0; ej=[]
    for e,ps,cu in lim:
        for i in range(len(ps)):
            q=copy.deepcopy(ps)
            if op: op(q[i])
            else:
                s=[x for x in q if x[0]==q[i][0] and x[1]==q[i][1]+1]
                if not s: continue
                s[0][1]=q[i][1]
            n+=1; s,f,v=corre(q,cu,e)
            if base[e]-s:
                per+=1
                if v: cod5+=1
                elif not f: calla+=1; ej.append((e,ps[i][0]+str(ps[i][1]),len(base[e]-s)))
            elif f: ok_marca+=1
    print(nom,'| casos',n,'| pierden causas',per,'| de esos, sin seccion (codigo 5)',cod5,'| callados',calla,ej[:8],'| marcados sin perder causas',ok_marca)
