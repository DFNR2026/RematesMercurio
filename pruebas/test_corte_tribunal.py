"""Corte y Tribunal angostos, pedido de Diego del 12 de Diciembre de 2026. El texto de las celdas no cambia (la tarea de la
Deuda del PJUD lee Corte y Tribunal por su nombre), solo cómo se ven. Corte en letra 6 y columna de 6. Tribunal con el número
en negrita tamaño 11 y el resto en letra 6, columna de 7 (se ve el número y el resto se corta). Las tablas de abajo con el Tribunal igual y corridas a la derecha
para que lo largo no caiga en las columnas angostas. Revisa también que excel_deuda.py siga encontrando las causas y no achique la Deuda.
Sin internet. Uso python pruebas/test_corte_tribunal.py desde la raíz del proyecto."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ.pop("INCITI_API_KEY", None)

import openpyxl  # noqa: E402
from openpyxl.cell.rich_text import CellRichText  # noqa: E402
import modulo5_reporte as M5  # noqa: E402

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    if not condicion:
        fallas += 1
    print(("OK    " if condicion else "FALLA ") + nombre, detalle)


# 1. tribunal_compacto no cambia el texto
for t in ["27° Juzgado Civil de Santiago", "3º Juzgado Civil de Santiago", "2° Juzgado de Letras de San Bernardo",
          "1° Juzgado Civil de Puente Alto", "10°  Juzgado Civil de Santiago"]:
    v = M5.tribunal_compacto(t)
    revisar(f"compacto {t!r}", isinstance(v, CellRichText) and str(v) == t, repr(str(v)))
for t in ["Juzgado Civil de Santiago", "Juzgado de Letras de Talagante", "", None, "Sin avisos sin rol en esta edición", "2025"]:
    v = M5.tribunal_compacto(t)
    revisar(f"sin cambio {t!r}", not isinstance(v, CellRichText) and v == ("" if t is None else t), repr(v))
v = M5.tribunal_compacto("27° Juzgado Civil de Santiago")
revisar("número en negrita tamaño 11", v[0].font.b and v[0].font.sz == 11 and v[0].text == "27°", repr(v[0].text))
revisar("resto en letra 6", v[1].font.sz == 6 and v[1].text == " Juzgado Civil de Santiago", repr(v[1].text))

# 2. Excel generado
base = dict(año="2024", corte="C.A. de Santiago", demandante="Banco", demandado="Deudor", direccion="Calle Uno 123",
            comuna="Santiago", region_rm=True, observaciones="")
causas = [dict(base, rol="100", tribunal="27° Juzgado Civil de Santiago"),
          dict(base, rol="200", tribunal="2° Juzgado de Letras de San Bernardo", corte="C.A. de San Miguel"),
          dict(base, rol="300", tribunal="Juzgado Civil de Santiago")]
met = {"ediciones": ["2026-12-12"],
       "ya_informadas": [dict(tribunal="16° Juzgado Civil de Santiago", rol="9797", año="2025", direccion="Diógenes 2949",
                              publicado="Este aviso ha salido en El Mercurio los días 11 y 12 de diciembre del 2026")],
       "excluidos_cbr": [dict(tribunal="8° Juzgado Civil de Santiago", rol="7050", año="2022", cbr_anio=2019)],
       "descartados": [dict(tribunal="9° Juzgado Civil de Santiago", rol="2946", año="2026",
                            motivo="Propiedad fuera de RM: Antofagasta")],
       "sin_rol": [dict(tribunal="5° Juzgado Civil de Santiago", caratula="Banco con Deudor", direccion="Calle Dos 456",
                        comuna="Ñuñoa", pagina="B12", motivo="Sin rol")]}
tmp = tempfile.mkdtemp()
M5.REPORTES_DIR = tmp
ruta = M5.generar_reporte(causas, met)
ws = openpyxl.load_workbook(ruta, rich_text=True)["Remates"]
enc = [c.value for c in ws[1]]
cc, ct, cr = enc.index("Corte") + 1, enc.index("Tribunal") + 1, enc.index("ROL") + 1
revisar("ancho Corte 6", ws.column_dimensions["C"].width == 6, ws.column_dimensions["C"].width)
revisar("ancho Tribunal 7", ws.column_dimensions["D"].width == 7, ws.column_dimensions["D"].width)
revisar("Tribunal sin achicar, el número queda grande", not ws.cell(2, 4).alignment.shrink_to_fit)
revisar("encabezados Corte y Tribunal achicables", ws.cell(1, 3).alignment.shrink_to_fit and ws.cell(1, 4).alignment.shrink_to_fit)
filas = {str(ws.cell(r, cr).value): r for r in range(2, 5)}
r = filas["100"]
revisar("Corte con su texto completo", ws.cell(r, cc).value == "Santiago", repr(ws.cell(r, cc).value))
revisar("Corte en letra 6 y achicable", ws.cell(r, cc).font.sz == 6 and ws.cell(r, cc).alignment.shrink_to_fit)
vt = ws.cell(r, ct).value
revisar("Tribunal enriquecido y con el mismo texto", isinstance(vt, CellRichText) and str(vt) == "27° Juzgado Civil de Santiago")
revisar("San Miguel con su texto completo", ws.cell(filas["200"], cc).value == "San Miguel")
revisar("Tribunal sin número queda en texto normal", ws.cell(filas["300"], ct).value == "Juzgado Civil de Santiago")
abajo = {}
for fila in range(6, ws.max_row + 1):
    a = ws.cell(fila, 1).value
    if a is not None:
        abajo[str(a)] = fila
f16 = abajo.get("16° Juzgado Civil de Santiago")
revisar("Ya informadas, Tribunal enriquecido", f16 and isinstance(ws.cell(f16, 1).value, CellRichText))
revisar("Ya informadas, columna D vacía", f16 and ws.cell(f16, 4).value in (None, ""))
revisar("Ya informadas, Dirección en la columna E", f16 and ws.cell(f16, 5).value == "Diógenes 2949", repr(f16 and ws.cell(f16, 5).value))
revisar("Ya informadas, Año sigue en la C", f16 and str(ws.cell(f16, 3).value) == "2025")
f9 = abajo.get("9° Juzgado Civil de Santiago")
revisar("Descartadas, Motivo en la columna E", f9 and ws.cell(f9, 5).value == "Propiedad fuera de RM: Antofagasta")
tit = abajo.get("PROPIEDADES NUEVAS EXCLUIDAS (dominio >= 2019)")
f8 = abajo.get("8° Juzgado Civil de Santiago")
revisar("Excluidas, Año Dominio en la columna E", f8 and ws.cell(f8, 5).value == 2019, repr(f8 and ws.cell(f8, 5).value))
rango = next((rg for rg in ws.merged_cells.ranges if rg.min_row == tit), None)
revisar("Título de excluidas combinado hasta la E", rango is not None and rango.max_col == 5, str(rango))
f5 = abajo.get("5° Juzgado Civil de Santiago")
revisar("Sin rol, Carátula en la columna E", f5 and ws.cell(f5, 5).value == "Banco con Deudor", repr(f5 and ws.cell(f5, 5).value))
revisar("Sin rol, B, C y D vacías", f5 and all(ws.cell(f5, c).value in (None, "") for c in (2, 3, 4)))
encab = [fila for fila in range(6, ws.max_row + 1) if ws.cell(fila, 1).value == "Tribunal"]
revisar("Encabezados de abajo sin cambio", encab and all(ws.cell(fila, 1).value == "Tribunal" for fila in encab))

# 3. La tarea de la Deuda del PJUD sigue encontrando las causas y no achica la Deuda
res = os.path.join(tmp, "resultados.json")
json.dump([{"rol": "100", "anio": "2024", "tribunal": "27° Juzgado Civil de Santiago", "deuda_uf": None, "deuda_clp": 1000,
            "observacion": "Mandamiento del 1 de enero del 2024 (folio 1, cuaderno de apremio). Texto largo para la prueba.",
            "otros_creditos": ""}], open(res, "w", encoding="utf-8"))
salida = os.path.join(tmp, "final.xlsx")
p = subprocess.run([sys.executable, str(RAIZ / "Exploracion_PJUD/instrucciones/excel_deuda.py"), "--entrada", ruta,
                    "--resultados", res, "--salida", salida], capture_output=True, text=True)
revisar("excel_deuda.py encuentra la causa", p.returncode == 0 and "Llenas 1" in p.stdout, (p.stdout + p.stderr)[-200:])
if p.returncode == 0:
    w2 = openpyxl.load_workbook(salida, rich_text=True)["Remates"]
    e2 = [c.value for c in w2[1]]
    f = next(x for x in range(2, 5) if str(w2.cell(x, e2.index("ROL") + 1).value) == "100")
    d = w2.cell(f, e2.index("Observación deuda") + 1)
    revisar("Observación deuda no se achica", not d.alignment.shrink_to_fit)
    revisar("Tribunal sigue enriquecido en el Excel final", isinstance(w2.cell(f, e2.index("Tribunal") + 1).value, CellRichText))
    # 22 de Diciembre de 2026. Corte y Tribunal van cortados a propósito. Ajustarlos dejaba filas de 84 puntos de alto.
    revisar("Tribunal no se ajusta ni agranda la fila", not w2.cell(f, e2.index("Tribunal") + 1).alignment.wrap_text
            and w2.row_dimensions[f].height <= 60, w2.row_dimensions[f].height)
# Con un resultado que no calza con ninguna fila no se guarda nada, para que el Excel malo no quede con el nombre bueno.
json.dump([{"rol": "999", "anio": "2024", "tribunal": "27° Juzgado Civil de Santiago"}], open(res, "w", encoding="utf-8"))
malo = os.path.join(tmp, "malo.xlsx")
p = subprocess.run([sys.executable, str(RAIZ / "Exploracion_PJUD/instrucciones/excel_deuda.py"), "--entrada", ruta,
                    "--resultados", res, "--salida", malo], capture_output=True, text=True)
revisar("Con ATENCIÓN no se guarda el Excel", p.returncode == 2 and not os.path.exists(malo), p.stdout[-200:])

print("TODO OK" if fallas == 0 else f"{fallas} FALLA(S)")
sys.exit(1 if fallas else 0)
