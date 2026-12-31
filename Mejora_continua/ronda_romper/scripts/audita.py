exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
T=cargar(); C=Counter(); H=defaultdict(dict); DR.leer_con_ia=lambda t,n,c=None,lecturas=2:DR.leer_guardada(t,n) or (_ for _ in ()).throw(RuntimeError())
VIA=r'(?:calle|avenida|avda\.?|av\.|pasaje|psje\.?|camino|callej[oó]n|paseo)'
for e,a,p,s in T:
    if a.texto not in SANAS: continue
    t=a.texto; n=E._n_remates(E._extraer(t,e)); ls=SANAS[t]; r=DR.resolver(ls,t,n); C['total']+=1; C[r['color']]+=1
    if r['color']!='verde': continue
    verb=re.search(r'(?i)\b(?:se\s+)?(?:remat|subast)',t); 
    for k,i in enumerate(r['inmuebles']):
        kk=f'{a.rol}-{a.anio}'; cita=i['cita'] or ''; pos=t.find(cita); d=i['direccion']; C['inm']+=1
        def anota(q,x): H[q].setdefault((kk,k),(e,d,i['comuna'],x))
        x=ls[0]['inmuebles'][k]
        # C1 dirección en la cabecera del tribunal
        num=(re.findall(r'\d+',(x.get('numero') or '').replace('.','')) or [None])[0]
        if i['tipo']=='calle' and pos<230 and re.search(r'(?i)juzgado|tribunal',t[:pos+5]) and not re.search(r'(?i)remat|subast|ubicad|inmueble|propiedad',t[60:pos+len(cita)]): anota('C1 cabecera del tribunal',t[max(0,pos-60):pos+len(cita)+20])
        # C2 sin_calle pero hay vía con número en la frase del inmueble
        if i['tipo']=='sin_calle':
            C['sin_calle']+=1
            z=t[max(0,pos-250):pos+len(cita)+250]
            m=re.search(rf'(?i)(?:ubicad[oa]|acceso|frente|ingreso|domicilio)[^.;]{{0,60}}?\b{VIA}\s+[^,;.]{{2,45}}?(?:N[°º.]|n[uú]mero|#)\s*\d+',z) or re.search(rf'(?i)\b{VIA}\s+[A-ZÁÉÍÓÚÑ][^,;.]{{2,40}}?(?:N[°º.]+|n[uú]mero)\s*\d+',z[250:])
            if m: anota('C2 sin calle pero hay calle con numero',m[0]+' || '+cita[:120])
            if re.search(r'(?i)\b(casas?|viviendas?|departamento|edificad)',t[max(0,pos-150):pos+len(cita)+150]) : anota('C2b sin calle y cerca dice casa o depto',t[max(0,pos-110):pos+len(cita)+110][:420])
        else:
            c=x.get('calle') or ''; j=t.find(c,max(0,pos-2))
            if j>=0:
                sig=t[j+len(c):j+len(c)+40]
                m=re.match(r'\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}|(?:del?|la|los|las)\s+(?:la\s+|los\s+)?[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)',sig)
                if m and not re.match(r'\s+(N[uú]mero|Nro|Comuna|Departamento|Esquina|Casa|Lote|Block|Sitio|Edificio|Torre)',sig): anota('C4 calle cortada',c+' ++'+sig)
            u=re.search(r'(?i)\b(?:departamento|depto\.?|dpto\.?)\s*(?:n[uú]mero\s*|n[°º.]*\s*)?(\d[\d.]*|[a-záéíóú]+cient\w+)',t)
            if not x.get('unidad') and u and n==1 and 'departamento' not in d.lower(): anota('C5 sin departamento',t[max(0,u.start()-60):u.end()+40])
            uu=re.search(r'(?i)^(bodega|estacionamiento)',x.get('unidad') or '')
            if uu: anota('C5b la unidad es bodega o estacionamiento',x['unidad']+' || '+(u[0] if u else 'sin depto'))
            if num and x.get('unidad') and num.lstrip('0') in [q.lstrip('0') for q in re.findall(r'\d+',DR.unidad_en_cifras(x['unidad']) or '')]: anota('C3 numero igual al de la unidad',cita)
        # comuna
        fc=DR.buscar_frase(x.get('frase_comuna'),t)
        todas=[(m.start(),re.sub(r'\s+',' ',m[1])) for m in re.finditer(r'(?i:comuna)\s+(?i:de\s+)?((?:(?:San|Puente|Vi[ñn]a del|La|Los|Las|El|Lo|Estaci[oó]n|Quinta|Padre|Cerro|Pedro|Isla de|Calera de|Villa|Santa)\s)?[A-ZÁÉÍÓÚÑ][A-Za-záéíóúñÁÉÍÓÚÑ]+(?:\s[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)',t)]
        if not i['comuna']:
            if todas and n==1: anota('C7 sin comuna y el aviso dice comuna',[q[1] for q in todas][:3])
        else:
            nc=DR.norm(i['comuna'])
            if fc and re.search(r'(?i)conservador|\bCBR\b|juzgado|registro|tribunal|notar',fc) and not re.search('(?i)comuna',fc): anota('C6 comuna sacada del conservador o tribunal',fc)
            prox=[q for q in todas if q[0]>=pos-150 and q[0]<=pos+len(cita)+260]
            if n==1 and prox and not any(nc in DR.norm(q[1]) or DR.norm(q[1]).startswith(nc) or DR.norm(q[1]) in nc for q in prox): anota('C6b otra comuna junto a la direccion',(prox[:2],fc))
print(dict(C))
for q in sorted(H):
    print('\n###',q,len(H[q]),'causas'); 
    for (kk,k),v in list(H[q].items())[:int(sys.argv[1])]: print('  ',kk,v[0],'|',(v[1] or '')[:90],'|',v[2],'|',str(v[3])[:330])
