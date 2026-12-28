"""Tanda 13 (27 de Diciembre de 2026). Una página de remates que llega vacía o con el número repetido ya no se pierde en silencio.
Sin internet, sin IA y sin cobro. Uso python pruebas/test_pagina_perdida.py desde la raíz del proyecto."""
import json
import os
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor import lector_mercurio as L  # noqa: E402
from motor.edicion import paginas_desde_captura, procesar, seccion_cortada  # noqa: E402
from motor.navegacion_logica import Pagina, analizar_pagina, ordenar  # noqa: E402
import modulo1_mercurio as M  # noqa: E402

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    fallas += not condicion
    print(("OK    " if condicion else "FALLA ") + nombre, "" if condicion else detalle)


def aviso(n):
    return (f"REMATE. {n}° JUZGADO CIVIL DE SANTIAGO, Huérfanos 1409, se rematará el día 20 de enero de 2027 el departamento {n}01 de calle Uno "
            f"100, comuna de Ñuñoa, inscrito a fojas 100 número 200 del año 2010. Mínimo $ 50.000.000. Demás antecedentes en causa Rol "
            f"C-{n}00-2024, Banco Uno con Pérez. El Secretario.\n")


CORNISA = "1616\nRemates de\npropiedades\n"
ANTES, DESPUES = "1612\nRemates\nSe rematan vehículos.\n", "1635\nPersonas buscadas\nSe busca.\n"
P6, P7, P8 = ANTES + CORNISA + aviso(6), CORNISA + aviso(7), CORNISA + aviso(8) + DESPUES
CUERPOS = {"F": "2026/12/27 n=9", "B": "2026/12/27 n=12", "C": "2026/12/27 n=12"}


def correr(paginas, cuerpos=CUERPOS):
    ps = [analizar_pagina(Pagina(c, n, f"{c}{n}x{i}", t)) for i, (c, n, t) in enumerate(paginas)]
    r = ordenar(ps, L.CUERPOS_SIN_LECTURA)
    viejo, leer = L.CAPTURAS, M._leer
    with tempfile.TemporaryDirectory() as d:
        L.CAPTURAS = Path(d)
        c = Path(d) / "2026-12-27"
        c.mkdir()
        inf = {"paginas_con_remates": L.guardar_paginas(c, ps, r.rollos), "rollos": [[p.nombre for p in x] for x in r.rollos],
               "alarmas": r.alarmas, "notas": r.notas, "cuerpos": cuerpos, "paginas_leidas": len(ps)}
        (c / "navegacion.json").write_text(json.dumps(inf), encoding="utf-8")
        M._leer = lambda f, u: inf
        try:
            M.extraer_mercurio("2026-12-27", dry_run=True)
            res = procesar(paginas_desde_captura(c)[0], "2026-12-27", usar_ia=False)
        finally:
            L.CAPTURAS, M._leer = viejo, leer
    return {x["rol"] for x in res["causas"]}, M.obtener_metricas(), r


roles, m, _ = correr([("F", 5, ""), ("F", 6, P6), ("F", 7, P7), ("F", 8, P8), ("F", 9, "")])
revisar("Día normal con páginas vacías al lado, completo", roles == {"600", "700", "800"} and not m["fallos"], m["fallos"])
for nombre, paginas, pag in (("Falta la primera", [("F", 6, ""), ("F", 7, P7), ("F", 8, P8)], "F7"), ("Falta la del medio", [("F", 6, P6), ("F", 7, ""), ("F", 8, P8)], "F7"),
                             ("Falta la última", [("F", 6, P6), ("F", 7, P7), ("F", 8, "")], "F7")):
    roles, m, _ = correr(paginas)
    revisar(nombre + ", informe incompleto y una sola frase", len(m["fallos"]) == 1 and pag in m["fallos"][0] and "Pueden faltar remates" in m["fallos"][0], m["fallos"])
    revisar(nombre + ", no queda además como nota sin importancia", not m.get("avisos_programa"), m.get("avisos_programa"))
SALE = P6 + "MÁS AVISOS ECONÓMICOS CLASIFICADOS EN PÁG. C 8\n"
LLEGA = "AVISOS ECONÓMICOS CLASIFICADOS VIENEN DE PÁGINA B 11\n" + P8
_, m, _ = correr([("B", 11, SALE), ("B", 12, "x"), ("C", 8, LLEGA)])
revisar("Salta de cuerpo con flecha verdadera, completo", not m["fallos"], m["fallos"])
for nombre, x, y in (("llega", SALE, ""), ("sale", "", LLEGA)):
    _, m, _ = correr([("B", 11, x), ("B", 12, "x"), ("C", 8, y)])
    revisar(f"Salta de cuerpo y se pierde la página que {nombre}, incompleto", len(m["fallos"]) == 1, m["fallos"])
_, m, _ = correr([("B", 8, P6), ("B", 9, P7)], {"B": "2026/10/13 n=9"})
revisar("La sección se acaba en la última hoja del cuerpo (13 de Octubre)", not m["fallos"], m["fallos"])
_, m, _ = correr([("B", 10, P6), ("B", 11, P7), ("C", 8, P8)])
revisar("Sigue en otro cuerpo sin flecha (13 de Noviembre)", not m["fallos"], m["fallos"])
_, m, _ = correr([("B", 10, P6), ("B", 11, ""), ("C", 9, P8)])
revisar("Se pierde la hoja de antes del salto (12 de Noviembre), incompleto", len(m["fallos"]) == 1, m["fallos"])
roles, m, r = correr([("F", 6, P6), ("F", 7, P7), ("F", 7, P8)])
revisar("Número repetido, se leen las dos", roles == {"600", "700", "800"} and not m["fallos"] and [[p.nombre for p in x] for x in r.rollos] == [["F6", "F7", "F8"]], (roles, m["fallos"]))
revisar("Número repetido queda anotado", any("dos páginas F7" in n for n in r.notas), r.notas)
revisar("Sin datos del cuerpo no inventa un corte al final", seccion_cortada([[("F6", P6)]], {}) == [], "")

print(f"\n{'TODO OK' if not fallas else str(fallas) + ' FALLAS'}")
sys.exit(1 if fallas else 0)
