exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
T=cargar(); usa_texto(); rnd=random.Random(7)
FINP=re.compile(r"[\s.’'”\"“,;-]+$")
INI=re.compile(r"^\W*(?:EXTRACTO\W+|AVISO\s+(?:DE\s+)?)?REMATE\b\W*")
PART="REMATE PARTICIONAL. 2 DE DIciembre de 2026. 16:45 hrs. Zoom, Inmueble ubicado en calle Pirineos 0350, Quilicura, Stgo. Inscrito fs. 37.216, N° 37720, A: 2000. CBR Stgo. Rol 1500-2 de Quilicura, Mínimo 1.251 UF, Garantía 10% a todo postor, Partidor José L. Reitze Lopez. Rol Arbitral P-224-24. Solicitar antecedentes por correo electrónico a Remates@Arbitral.cl"
def sub_rol(a,f):
    imp=a.rol_impreso
    return a.texto.replace(imp,f(imp))
def quita(t,i,k): return t[:i]+t[i+k:]
def D(nom):
    def f(p,a,s):
        t=a.texto
        if nom=='sin REMATE': n=INI.sub('',t); return None if n==t else (p,n,s)
        if nom=='REMATE en minuscula': n=t.replace('REMATE','Remate',1); return None if not INI.match(t) else (p,n,s)
        if nom=='REMATE partido': n=t.replace('REMATE','REMA TE',1); return None if not INI.match(t) else (p,n,s)
        if nom=='anterior sin punto final': return (FINP.sub('',p),t,s) if p else None
        if nom=='sin REMATE y anterior sin punto': n=INI.sub('',t); return None if n==t or not p else (FINP.sub('',p),n,s)
        if nom=='pegado tras partidor que acaba en correo': return (p+' '+PART,INI.sub('',t),s)
        if nom=='pegado tras partidor, con REMATE': return (p+' '+PART,t,s)
        if nom=='partidor pegado detras, tras un correo': return (p,FINP.sub('',t)+' correo secretaria_01@pjud.cl',INI.sub('',PART)+' '+s) 
        if nom.startswith('rol '):
            if not a.rol_impreso or len(a.roles)!=1: return None
            y=a.anio; n=a.rol
            m={'rol sin guion al año':lambda r:re.sub(r'\s*[-/]\s*(?='+y+')','',r),'rol año de 2 cifras':lambda r:r.replace(y,y[2:]),
               'rol con letra O en el año':lambda r:r.replace(y,y.replace('0','O',1)),'rol con espacio en el año':lambda r:r.replace(y,y[:2]+' '+y[2:]),
               'rol con espacio en el numero':lambda r:re.sub(r'(\d)(\d{2})(?=\s*[-/])',r'\1 \2',r,count=1),'rol con guion largo':lambda r:r.replace('-','–'),
               'rol con punto en vez de guion':lambda r:re.sub(r'\s*[-/]\s*(?='+y+')','.',r),'rol con letra l por 1':lambda r:r.replace('1','l',1) if '1' in r.replace(y,'') else r,
               'rol sin su primera cifra por salto':lambda r:re.sub(r'(\d)(\d{2,4})(?=\s*[-/])',r'\1, \2',r,count=1)}[nom]
            q=t.replace(a.rol_impreso,m(a.rol_impreso)); return None if q==t else (p,q,s)
        c=(X.tribunal(t)['tribunal'] or {}).get('cita')
        if nom.startswith('tribunal'):
            if not c or t.find(c)<0: return None
            i=t.find(c)
            if nom=='tribunal sin su numero': n=re.sub(r'^\s*(?:\d{1,2}\s*[°º]?|\S+(?=\s+(?:JUZ|Juz)))\s*','',c); return None if n==c else (p,t.replace(c,n,1),s)
            if nom=='tribunal cortado a la mitad': return (p,quita(t,i+len(c)//2,len(c)-len(c)//2),s)
            if nom=='tribunal perdido entero': return (p,quita(t,i,len(c)),s)
            if nom=='tribunal con la columna de al lado': return (p,t[:i+len(c)//2]+' '+(s[200:240] or 'y demás antecedentes')+' '+t[i+len(c)//2:],s)
        L=len(t)
        if nom=='falta un renglon al azar': return (p,quita(t,rnd.randrange(20,max(21,L-40)),36),s)
        if nom=='faltan 8 renglones al azar': return (p,quita(t,rnd.randrange(20,max(21,L-300)),290),s)
        if nom=='falta la segunda mitad': return (p,t[:L//2],s)
        if nom=='falta la primera mitad': return (p,t[L//2:],s)
        if nom=='columnas cruzadas con el siguiente': 
            if len(s)<300: return None
            a1,b1=t[:L//2],t[L//2:]; a2,b2=s[:len(s)//2],s[len(s)//2:]; return (p,a1+' '+a2,b1+' '+b2)
        if nom=='falta la frase de la comuna':
            g=SANAS.get(t); fc=g and next((i.get('frase_comuna') for i in g[0]['inmuebles'] if i.get('frase_comuna')),None); fc=DR.buscar_frase(fc,t); return (p,t.replace(fc,'',1),s) if fc else None
    return f
NOM=['sin REMATE','REMATE en minuscula','REMATE partido','anterior sin punto final','sin REMATE y anterior sin punto','pegado tras partidor que acaba en correo','pegado tras partidor, con REMATE','partidor pegado detras, tras un correo',
 'rol sin guion al año','rol año de 2 cifras','rol con letra O en el año','rol con espacio en el año','rol con espacio en el numero','rol con guion largo','rol con punto en vez de guion','rol con letra l por 1','rol sin su primera cifra por salto',
 'tribunal sin su numero','tribunal cortado a la mitad','tribunal perdido entero','tribunal con la columna de al lado','falta un renglon al azar','faltan 8 renglones al azar','falta la segunda mitad','falta la primera mitad','columnas cruzadas con el siguiente']
P=int(os.environ.get('PARTE','0')); Q=int(os.environ.get('DE','1')); solo=sys.argv[1:] or NOM[P::Q]
def main():
    ult=T; res={n:Counter() for n in NOM}; ej=defaultdict(list); casos=Counter()
    for e,a,p,s in T:
        if a.texto not in SANAS: continue
        CAND[:]=[x for x in (p,a.texto,s) if x]
        h=filas(' '.join(CAND),e)
        k0=(a.rol,a.anio)
        if a.rol and k0 not in h['f']: continue
        casos['base']+=1
        for n in NOM:
            if solo and n not in solo: continue
            d=D(n)(p,a,s)
            if d is None: continue
            CAND[:]=[x for x in (p,a.texto,s) if x]
            r=filas(' '.join(x for x in d if x),e); j=juzga(h,r); casos[n]+=1
            for k,tab,ver,det in j:
                pr='P' if tab=='principal' else 'o'
                res[n][(pr,ver)]+=1
                if ver.startswith('CALLADO'): ej[(n,pr,ver)].append((e,k,tab,det))
    json.dump({'casos':dict(casos),'res':{n:{'|'.join(k):v for k,v in c.items()} for n,c in res.items()},'ej':{'|'.join(k):v for k,v in ej.items()}},open(B/f'e1_{V}_{os.environ.get("PARTE","0")}.json','w'),ensure_ascii=False)
    print('avisos base',casos['base'])
    for n in NOM:
        c=res[n]; 
        if not casos[n]: continue
        g=lambda q,s: sum(v for (pp,ver),v in c.items() if pp==q and ver.startswith(s))
        print(f"{n:44} casos {casos[n]:5} | PRINCIPAL desap {g('P','CALLADO desap'):4} otro rol {g('P','CALLADO sale'):4} tabla {g('P','CALLADO cambia'):4} dato {g('P','CALLADO dato'):4} | con aviso {g('P','con obs')+g('P','a la')+g('P','incomp'):4} | otras tablas callado {g('o','CALLADO'):4}")
t0=time.time(); main(); print(round(time.time()-t0),'s')
