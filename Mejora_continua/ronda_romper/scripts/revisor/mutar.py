import subprocess,sys,shutil,os
from pathlib import Path
R=Path.home()/'rr/rev/mut'; O=Path.home()/'rr/t14'; P=str(Path.home()/'rr/v/bin/python')
def corre():
    r=subprocess.run([P,'pruebas/test_tanda14.py'],cwd=R,capture_output=True,text=True); return r.returncode,[l[:90] for l in r.stdout.splitlines() if l.startswith('FALLA')],r.stderr[-200:] if r.returncode and 'Traceback' in r.stderr else ''
print('base',corre())
M=[
('cortador','sin limite inferior de 45',"if any(abs(ini - c) < 45 for c in cortes):","if False:"),
('cortador','45 a 400',"abs(ini - c) < 45","abs(ini - c) < 400"),
('cortador','max 36 a 60',"15 <= len(s) <= 36","15 <= len(s) <= 60"),
('cortador','max 36 a 30',"15 <= len(s) <= 36","15 <= len(s) <= 30"),
('cortador','sin palabra clave',"or not _ENCABEZADO_PALABRA.search(s)",""),
('cortador','solo JUEZ JUZGADO PARTIDOR',"JUZGADO|TRIBUNAL|JUEZA?|[ÁA]RBITR[OA]|PARTIDORA?|REMATE|EXTRACTO|LLAMADO|NOTIFICACI[ÓO]N|PARTICI[ÓO]N|PARTICIONAL|EN\\s+CAUSA\\s+ROL","JUZGADO|JUEZ|PARTIDOR"),
('cortador','sin quitar 780.',"(?:[\\d.,$\\s-]*\\.\\s+)?(?:\\([A-Z]\\)[\\s.]*)?","(?:\\([A-Z]\\)[\\s.]*)?"),
('cortador','minimo 12 letras a 1',"s)) < 12 or","s)) < 1 or"),
('edicion','R2 sin exigir minimo previo',"_OTRO_CIVIL.finditer(texto, mi.end())","_OTRO_CIVIL.finditer(texto, 0)"),
('edicion','R2 sin exigir segundo minimo',"and re.search(r\"m[ií]nim[oa]\", cola, re.I)",""),
('edicion','R2 sin exigir verbo',"re.search(r\"\\b(?:remat|subast)\\w*\", cola[:700], re.I) and",""),
('edicion','R2 acepta rol V',"any(not _VOL_ROL.search(r[4]) for r in roles_en(cola))","any(True for r in roles_en(cola))"),
('edicion','R2 no vale para voluntarias',"if not pegado and es_voluntaria","if es_voluntaria"),
('edicion','R2 no vale para Policia Local',"if not pegado and tribunal and re.search(r\"(?i)polic","if tribunal and re.search(r\"(?i)polic"),
('edicion','R2 no vale para Cobranza/Familia/Trabajo',"if not pegado and tribunal and re.search(r\"(?i)cobranza","if tribunal and re.search(r\"(?i)cobranza"),
('edicion','alerta a todo pegado, tambien civil sano',"if pegado and elimina:","if pegado:"),
('edicion','R2 cobranza cuenta como civil',"(?!\\s+(?:de\\s+)?(?:cobranza|del\\s+trabajo))",""),
('edicion','corte dudoso sin alerta',"elif a.revisar:","elif False:"),
('filtros','_otro siempre False',"_otro = any(\"pegado a un aviso que se elimina\" in a for a in c[\"alertas\"])","_otro = False"),
('filtros','PG1 apagado',"if not _otro and _cs and all(_cs)","if False and _cs and all(_cs)"),
('filtros','fojas vacias',"\"fojas\": _unir(f for p in props for f in p[\"fojas\"]),\n                              \"observaciones\": f\"Este","\"fojas\": \"\",\n                              \"observaciones\": f\"Este"),
('filtros','direccion vacia en pegado',"principal.append({**base, \"corte\": (corte_de(tribunal) or \"\") if tribunal else \"\", \"demandante\": dem, \"demandado\": ddo,\n                              \"direccion\": _unir(p[\"direccion\"] for p in props)","principal.append({**base, \"corte\": (corte_de(tribunal) or \"\") if tribunal else \"\", \"demandante\": dem, \"demandado\": ddo,\n                              \"direccion\": \"\""),
('cortador','R5 sin segundo lookahead',"(?!\\s?[-/]\\s?\\d{2}(?!\\d|\\s*[°º]))",""),
('cortador','R5 sin primer lookahead',"(?![-/.]\\d)",""),
('partidor','partidor en cualquier parte',"_PARTIDOR_SOLO.match(texto)","_PARTIDOR_SOLO.search(texto)"),
]
for mod,n,a,b in M:
    f=R/'motor'/f'{mod}.py'; s=(O/'motor'/f'{mod}.py').read_text()
    if a not in s: print('NO ENCUENTRA',n); continue
    f.write_text(s.replace(a,b,1)); c,fa,er=corre(); print('DETECTA ' if c else 'NO VE   ',mod,n,len(fa),er[:100]); f.write_text(s)
