import sys,os,json,re,logging,time,socket
from pathlib import Path
B=Path.home()/'rr'; V=os.environ.get('VER','pub'); R=Path(V) if V.startswith('/') else B/V
sys.path.insert(0,str(R)); sys.dont_write_bytecode=True
def _no(*a,**k): raise OSError('sin internet')
socket.socket.connect=_no
logging.disable(logging.CRITICAL)
from motor import direccion as DR, filtros as F, edicion as E, cortador as K, extraccion as X
DR.CARPETA_RESPUESTAS=B/'datos/ia'; F.CAUSAS_XLSX=str(B/'datos/ref.xlsx')
CAPS=B/'datos/caps'; EDS=sorted(x.name for x in CAPS.iterdir())
