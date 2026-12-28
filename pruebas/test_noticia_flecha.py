"""27 de Diciembre de 2026. La página B6 traía una noticia que empieza con "Viene de página B 4". El programa la tomó por la flecha
de los avisos clasificados, armó el bloque B4-B6, no encontró guardado el texto de B4 y se cayó en los 7 intentos del día.
Sin internet, sin IA y sin cobro. Uso python pruebas/test_noticia_flecha.py desde la raíz del proyecto."""
import json
import os
import random
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
os.environ.update(CORREO_DIEGO="diego@x", CORREO_ABOGADO="abogado@x", SUPABASE_URL="https://x", SUPABASE_KEY="x")
from motor import lector_mercurio as L  # noqa: E402
from motor.edicion import paginas_desde_captura, procesar  # noqa: E402
from motor.navegacion_logica import Pagina, analizar_pagina, ordenar  # noqa: E402
import modulo1_mercurio as M  # noqa: E402
from servidor import diario as D  # noqa: E402

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    fallas += not condicion
    print(("OK    " if condicion else "FALLA ") + nombre, "" if condicion else detalle)


AVISO = ("ECONÓMICOS CLASIFICADOS\n1616\nRemates de\npropiedades\nREMATE. {n}° JUZGADO CIVIL DE SANTIAGO, Huérfanos 1409, se rematará el día 20 de "
         "enero de 2027 el departamento {n}01 de calle Uno 100, comuna de Ñuñoa, inscrito a fojas 100 número 200 del año 2010. Mínimo "
         "$ 50.000.000. Demás antecedentes en causa Rol C-{n}00-2024, Banco Uno con Pérez. El Secretario.\n")
NOTICIA = "ECONOMÍA Y NEGOCIOS\nMinistro apunta al directorio\nViene de página {}\nl sábado pasado el ministro llevaba un día en el cargo.\n"


def edicion(paginas, carpeta):
    """Lo mismo que hace leer_edicion después de leer, con páginas de texto."""
    ps = [analizar_pagina(Pagina(c, n, f"{c}{n}id", t)) for c, n, t in paginas]
    for p in ps:
        p.geo = None
    r = ordenar(ps, sin_leer=L.CUERPOS_SIN_LECTURA)
    inf = {"paginas_con_remates": L.guardar_paginas(Path(carpeta), ps, r.rollos), "rollos": [[p.nombre for p in x] for x in r.rollos],
           "alarmas": r.alarmas, "notas": r.notas, "paginas_leidas": len(ps)}
    (Path(carpeta) / "navegacion.json").write_text(json.dumps(inf), encoding="utf-8")
    return inf


F = [("F", 6, "1612\nRemates\nVehículos.\n" + AVISO.format(n=6)), ("F", 7, AVISO.format(n=7)), ("F", 8, AVISO.format(n=8))]
# 1. El caso real
with tempfile.TemporaryDirectory() as d:
    inf = edicion([("B", 4, "Otra noticia"), ("B", 5, "Texto"), ("B", 6, NOTICIA.format("B 4"))] + F, d)
    revisar("La noticia no arma un bloque", inf["rollos"] == [["F6", "F7", "F8"]] and not inf["alarmas"], inf)
    r = procesar(paginas_desde_captura(Path(d))[0], "2026-12-27", usar_ia=False)
    revisar("Salen las 3 causas del día", len(r["causas"]) == 3, len(r["causas"]))
# 2. Una noticia que viene de la portada no deja el informe como incompleto (tanda 11, cuerpo A)
with tempfile.TemporaryDirectory() as d:
    inf = edicion([("B", 2, NOTICIA.format("A 1"))] + F, d)
    revisar("Noticia que viene de A 1, sin alarmas", not inf["alarmas"], inf["alarmas"])
# 2b. La noticia comparte página con los remates. No parte el bloque ni deja el informe como incompleto
for a in ("B 4", "A 1", "B 44"):
    with tempfile.TemporaryDirectory() as d:
        inf = edicion([("B", 4, "Otra noticia")] + F[:2] + [("F", 8, NOTICIA.format(a) + "x " * 40 + AVISO.format(n=8))], d)
        revisar(f"Noticia de {a} en una página con remates", inf["rollos"] == [["F6", "F7", "F8"]] and not inf["alarmas"], inf)
# 3. Las flechas verdaderas siguen contando, con y sin cornisa
for nombre, texto in (("con cornisa", "VIENEN DE PÁGINA B 11\n" + AVISO.format(n=9)),
                      ("sin cornisa", "AVISOS ECONÓMICOS CLASIFICADOS VIENEN DE PÁGINA B 11\nREMATE. 3° JUZGADO CIVIL, Rol C-300-2024")):
    with tempfile.TemporaryDirectory() as d:
        inf = edicion([("B", 11, "Página sin cornisa ni flecha"), ("C", 8, texto)], d)
        rollos, al = paginas_desde_captura(Path(d))
        revisar(f"Flecha verdadera {nombre}, el bloque se arma y B11 queda guardada",
                inf["rollos"] == [["B11", "C8"]] and [n for n, _ in rollos[0]] == ["B11", "C8"], inf)
# 4. Si igual falta una página en la captura, se sigue con las demás y se avisa
with tempfile.TemporaryDirectory() as d:
    inf = edicion(F, d)
    inf["rollos"].append(["B4", "B6"])
    (Path(d) / "navegacion.json").write_text(json.dumps(inf), encoding="utf-8")
    rollos, al = paginas_desde_captura(Path(d))
    revisar("Falta una página, siguen las demás con alarma", [n for r in rollos for n, _ in r] == ["F6", "F7", "F8"] and len(al) == 2, al)
    L.CAPTURAS, viejo = Path(d), L.CAPTURAS
    (Path(d) / "2026-12-27").mkdir()
    for x in Path(d).glob("*.*"):
        x.rename(Path(d) / "2026-12-27" / x.name)
    M.extraer_mercurio(date(2026, 12, 27), dry_run=True, usar_captura=True)
    m = M.obtener_metricas()
    revisar("El informe sale marcado como incompleto", len(m["fallos"]) == 2 and "la página B4" in m["fallos"][0], m["fallos"])
    L.CAPTURAS = viejo
# 4b. Caracteres invisibles o rotos en el diario. La página se guarda y el texto queda apto para Excel
with tempfile.TemporaryDirectory() as d:
    edicion([("F", 6, AVISO.format(n=6).replace("Banco Uno", "Banco\x02 U\x00no\ud800"))], d)
    t = paginas_desde_captura(Path(d))[0][0][0][1]
    revisar("Sin caracteres que Excel rechace", "Banco Uno" in t and "\x02" not in t and "\x00" not in t, repr(t[-120:]))
# 5. Ediciones al azar con flechas y noticias en cualquier página. Nunca se cae y nunca pierde una página con remates
random.seed(27)
malas = []
for k in range(400):
    hojas = [(c, n) for c in "BCDFG" for n in range(1, random.randint(2, 9))]
    ini = random.randrange(len(hojas))
    rem = set(hojas[ini:ini + random.randint(1, 4)])
    paginas = []
    for j, (c, n) in enumerate(hojas):
        a = f"{random.choice('ABCDFGR')} {random.randint(1, 12)}"
        t = AVISO.format(n=j + 1) if (c, n) in rem else random.choice(["", "Texto", NOTICIA.format(a), "ECONÓMICOS CLASIFICADOS\nEmpleos\nVIENEN DE PÁGINA " + a])
        if random.random() < .15:
            t += "\nMÁS AVISOS ECONÓMICOS CLASIFICADOS EN PÁG. " + a
        paginas.append((c, n, t))
    with tempfile.TemporaryDirectory() as d:
        try:
            edicion(paginas, d)
            rollos, _ = paginas_desde_captura(Path(d))
            procesar(rollos, "2026-12-27", usar_ia=False)
            leidas = {n for r in rollos for n, _ in r}
            if {f"{c}{n}" for c, n in rem} - leidas:
                malas.append((k, "perdió páginas"))
        except Exception as e:
            malas.append((k, repr(e)))
revisar("400 ediciones al azar, ninguna se cae ni pierde páginas con remates", not malas, malas[:5])
# 6. El correo a Diego dice qué pasó
SALIDA = ('[07:06:32] Navegador cerrado. 36 páginas leídas. Ordenando\n  ERROR INESPERADO DEL PROGRAMA. \'B4\'\nTraceback (most recent call last):\n'
          '  File "/home/runner/work/R/R/main.py", line 176, in main\n    causas = 1\n  File "/home/runner/work/R/R/motor/edicion.py", line 139, in paginas_desde_captura\n'
          "KeyError: 'B4'\n  Avise a Diego y envíele el archivo más nuevo de la carpeta logs.")
enviados = []
D.enviar = lambda para, asunto, texto, *a, **k: enviados.append((para, asunto, texto))
D.avisos_de_falla(1, SALIDA, intentos=7)
abogado, diego = enviados
revisar("Asunto con la causa", "Código 1. Error del programa" in diego[1], diego[1])
revisar("Dice etapa, error y lugar", all(x in diego[2] for x in ("se leyó bien (36 páginas)", "KeyError: 'B4'", "motor/edicion.py, línea 139")), diego[2][:600])
revisar("Al abogado no le llega nada técnico", "KeyError" not in abogado[2] and "código" not in abogado[1].lower(), abogado)
revisar("Sin leer el diario también explica", "mientras leía" in D.que_paso(1, "Iniciando Playwright\nTimeoutError: x"), D.que_paso(1, "Iniciando Playwright\nTimeoutError: x"))

revisar("Una falla de Supabase no se confunde con el diario", "La falla no fue al leer el diario" in D.que_paso(1, "Traceback\nHTTPError: 503"), "")

print(f"\n{'TODO OK' if not fallas else str(fallas) + ' FALLAS'}")
sys.exit(1 if fallas else 0)
