from base import *
import pickle
b=pickle.load(open(B/'rev/cortes_t14.pkl','rb')); s={}
for e in b:
  for r,av in b[e]:
    s[e]=s.get(e,[])+[[x[:3]+(x[4],) for x in K.roles_en(r)]]
pickle.dump(s,open(f'r5_{V}.pkl','wb'))
if V=='t14':
  q=pickle.load(open('r5_pub.pkl','rb')); print('ediciones con roles distintos',[e for e in s if s[e]!=q[e]], 'roles',sum(len(x) for v in s.values() for x in v))
  print('2 digitos',{m for e in b for r,av in b[e] for m in re.findall(r"(?i)\brol[^.]{0,8}c\s*-?\s*\d[\d.]{2,6}\s*-\s*\d\d(?!\d)[^,;]{0,12}",r)})
  print('sin guion',{m for e in b for r,av in b[e] for m in re.findall(r"(?i)\brol[^.]{0,8}c\s*-?\s*\d{1,5}20\d\d(?!\d).{0,12}",r)})
