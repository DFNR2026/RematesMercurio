import re,sys,runpy
src=open('mutar.py').read()
src=src.replace("rr/rev/mut'","rr/rev/c_t14'")
src=src.replace("""    r=subprocess.run([P,'pruebas/test_tanda14.py'],cwd=R,capture_output=True,text=True); return r.returncode,[l[:90] for l in r.stdout.splitlines() if l.startswith('FALLA')],r.stderr[-200:] if r.returncode and 'Traceback' in r.stderr else ''""",
"""    from concurrent.futures import ThreadPoolExecutor
    ts=sorted((R/'pruebas').glob('test_*.py'))
    with ThreadPoolExecutor(8) as ex: rs=list(ex.map(lambda t:(t.name,subprocess.run([P,str(t)],cwd=R,capture_output=True,text=True).returncode),ts))
    f=[n for n,c in rs if c]; return len(f),f,','.join(f)""")
clave=['no vale para','alerta a todo','direccion vacia','sin segundo','sin primer','max 36 a 60','sin quitar','R2 acepta rol V']
src=src.replace("for mod,n,a,b in M:","for mod,n,a,b in [m for m in M if any(k in m[1] for k in %r)]:"%clave)
exec(src)
