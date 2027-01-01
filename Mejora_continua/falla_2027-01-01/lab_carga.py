"""Laboratorio de las fallas del 31 de Diciembre de 2026 y del 1 de Enero de 2027. Un diario falso en este mismo equipo, con piezas que nunca
terminan de cargar, ventanas que tapan los botones y el modo HD apagado. Cuenta cuántas veces se envía la clave.
Uso. Una carpeta por versión, cada una con motor/__init__.py, motor/lector_mercurio.py y motor/navegacion_logica.py.
    python lab_carga.py nuevo normal cortesia otra otra_tarde lento hd hd_tapado login paginas todo salto script clave_mala
Necesita Playwright con Chromium. No entra a internet ni usa claves reales.
"""
import asyncio, http.server, threading, time, socketserver, sys, os, re, shutil, types, json
from datetime import date
V=sys.argv[1]; R=os.path.abspath(V); sys.path.insert(0,R); os.chdir(R)
MODO={'m':'','mala':False}
TXT=["1611","Judiciales","NOTIFICACION","1616","Remates de","propiedades","REMATE 6 JUZGADO CIVIL DE Santiago Rol C-1-2024 minimo","1635","Personas buscadas"]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def html(s,b,ck=None):
        b=b.encode(); s.send_response(200); s.send_header('Content-Type','text/html; charset=utf-8'); s.send_header('Content-Length',str(len(b)))
        if ck: s.send_header('Set-Cookie',ck)
        s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        ses='ok=1' in (s.headers.get('Cookie') or ''); m=MODO['m']
        if s.path.startswith('/cuelga'): time.sleep(200); return
        if s.path.startswith('/entrar'):
            MODO['envios']=MODO.get('envios',0)+1; time.sleep(6 if m=='lento' else 0)
            time.sleep(1); s.send_response(302); 
            if not MODO['mala']: s.send_header('Set-Cookie','ok=1; Path=/')
            s.send_header('Location','/2027/01/01/A'+('?salto=1' if m=='salto' else '')); s.end_headers(); return
        q=re.match(r'/2027/01/01/([A-Z])(?:/(\w+))?',s.path)
        if not q: return s.html('')
        c,pid=q[1],q[2]; cuelga='<img src="/cuelga.png">' if (m in('login','todo') and ses and not pid) or (m in('paginas','todo') and pid) else ''
        if pid and m in('hd','hd_tapado') and 'hd=1' not in (s.headers.get('Cookie') or ''):
            tapa='<div id=modal_x style="position:fixed;inset:0;z-index:99;background:#fff"></div>' if m=='hd_tapado' else ''
            return s.html('<div id=inactive_pdf><img width=40 height=20 onclick="document.cookie=\'hd=1; path=/\';location.reload()"></div>'+tapa)
        if pid:
            it=json.dumps([{'str':x,'transform':[1,0,0,1,10,700-i*10],'width':50,'height':7} for i,x in enumerate(TXT)])
            return s.html(f'''<script>const IT={it};addEventListener('DOMContentLoaded',()=>setTimeout(()=>{{window.PDFViewerApplication={{pdfDocument:{{getPage:async()=>({{getTextContent:async()=>({{items:IT}}),getViewport:()=>({{width:800,height:1100}})}})}}}}}},400))</script>{cuelga}''')
        ids={'A':2,'B':6}.get(c,0); js=''.join(f"<a onclick=\"gotoPage('{c}','P{c}{i}',{i})\"></a>" for i in range(1,ids+1))
        if 'salto=1' in s.path: return s.html('<a id=openPram><span>Iniciar sesion</span></a><script>setTimeout(()=>location.href="/2027/01/01/A",1200)</script>')
        pre='<script src="/cuelga.js"></script>' if m=='script' and ses else ''
        b=f"<title>Diario</title>{pre}<script>var fechaEdicion='2027/01/01'</script>{js}"+('<a id=openPram style="display:none"><span>x</span></a>' if ses else '<a id=openPram><span>Iniciar sesion</span></a>')
        if m in('cortesia','otra','otra_tarde') and not pid:
            idm='modal_freeEdition' if m=='cortesia' else 'modal_sorpresa'
            b+=f"<script>setTimeout(()=>document.body.insertAdjacentHTML('beforeend','<div id={idm} style=\"position:fixed;inset:0;z-index:99;background:#fff\">Aviso</div>'),{1300 if m=='otra_tarde' else 50})</script>"
        b+='<input id=txtUsername><input id=txtPassword><button id=gopram onclick="location.href=\'/entrar\'">x</button>'+cuelga
        s.html(b)
class S(socketserver.ThreadingMixIn,http.server.HTTPServer): daemon_threads=True
srv=S(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
cfg=types.ModuleType('config'); cfg.MERCURIO_USER='u'; cfg.MERCURIO_PASS='p'; cfg.MERCURIO_BASE_URL=f'http://127.0.0.1:{srv.server_port}'; cfg.PERFIL_NAVEGADOR=R+'/perfil'; cfg.CAPTURAS=R+'/cap'; sys.modules['config']=cfg
os.environ['NO_PROXY']=os.environ['no_proxy']='127.0.0.1,localhost'
import motor.lector_mercurio as L
L.avance=lambda m: None
for m in sys.argv[2:]:
    MODO['m']=m; MODO['envios']=0; MODO['mala']=m=='clave_mala'; shutil.rmtree(R+'/perfil',ignore_errors=True); t=time.time()
    try: i=asyncio.run(L.leer_edicion(date(2027,1,1))); r=f"BIEN páginas {i['paginas_leidas']} bloques {i['rollos']} alarmas {[a for a in i['alarmas'] if 'No se pudo' in a][:1]}"
    except Exception as e: r='FALLA '+str(e).split('\n')[0]
    print(f'{V:6} {m:10} {time.time()-t:6.1f}s envios de clave {MODO["envios"]} {r}',flush=True)
