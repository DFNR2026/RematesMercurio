import pickle,re
civ,el=pickle.load(open('avisos.pkl','rb')); A=[a[0] for e,a in civ]+[a[0] for k,e,a in el]
print('terminan en rol sin punto',sum(bool(re.search(r"-\s?(19|20)\d\d[’'”]?$",t)) for t in A),'en otro numero sin punto',[t[-30:] for t in A if re.search(r"\d$",t) and not re.search(r"-\s?(19|20)\d\d$",t)])
