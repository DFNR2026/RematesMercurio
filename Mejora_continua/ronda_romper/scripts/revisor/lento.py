from mini import *
def t(n,f):
    a=time.time(); f(); print(V,n,round(time.time()-a,2),'s')
x="JUZGADO "*6000
t('48k mayusculas',lambda:K.cortar(x,[(0,'B')]))
x2=("A1 B2 C3 (S) 5-A. $1.0 "*3000)
t('mayusculas con digitos',lambda:K.cortar(x2,[(0,'B')]))
x3="JUEZ PARTIDOR x. mínimo 1. "+("vale vista 2° Juzgado Civil de Santiago texto cualquiera sin nada. "*1500)
t('100k sin rol, muchos juzgados',lambda:E.procesar([[('B1',x3)]],'2026-12-01',usar_ia=False))
x4="JUEZ PARTIDOR x. mínimo 1. "+("2° Juzgado Civil de Santiago se rematará mínimo 5. "*400)
t('20k sin rol, con remate',lambda:E.procesar([[('B1',x4)]],'2026-12-01',usar_ia=False))
t('trae solo' ,lambda:E.trae_otro_civil(x4) if V=='t14' else None)
r=' '.join(x[1][0][0] if 0 else x[0] for x in __import__('pickle').load(open('cortes_t14.pkl','rb'))['2026-11-13'])
pl=r.replace('REMATE','Remate').replace('JUZGADO','Juzgado')
t('edición pegada %d'%len(pl),lambda:E.procesar([[('B1',pl)]],'2026-12-01',usar_ia=False))
