"""Carta ANTES del remate y columna Carta del Excel (1 de Enero de 2027). No usa internet ni cobra."""
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
import openpyxl  # noqa: E402
import modulo5_reporte as M5  # noqa: E402
from motor import carta as K  # noqa: E402
from servidor import estado as E  # noqa: E402

fallas = 0


def revisar(nombre, obtenido, esperado=True):
    global fallas
    if obtenido != esperado:
        fallas += 1
        print("FALLA", nombre, "| salió", repr(obtenido), "| esperado", repr(esperado))


def fecha(t, ed="2026-12-01"):
    f = K.fecha_remate(t, ed)
    return f.isoformat() if f else None


# Fecha del remate, con avisos reales de Diciembre
for t, esperado in [
    ("19° JUZGADO CIVIL SANTIAGO, subastar á17 diciembre 2026 13:00 horas, videoconferencia", "2026-12-17"),
    ("7° JUZGADO CIVIL SANTIAGO, subastará28 diciembre 2026 12:30 horas", "2026-12-28"),
    ("rematará por videoconferencia, el día 29 de diciembre del año de 2026, a las 13:10 horas", "2026-12-29"),
    ("Zoom se rematará el día 28 de diciembre del año en curso, a las 12:00 horas", "2026-12-28"),
    ("se remata por videoconferencia, el 21/12/2026, a las 12:40 horas", "2026-12-21"),
    # el plazo de la garantía no es el remate
    ("se rematará el 16 de diciembre de 2026 a las 12:30 horas. Vale vista entregado el día lunes 14 de diciembre de 2026, entre las 9:00 y las 11:00", "2026-12-16"),
    # una fecha antigua del mismo aviso no es el remate
    ("el día 09 de febrero de 2027, a las 12:30 horas, se rematará. Inscrito según plano del 10 de mayo de 1973", "2027-02-09"),
    # error de tipeo del diario (4249-2018). Queda en blanco
    ("se rematará el día 29 de diciembre de 2025 a las 12:00 horas", None),
    ("se rematará el inmueble. Santiago, diez de diciembre", None),
    ("se rematará el 16 de diciembre de 2026 a las 12:30 horas. Se rematará el 18 de diciembre de 2026 a las 12:30 horas", None),
]:
    revisar(t[:60], fecha(t), esperado)

# Nombre del demandado
for dem, t, esperado in [
    ("Inventado", "Inmueble inscrito a nombre de José María Inventado Ficticio, a Fojas 18471", ("José María Inventado Ficticio", "aviso")),
    ("Ficticio", "a nombre del ejecutado don(a) Felipe Andrés Ficticio Ejemplo. El Rol de avalúo", ("Felipe Andrés Ficticio Ejemplo", "aviso")),
    ("Muestra", "demandado: Marisol Angélica Muestra Ejemplo Run 11111111-1", ("Marisol Angélica Muestra Ejemplo", "aviso")),
    ("", "demandado, Don Roberto Antonio Ejemplo Inventado, correspondiente", ("Roberto Antonio Ejemplo Inventado", "aviso")),
    ("", "a nombre de José Antonio Supuesto Ficticio, a Fojas 23542", (None, "sin nombre")),          # el dueño puede no ser el demandado
    ("Inventado", "a nombre de Rosa Elvira Muestra Ejemplo, a fojas 1", ("Inventado", "apellido")),      # otro apellido, no se usa
    ("Ejemplo Muestra, Felipe Eduardo", "", ("Felipe Eduardo Ejemplo Muestra", "caratula")),
    ("Ficticio Ejemplo Alberto Segundo", "", ("Alberto Segundo Ficticio Ejemplo", "caratula")),
    ("Muestra Ficticio Carlos", "", ("Carlos Muestra Ficticio", "caratula")),
    ("Inventado Ejemplo Juan Andres", "", ("Juan Andres Inventado Ejemplo", "caratula")),
    ("Ana Patricia Muestra Muestra", "", ("Ana Patricia Muestra Muestra", "caratula")),
    ("Piera Javiera Ejemplo Ficticio", "", ("Piera Javiera Ejemplo Ficticio", "caratula")),
    ("Von Ficticio Inventado", "", ("Von Ficticio Inventado", "caratula")),
    ("Juan José Muestra Ejemplo, Rut N°: 11.111.111-1", "", ("Juan José Muestra Ejemplo", "caratula")),
    ("Subsidio Habitacional/Ficticio", "a nombre de doña María Alejandra Ficticio Ejemplo, a Fojas", ("María Alejandra Ficticio Ejemplo", "aviso")),
    ("Inmobiliaria Santa Gloria SpA", "", (None, "empresa")),
    ("Cima Consultores Ltda", "", (None, "empresa")),
    ("VMS Chile S.A.", "", (None, "empresa")),
]:
    revisar(f"nombre {dem or t[:40]}", K.nombre_demandado(dem, t), esperado)

# La plantilla trae sus cinco datos enteros (Word a veces los parte al editar y no se podrían llenar)
with zipfile.ZipFile(K.PLANTILLA) as z:
    x = z.read("word/document.xml").decode("utf-8")
for k in ("fecha_carta", "nombre_completo", "direccion", "comuna", "remate_fijado"):
    revisar(f"la plantilla trae {{{{{k}}}}}", x.count("{{" + k + "}}"), 1)

# Causas de la tabla principal
T = "se rematará el 21 de enero de 2027, a las 13:45 hrs. "
def causa(rol, dem, texto=T, **k):
    return {"rol": rol, "año": "2025", "tribunal": "28° Juzgado Civil de Santiago", "corte": "C.A. de Santiago", "demandante": "Banco", "demandado": dem,
            "direccion": "x", "comuna": "Las Condes", "observaciones": "", "ediciones": ["2026-12-22"], "_textos": [texto],
            "_tasar": [{"dir_base": "calle César Cascabel 4387, departamento 123", "comuna": "Las Condes"}], **k}


causas = [causa("1", "Inventado", T + "inscrito a nombre de José María Inventado Ficticio, a Fojas 1"), causa("2", "Los Cuatro Hermanos SpA"),
          causa("3", "", "se rematará el inmueble", _tasar=[{"dir_base": None, "comuna": None}]), causa("4", "Rojas & Cía <b>")]
causas.append({k: v for k, v in causa("5", "Pérez").items() if k not in ("_textos", "_tasar")})
causas.append(causa("6", "Soto", _tasar=[{"dir_base": "Pasaje Uno 2, casa 3", "comuna": "Buin"}] * 2))
guardados = {}


def guardar(archivo, nombre, edicion):
    with zipfile.ZipFile(archivo) as z:
        revisar("el Word no queda dañado", z.testzip(), None)
        guardados[nombre] = re.sub(r"<[^>]+>", "|", z.read("word/document.xml").decode("utf-8"))
    return f"https://ejemplo/{edicion}/{nombre}"


k = K.preparar(causas, guardar)
revisar("cuenta", k, {"cartas": 4, "sin_carta": 2, "fallas": 0})
revisar("textos", [c["carta_texto"] for c in causas],
        ["Descargar carta", K.SIN_CARTA_EMPRESA, "Descargar carta (falta el nombre, la dirección, la comuna y la fecha del remate)",
         "Descargar carta", K.SIN_CARTA_PEGADO, "Descargar carta (hay más de una propiedad)"])
d1 = guardados["Carta C-1-2025 28 Juzgado Civil de Santiago.docx"]
for algo in ("Sr(a). José María Inventado Ficticio", "César Cascabel 4387, departamento 123", "Las Condes", "21 de enero del 2027", "Santiago, 22 de diciembre del 2026", "O a quien habite esta propiedad"):
    revisar(f"carta 1 trae {algo}", algo in d1)
revisar("no quedan llaves", "{{" in d1, False)
d3 = guardados["Carta C-3-2025 28 Juzgado Civil de Santiago.docx"]
revisar("sin nombre no hay Sr(a).", "Sr(a)" in d3, False)
revisar("sin nombre", "|A quien habite esta propiedad" in d3)
revisar("lo que falta queda con línea", d3.count(K.LINEA), 3)

# Supabase caído. El Excel sale igual y no se insiste con cada causa
intentos = []


def caido(*a):
    intentos.append(1)
    raise RuntimeError("sin conexión")


muchas = [causa(str(i), "Soto") for i in range(10, 20)]
salida, sys.stdout = sys.stdout, io.StringIO()
k = K.preparar(muchas, caido)
sys.stdout = salida
revisar("todas quedan con su texto", {c["carta_texto"] for c in muchas}, {K.SIN_CARTA_ERROR})
revisar("se deja de insistir", (len(intentos), k["fallas"]), (2, 10))

# Sin Supabase (pruebas en el PC) no se agrega nada
for v in ("SUPABASE_URL", "SUPABASE_KEY"):
    os.environ.pop(v, None)
sola = [causa("7", "Soto")]
K.preparar(sola)
revisar("sin Supabase no hay columna", "carta_texto" in sola[0], False)

# Excel
def hoja(cs):
    wb = openpyxl.Workbook()
    M5._escribir_hoja_datos(wb, cs, "Remates")
    with tempfile.TemporaryDirectory() as t:
        wb.save(Path(t) / "a.xlsx")
        return openpyxl.load_workbook(Path(t) / "a.xlsx")["Remates"]


h = hoja(causas)
enc = [c.value for c in h[1]]
revisar("Carta va justo antes de Observaciones", enc[-2:], ["Carta", "Observaciones"])
revisar("enlace", h.cell(2, len(enc) - 1).hyperlink.target.startswith("https://ejemplo/2026-12-22/"))
revisar("la empresa no lleva enlace", (h.cell(3, len(enc) - 1).value, h.cell(3, len(enc) - 1).hyperlink), (K.SIN_CARTA_EMPRESA, None))
revisar("sin cartas el Excel queda como antes", "Carta" in [c.value for c in hoja(sola)[1]], False)

# Enlace firmado de Supabase
os.environ.update(SUPABASE_URL="https://x.supabase.co/", SUPABASE_KEY="clave")
pedido = {}


def falso(req, s):
    pedido.update(url=req.full_url, datos=json.loads(req.data))
    return 200, json.dumps({"signedURL": "/object/sign/mercurio/cartas/2026-12-22/Carta C-1.docx?token=ab.c-d_e"}).encode()


real, E._abrir = E._abrir, falso
u = E.enlace("cartas/2026-12-22/Carta C-1.docx", 60, "Carta C-1.docx")
E._abrir = real
revisar("pide la firma", (pedido["url"], pedido["datos"]), ("https://x.supabase.co/storage/v1/object/sign/mercurio/cartas/2026-12-22/Carta%20C-1.docx", {"expiresIn": 60}))
revisar("enlace listo para el Excel", u, "https://x.supabase.co/storage/v1/object/sign/mercurio/cartas/2026-12-22/Carta%20C-1.docx?token=ab.c-d_e&download=Carta%20C-1.docx")

print("test_carta", "BIEN" if not fallas else f"{fallas} FALLA(S)")
sys.exit(1 if fallas else 0)
