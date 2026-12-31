import pickle
a=pickle.load(open('cortes_pub.pkl','rb'));b=pickle.load(open('cortes_t14.pkl','rb'))
n=0
for e in a:
  for x,y in zip(a[e],b[e]):
    sa={i[0]:i for i in x[1]}; sb={i[0]:i for i in y[1]}
    q=[i for i in y[1] if i[0] not in sa]; p=[i for i in x[1] if i[0] not in sb]
    if p or q:
      print('==',e)
      for i in p: print('  PUB',i[1:4],len(i[0]),i[0][:90],'...',i[0][-60:])
      for i in q: print('  T14',i[1:4],len(i[0]),i[0][:90],'...',i[0][-60:]); n+=1
print(n)
