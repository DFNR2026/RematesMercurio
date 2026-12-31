src=open(__import__('pathlib').Path.home()/'rr/tr/e3a.py').read().split("print(Counter(k[0] for k in vis))")[0]; exec(src)
print('4183:',next(re.sub(r'\s+',' ',a.texto)[430:1100] for e,a,p,s in T if a.rol=='4183'))
D=defaultdict(list)
for (tab,k),(e,x,av) in vis.items():
    if tab=='descartados': D[re.sub(r':.*|\(.*','',x['motivo']).strip()].append((k,e,x,av))
print({q:len(v) for q,v in D.items()})
print('\nBANCO ESTADO'); 
for k,e,x,av in D['Banco Estado']: print('  ',k,e,'carátula',av['caratula'],'|', '' if av['caratula'] else [av['texto'][max(0,m.start()-90):m.end()+40] for m in F._BE_AVISO.finditer(av['texto'])])
print('\nDERECHOS')
for k,e,x,av in D['Remate de derechos']:
    t=re.sub(r'\s+',' ',av['texto']); m=next((m for m in F._DERECHOS.finditer(t) if F._VERBO_REMATE.search(t,0,m.start())),None); print('  ',k,e,x['motivo'],'|',t[max(0,m.start()-60):m.end()+60] if m else '')
print('\nPRE 2018 con otro rol o año en el texto'); print('  ',[(k,av['rol_impreso']) for k,e,x,av in D['Pre-2018']][:60])
print('\nSOLO RM (sin comuna, decide la Corte)')
for k,e,x,av in D['Solo RM']: 
    rm=[c for c in F._COMUNAS_RM if re.search(rf'(?i)\b{re.escape(c)}\b',av['texto'])]
    print('  ',k,e,av['tribunal'],'| nombra',rm[:4],'|',av['dir_color'],[(d['direccion'],d['comuna']) for d in av['direcciones'] or []])
print('\nFUERA DE RM con comuna de la RM escrita como comuna')
for k,e,x,av in D['Propiedad fuera de RM']:
    m=[m[0] for m in re.finditer(r'(?i:comuna)\s+(?i:de\s+)?(?:'+'|'.join(map(re.escape,F._COMUNAS_RM))+r')\b',av['texto'])]
    if [q for q in m if 'antiago' not in q]: print('  ',k,e,x['motivo'],m,[(d['direccion'],d['comuna']) for d in av['direcciones'] or []])
print('\nELIMINADOS o APARTADOS en la RM que nombran casa o vivienda en alguna parte del aviso')
for (tab,k),(e,x,av) in vis.items():
    if tab in('eliminado','apartadas'):
        ds=av['direcciones'] or []; rm=any(F._comuna({'comuna':d['comuna']})[0] for d in ds)
        cs=[av['texto'][max(0,m.start()-70):m.end()+50] for m in F._CASA.finditer(av['texto'])]
        if rm: print('  ',tab,k,e,[(d['direccion'][:80],d['comuna']) for d in ds],'| CASA:',cs[:3])
