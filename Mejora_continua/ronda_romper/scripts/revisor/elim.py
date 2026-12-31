from base import *
import pickle
b=pickle.load(open(B/'rev/cortes_t14.pkl','rb')); vis=set(); nt=0; tr=[];big=[]
CIV=re.compile(r"juz\w*\.?[^.]{0,25}\b(?:civil|letras)\b",re.I)
for e in b:
  for r,av in b[e]:
    for t,rol,an,rev,ini in av:
      h=E.huella(t)
      if h in vis: continue
      vis.add(h); nt+=1
      ex=E._extraer(t,e); tri=(ex['tribunal'] or {}).get('valor')
      el=E.es_partidor(tri,t) or E.es_voluntaria(rol,None if not rol else next(x[4] for x in K.roles_en(t)),t) or bool(tri and re.search(r'(?i)polic[ií]a\s+local|cobranza\s+laboral|juzgado\s+de\s+familia|letras\s+del\s+trabajo',tri))
      p=E.trae_otro_civil(t) if V=='t14' else None
      if p: tr.append((e,rol,an,tri,el,rev,len(t)))
      if el:
        ms=[m for m in CIV.finditer(t) if m.start()>0 and not re.search('cobranza|trabajo',t[m.end():m.end()+20],re.I)]
        ro=[x for x in K.roles_en(t) if 'V' not in x[4]]
        if ms and ro: big.append((e,rol,an,tri,len(t),len(re.findall('m[ií]nim',t,re.I)),[ (m.start(),t[m.start():m.end()+20]) for m in ms][:3],[x[4] for x in ro][:4]))
      n=len(re.findall(r'\brematar[áa]\b|se subastar[áa]|\bsubastar[áa]\b',t,re.I)); 
      if not el and len(re.findall(r'JUZGADO|Juzgado',t))>=2 and len(re.findall('m[ií]nim[oa]',t,re.I))>=2 and n>=2: big.append(('MULTI',e,rol,an,len(t),n,rev,t[:60]))
print(nt); print('trae_otro_civil:'); [print(x) for x in tr]
for x in big: print(x)
