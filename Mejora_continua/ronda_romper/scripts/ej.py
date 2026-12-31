import json,glob,sys,random
from pathlib import Path
random.seed(3); pref,ks=sys.argv[1],int(sys.argv[2]); filt=sys.argv[3:] 
for f in sorted(glob.glob(str(Path.home()/'rr'/pref))):
    d=json.load(open(f))
    for k,v in sorted(d['ej'].items()):
        if filt and not any(x in k for x in filt): continue
        print('\n#',k,len(v))
        for x in random.sample(v,min(ks,len(v))): print('   ',x[0],'-'.join(x[1]),x[2],str(x[3])[:330])
