"""Aviso por tribunal en Observaciones, pedido de Diego del 11 de Diciembre de 2026. 21°, 23° y 27° Juzgado Civil de
Santiago con "TRIBUNAL EXTREMADAMENTE LENTO PRECAUCIÓN!" en negrita y rojo, 8° Juzgado Civil de Santiago con "Abogado: conoce
la coordinadora" en letra normal, solo en la tabla principal. También revisa que excel_deuda.py (tarea de la Deuda del PJUD)
conserve el rojo al copiar el Excel. Sin internet. Uso python pruebas/test_aviso_tribunal.py desde la raíz del proyecto."""
import os
import subprocess
import sys
import tempfile
import json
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


# 1. Qué tribunal lleva aviso
for trib, esperado in [("27° Juzgado Civil de Santiago", "lento"), ("21° Juzgado Civil de Santiago", "lento"),
                       ("23° Juzgado Civil de Santiago", "lento"), ("23º Juzgado Civil de Santiago", "lento"),
                       ("8° Juzgado Civil de Santiago", "coordinadora"), ("18° Juzgado Civil de Santiago", None),
                       ("28° Juzgado Civil de Santiago", None), ("2° Juzgado Civil de Santiago", None),
                       ("1° Juzgado Civil de Puente Alto", None), ("21° Juzgado Civil de Concepción", None),
                       ("8° Juzgado de Letras de Antofagasta", None), ("", None), (None, None)]:
    revisar(f"aviso_tribunal({trib!r})", M5.aviso_tribunal(trib) == esperado, f"da {M5.aviso_tribunal(trib)!r}")

# 2. Texto de la celda
v = M5.observacion_con_aviso("27° Juzgado Civil de Santiago", "Dirección para revisar")
revisar("lento es texto enriquecido", isinstance(v, CellRichText))
revisar("lento, texto completo", str(v) == M5.AVISO_LENTO + " Dirección para revisar", repr(str(v)))
v = M5.observacion_con_aviso("21° Juzgado Civil de Santiago", "")
revisar("lento sin observación", str(v) == M5.AVISO_LENTO, repr(str(v)))
v = M5.observacion_con_aviso("8° Juzgado Civil de Santiago", "Otra región")
revisar("coordinadora en texto normal", v == "Abogado: conoce la coordinadora. Otra región", repr(v))
revisar("coordinadora sin observación", M5.observacion_con_aviso("8° Juzgado Civil de Santiago", "") == "Abogado: conoce la coordinadora")
revisar("sin aviso queda igual", M5.observacion_con_aviso("3° Juzgado Civil de Santiago", "Algo") == "Algo")

# 3. Excel generado
base = dict(año="2024", corte="C.A. de Santiago", demandante="Banco", demandado="Deudor", direccion="Calle Uno 123",
            comuna="Santiago", region_rm=True)
causas = [dict(base, rol="100", tribunal="27° Juzgado Civil de Santiago", observaciones="Revisar dirección"),
          dict(base, rol="200", tribunal="8° Juzgado Civil de Santiago", observaciones=""),
          dict(base, rol="300", tribunal="5° Juzgado Civil de Santiago", observaciones="Nada")]
tmp = tempfile.mkdtemp()
M5.REPORTES_DIR = tmp
ruta = M5.generar_reporte(causas, {"ediciones": ["2026-12-11"]})
wb = openpyxl.load_workbook(ruta, rich_text=True)
ws = wb["Remates"]
enc = [c.value for c in ws[1]]
ci_obs, ci_rol = enc.index("Observaciones") + 1, enc.index("ROL") + 1
obs = {str(ws.cell(r, ci_rol).value): ws.cell(r, ci_obs).value for r in range(2, 5)}
c100 = obs.get("100")
revisar("Excel 27°, texto", str(c100) == M5.AVISO_LENTO + " Revisar dirección", repr(str(c100)))
bloque = c100[0] if isinstance(c100, CellRichText) else None
revisar("Excel 27°, negrita y rojo", bloque is not None and bloque.font.b and str(bloque.font.color.rgb).endswith("FF0000"),
        repr(getattr(getattr(bloque, "font", None), "color", None)))
revisar("Excel 8°", obs.get("200") == "Abogado: conoce la coordinadora", repr(obs.get("200")))
revisar("Excel 5° sin cambio", obs.get("300") == "Nada", repr(obs.get("300")))

# 4. La tarea de la Deuda del PJUD conserva el rojo al copiar el Excel
res = os.path.join(tmp, "resultados.json")
json.dump([{"rol": "100", "anio": "2024", "tribunal": "27° Juzgado Civil de Santiago", "deuda_uf": None,
            "deuda_clp": 1000, "observacion": "Prueba", "otros_creditos": ""}], open(res, "w", encoding="utf-8"))
salida = os.path.join(tmp, "final.xlsx")
p = subprocess.run([sys.executable, str(RAIZ / "Exploracion_PJUD/instrucciones/excel_deuda.py"), "--entrada", ruta,
                    "--resultados", res, "--salida", salida], capture_output=True, text=True)
revisar("excel_deuda.py corre", p.returncode == 0, (p.stdout + p.stderr)[-200:])
if p.returncode == 0:
    ws2 = openpyxl.load_workbook(salida, rich_text=True)["Remates"]
    enc2 = [c.value for c in ws2[1]]
    fila = next(r for r in range(2, ws2.max_row + 1) if str(ws2.cell(r, enc2.index("ROL") + 1).value) == "100")
    v2 = ws2.cell(fila, enc2.index("Observaciones") + 1).value
    b2 = v2[0] if isinstance(v2, CellRichText) else None
    revisar("Excel final del PJUD conserva negrita y rojo", b2 is not None and b2.font.b and str(b2.font.color.rgb).endswith("FF0000"),
            repr(str(v2)))

print("TODO OK" if fallas == 0 else f"{fallas} FALLA(S)")
sys.exit(1 if fallas else 0)
