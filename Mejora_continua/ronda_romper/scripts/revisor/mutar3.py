import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R=Path.home()/'rr/rev/c_t14'; O=Path.home()/'rr/t14'; P=str(Path.home()/'rr/v/bin/python')
def una(t): return subprocess.run([P,str(R/'pruebas'/t)],cwd=R,capture_output=True,text=True).returncode
TS=sorted(x.name for x in (R/'pruebas').glob('test_*.py'))
def todas():
    with ThreadPoolExecutor(8) as ex: return [t for t,c in zip(TS,ex.map(una,TS)) if c]
print('base, suites que fallan',todas())
P_="not pegado and "
M=[('cortador','tope 36 a 60',"13 <= len(s) <= 36","13 <= len(s) <= 60"),
('cortador','tope 36 a 30',"13 <= len(s) <= 36","13 <= len(s) <= 30"),
('cortador','sin _A_MEDIAS'," or _A_MEDIAS.search(rollo[max(0, ini - 20):ini])",""),
('cortador','_A_MEDIAS sin coma',"(?:,|\\b(?:caratulad","(?:\\b(?:caratulad"),
('cortador','_A_MEDIAS tambien tras correo o punto',"(?:,|\\b(?:caratulad","(?:[,.]|\\b(?:caratulad"),
('cortador','_A_MEDIAS bloquea tras .cl/.com',"(?:,|\\b(?:caratulad","(?:,|\\.cl|\\.com|\\b(?:caratulad"),
('cortador','no quitar numero anterior',"                ini = m.end()","                ini = 0"),
('cortador','ordinal tambien se quita',"not _ORDINAL_CIFRA.match(m.group(0)) and","True and"),
('cortador','sin JUZ cortado',"|JUZ(?:G(?:A(?:DO?)?)?)?$)",")"),
('cortador','sin CAUSA ROL',"|CAUSA\\s+ROL)\\b",")\\b"),
('cortador','solo JUZGADO/JUEZ/PARTIDOR',"JUZGADO|TRIBUNAL|JUEZA?|[ÁA]RBITR[OA]|PARTIDORA?|REMATE|EXTRACTO|LLAMADO|NOTIFICACI[ÓO]N|PARTICI[ÓO]N|PARTICIONAL|CAUSA\\s+ROL","JUZGADO|JUEZ|PARTIDOR"),
('cortador','sin 45',"if any(abs(ini - c) < 45 for c in cortes):","if False:"),
('cortador','sin rol a medias',"if not motivo and len(dist) == 1 and _rol_a_medias(t, dist[0][1]):","if False:"),
('cortador','rol a medias sin comparar',"!= rol for m in","!= '' for m in"),
('cortador','rol a medias sin 2O24',"|\\d[Oo]\\d\\d)",")"),
('cortador','R5 vuelve al original',"(?!(?:\\s?[-/]\\s?|\\.)\\d{2}(?![\\d:]|\\s*[°º]|\\s+de\\b))(?!-\\d[Oo])",""),
('edicion','R2 no vale voluntarias',"if not pegado and es_voluntaria","if es_voluntaria"),
('edicion','R2 no vale Policia Local',"if not pegado and tribunal and re.search(r\"(?i)polic","if tribunal and re.search(r\"(?i)polic"),
('edicion','R2 no vale Cobranza/Familia',"if not pegado and tribunal and re.search(r\"(?i)cobranza","if tribunal and re.search(r\"(?i)cobranza"),
('edicion','alerta a civiles sanos',"if pegado and elimina:","if pegado:"),
('edicion','R2 sin segundo minimo',"and re.search(r\"m[ií]nim[oa]\", cola, re.I)",""),
('edicion','R2 acepta rol V',"any(not _VOL_ROL.search(r[4]) for r in roles_en(cola))","any(True for r in roles_en(cola))"),
('edicion','R2 cuenta cobranza como civil',"(?!\\s+(?:de\\s+)?(?:cobranza|del\\s+trabajo))",""),
('edicion','R2 sin tilde remátese',"rem[aá]t[ae]se","remat[ae]se"),
('edicion','corte dudoso sin alerta (apaga dos roles)',"elif a.revisar:","elif False:"),
('filtros','direccion vacia en pegado',"\"direccion\": _unir(p[\"direccion\"] for p in props), \"comuna\": _unir(p[\"comuna\"] for p in props),\n                              \"fojas\"","\"direccion\": \"\", \"comuna\": _unir(p[\"comuna\"] for p in props),\n                              \"fojas\""),
('filtros','comuna vacia en pegado',"\"comuna\": _unir(p[\"comuna\"] for p in props),\n                              \"fojas\"","\"comuna\": \"\",\n                              \"fojas\""),
('filtros','_otro False',"_otro = any(\"pegado a un aviso que se elimina\" in a for a in c[\"alertas\"])","_otro = False"),
('partidor','partidor en cualquier parte',"_PARTIDOR_SOLO.match(texto)","_PARTIDOR_SOLO.search(texto)")]
for mod,n,a,b in M:
    f=R/'motor'/f'{mod}.py'; s=(O/'motor'/f'{mod}.py').read_text()
    if a not in s: print('NO ENCUENTRA',n); continue
    f.write_text(s.replace(a,b,1)); d=una('test_tanda14.py'); print('DETECTA' if d else 'NO VE tanda14, otras: %s'%todas(),'|',n,flush=True); f.write_text(s)
