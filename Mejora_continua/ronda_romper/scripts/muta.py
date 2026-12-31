import shutil,subprocess
from pathlib import Path
R=Path.home()/'rr'; W=R/'mut'
M=[('cortador','<= 36 or','<= 30 or'),('cortador','<= 36 or','<= 60 or'),('cortador','< 45 for','< 5 for'),('cortador',' or _A_MEDIAS.search(rollo[max(0, ini - 20):ini])',''),('cortador','|LLAMADO|NOTIFICACI[ÓO]N',''),('cortador','|JUZ(?:G','|XXZ(?:G'),
('cortador','motivo = "dos roles distintos en un mismo trozo, uno','motivo = "" and "x, uno'),('cortador','(?!-\\d[Oo])',''),('cortador','CAUSA\\s+ROL)\\b','XAUSA)\\b'),
('edicion','pegado = trae_otro_civil(a.texto)','pegado = False'),('edicion','if pegado and elimina:','if pegado:'),('edicion','if not pegado and es_voluntaria','if es_voluntaria'),('edicion','if not pegado and tribunal and re.search(r"(?i)polic','if tribunal and re.search(r"(?i)polic'),('edicion','if not pegado and tribunal and re.search(r"(?i)cobranza','if tribunal and re.search(r"(?i)cobranza'),
('edicion','(?!\\s+(?:de\\s+)?(?:cobranza|del\\s+trabajo))',''),('edicion','any(not _VOL_ROL.search(r[4]) for r in roles_en(cola))','roles_en(cola)'),('edicion',' and re.search(r"m[ií]nim[oa]", cola, re.I)',''),('filtros','if not _otro and _cs','if _cs'),('partidor','_PARTIDOR_SOLO.match','_PARTIDOR_SOLO.search')]
n=0
for f,a,b in M:
    if W.exists(): shutil.rmtree(W)
    shutil.copytree(R/'t14',W,ignore=shutil.ignore_patterns('Exploracion*','Vale_vista','__pycache__','Investigacion*')); shutil.copy(R/'datos/ref.xlsx',W/'causas_ojv.xlsx')
    p=W/'motor'/f'{f}.py'; s=p.read_bytes().decode(); assert s.count(a)>=1,(f,a); p.write_bytes(s.replace(a,b,1).encode())
    r=subprocess.run([str(R/'v/bin/python'),'pruebas/test_tanda14.py'],cwd=W,capture_output=True); n+=r.returncode!=0
    if r.returncode==0: print('NO LA VE',f,a[:60],'->',b[:30])
print('detecta',n,'de',len(M)); shutil.rmtree(W)
