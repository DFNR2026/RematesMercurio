exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
import functools
# --- memoria de lo que es función pura del texto, para ir rápido
for mod,nom in ((E,'_extraer'),(E,'es_partidor')):
    setattr(mod,nom,functools.lru_cache(200000)(getattr(mod,nom)))
_corte=functools.lru_cache(5000)(F.buscar_corte)
# --- IA simulada. Con respuesta guardada, esa. Si el texto fue dañado, copia lo que un lector fiel leería del texto que quedó.
SANAS={}      # texto sano -> lecturas
def cortada(frase,t):
    """la frase como quedó en t si le falta un trozo por dentro o en un borde. (inicio comun + final comun)"""
    if not frase: return None
    f=DR.buscar_frase(frase,t)
    if f: return f
    n=len(frase); mejor=None
    for k in range(n-1,5,-1):
        i=t.find(frase[:k])
        if i>=0:
            for q in range(1,n-k+1):          # final más largo que aparezca cerca
                suf=frase[-(n-k-q+1):] if n-k-q+1>0 else ''
                if len(suf)<4: break
                j=t.find(suf,i+k,i+k+60)
                if j>=0: return t[i:j+len(suf)]
            return t[i:i+k].strip() if k>12 else None
    for k in range(1,n-12):
        if frase[k:] in t: return frase[k:].strip()
    return None
def adapta(x,t):
    y=dict(x); vac={'tipo':'sin_dato','calle':None,'numero':None,'unidad':None,'comuna':None,'frase_direccion':None,'frase_unidad':None,'frase_comuna':None}
    fd=cortada(x.get('frase_direccion'),t)
    if fd is None and x.get('tipo')!='sin_dato': return vac
    y['frase_direccion']=fd
    if x.get('calle') and fd:
        c=cortada(x['calle'],fd); y['calle']=c or ' '.join(fd.split()[:4])
        if x.get('numero') and not any(n.lstrip('0') in {q.lstrip('0') for q in DR.numeros_en(fd)} for n in re.findall(r'\d+',x['numero'])):
            nn=re.findall(r'\d[\d.]*',fd[fd.find(y['calle'])+len(y['calle']):] if y['calle'] in fd else fd); y['numero']=nn[0].rstrip('.') if nn else None
    for a,b in (('unidad','frase_unidad'),('comuna','frase_comuna')):
        fb=cortada(x.get(b),t); 
        if fb is None or (x.get(a) and DR.norm(x[a]) not in DR.norm(fb) and a=='comuna'): y[a]=None; y[b]=None
        else: y[b]=fb
    return y
CAND=[]       # textos sanos de la ventana, en orden
def ia(t,n,c=None,lecturas=2):
    g=DR.leer_guardada(t,n)
    if g and len(g['lecturas'])>=2: return g
    # el primer aviso sano cuya frase de dirección esté (entera o en parte) en el texto
    op=[]
    for s in CAND:
        g=SANAS.get(s)
        if not g: continue
        f=next((i.get('frase_direccion') for i in g[0]['inmuebles'] if i.get('frase_direccion')),None)
        p=DR.buscar_frase(f,t) if f else None
        if p: op.append((t.find(p),g))
        elif f and cortada(f,t): op.append((10**6,g))
    if not op: 
        sd={'tipo':'sin_dato','calle':None,'numero':None,'unidad':None,'comuna':None,'frase_direccion':None,'frase_unidad':None,'frase_comuna':None}
        return {'lecturas':[{'inmuebles':[sd]*n}]*2,'errores':[],'uso':[]}
    op.sort(key=lambda x:x[0]); ls=[]
    for k in (0,1):
        inm=[adapta(i,t) for _,g in op for i in g[k]['inmuebles']]
        inm=(inm+[inm[-1]]*n)[:n]; ls.append({'inmuebles':inm})
    return {'lecturas':ls,'errores':[],'uso':[]}
DR.leer_con_ia=ia
_cr=E.construir_rollo
def usa_texto(si=True): E.construir_rollo=(lambda p:(' '.join(x[1] for x in p),[(0,p[0][0])])) if si else _cr
def filas(t,fecha='2026-12-01',hist={}):
    r=E.procesar([[('B1',t)]],fecha,cliente=None); return resumen(r,hist)
def resumen(r,hist={}):
    a=F.aplicar([r],hist,corte_de=_corte); f={}
    for tab in ('principal','excluidas_cbr','descartados','apartadas','ya_informadas'):
        for x in a[tab]:
            k=(x['rol'],x['año']) if x['rol'] else ('sinrol',x.get('direccion'))
            v={'tabla':tab,'tribunal':x['tribunal'],'direccion':x.get('direccion'),'comuna':x.get('comuna'),'obs':x.get('observaciones') or x.get('motivo') or '','dem':(x.get('demandante'),x.get('demandado'))}
            if k in f and f[k]['tabla']=='principal': f.setdefault('dup',[]).append(v)
            else: f[k]=v
    for x in a['terrenos_eliminados']:
        k=str(x).split('|')[0]; k=tuple(k.split('-')) if '-' in k else ('terreno',k); f[k]={'tabla':'eliminado','tribunal':'','direccion':None,'comuna':None,'obs':'','dem':None}
    sr=[(x['tribunal'],x['caratula'],x['direccion'],x['comuna']) for x in a['sin_rol']]
    fallo=[z for z in r['alarmas'] if z.startswith('Cuadre')]+(['sin ia'] if r['ia']['sin_ia'] else [])
    return {'f':f,'sr':sr,'fallo':fallo,'elim':len(r['partidores'])+len(r['voluntarias'])+len(r['policia_local'])+len(r['no_civiles'])}
IMP=('direccion','comuna','tribunal')
def juzga(h,a):
    """[(rol, tabla sana, veredicto, detalle)] de cada causa de la ventana sana"""
    out=[]; nuevos=[k for k in a['f'] if k!='dup' and k not in h['f']]
    obs_todas=' '.join(v['obs'] for k,v in a['f'].items() if k!='dup')
    for k,v in h['f'].items():
        if k=='dup' or k[0] in('sinrol','terreno'): continue
        w=a['f'].get(k)
        if a['fallo']: out.append((k,v['tabla'],'incompleto','')); continue
        if w is None:
            if f'{k[0]}-{k[1]}' in obs_todas: ver='con observacion'
            elif [x for x in a['sr'] if x not in h['sr']]: ver='a la tabla sin rol'
            elif nuevos: 
                q=a['f'][nuevos[0]]; ver='con observacion' if len(q['obs'])>len(v['obs']) and q['tabla']=='principal' else 'CALLADO sale con otro rol'
            else: ver='CALLADO desaparece'
            out.append((k,v['tabla'],ver,str(nuevos[:1]))); continue
        dif=[c for c in IMP if (w[c] or '')!=(v[c] or '')] if w['tabla']==v['tabla'] in('principal',) else []
        # la causa sale en dos avisos de la ventana. Si uno se dañó, su dirección está a la vista en la tabla sin rol o en otra fila
        if 'direccion' in dif and (w['direccion'] or '') and set((w['direccion'] or '').split(' / '))<set((v['direccion'] or '').split(' / ')):
            otra=' '.join([str(x[2]) for x in a['sr']]+[str(q['direccion']) for kk,q in a['f'].items() if kk not in('dup',k)])
            if all(d in otra for d in set(v['direccion'].split(' / '))-set(w['direccion'].split(' / '))): out.append((k,v['tabla'],'a la tabla sin rol','')); continue
        if not v['direccion'] and dif==['direccion']: out.append((k,v['tabla'],'igual','')); continue      # sana en rojo, la IA simulada la dio
        if w['tabla']!=v['tabla']:
            if w['tabla']=='principal' : ver='sube a principal' 
            else: ver='CALLADO cambia de tabla'
            out.append((k,v['tabla'],ver,w['tabla']+' '+str(w['obs'])[:60])); continue
        if dif:
            nueva=[s for s in re.split(r'(?<=\.)\s',w['obs']) if s and s not in v['obs']]
            out.append((k,v['tabla'],'con observacion' if nueva else 'CALLADO dato distinto',';'.join(f"{c}: {v[c]} -> {w[c]}" for c in dif)))
        else: out.append((k,v['tabla'],'igual',''))
    return out
def cargar(eds=None):
    """avisos distintos de todas las ediciones, con su ventana (anterior, él, siguiente)"""
    vis={}; 
    for e in eds or EDS:
        ro,al=E.paginas_desde_captura(CAPS/e); ro,_=E.unir_continuaciones(ro)
        for p in ro:
            av=K.cortar(*_cr(p))
            for i,a in enumerate(av):
                n=E._n_remates(E._extraer(a.texto,e)); g=DR.leer_guardada(a.texto,n)
                if g and len(g['lecturas'])>=2: SANAS[a.texto]=g['lecturas']
                h=E.huella(a.texto)
                if h not in vis: vis[h]=(e,a,av[i-1].texto if i else '',av[i+1].texto if i+1<len(av) else '')
    return list(vis.values())
