"""Formato del Excel pedido por Diego el 1 de Diciembre de 2026. Dirección limpia y Tipo Inmu, sin la columna Fs., Corte
y Tribunal sin cambios (los usa la tarea de la Deuda del PJUD), Tipo Inmu también en Ya informadas, sin rol y la tabla aparte,
y el tope de tasaciones en 40 y 25 minutos. Sin internet. Uso python pruebas/test_formato_excel.py desde la raíz del proyecto."""
import os
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ.pop("INCITI_API_KEY", None)
os.environ.pop("TASACION_TOPE", None)

import openpyxl  # noqa: E402
import modulo5_reporte as M5  # noqa: E402
from motor import tasacion as T  # noqa: E402

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    if not condicion:
        fallas += 1
    print(("OK    " if condicion else "FALLA ") + nombre, detalle)


CASOS = [
    # Los tres ejemplos de Diego, con la calle completa (Domingo Tocornal) como él aclaró
    ("Edificio Dublé Canning. calle Dublé Almeyda 1424, departamento 807", "Dublé Almeyda 1424", "Edificio Dublé Canning DPTO 807"),
    ("Avenida Domingo Tocornal 049, departamento 31", "Domingo Tocornal 049", "DPTO 31"),
    ("Pasaje Los Hibiscos Oriente 2723", "Los Hibiscos Oriente 2723", "Pasaje"),
    # Sin otro dato, Calle o Avenida va a Tipo Inmu
    ("calle San Rafael 4871", "San Rafael 4871", "Calle"),
    ("Avenida Concha y Toro 2465", "Concha y Toro 2465", "Avenida"),
    ("calle del Parque 0576", "del Parque 0576", "Calle"),
    # Condominios con estacionamiento y bodega
    ("Condominio de departamentos Nuevo Portugal. calle Portugal 968, departamento 1810. Estacionamiento 132. Bodega 211",
     "Portugal 968", "Condominio de departamentos Nuevo Portugal DPTO 1810. Estacionamiento 132. Bodega 211"),
    ("Condominio de casas Cumbres de Alto Macul. calle Macul Alto 6544, casa 38", "Macul Alto 6544",
     "Condominio de casas Cumbres de Alto Macul Casa 38"),
    ("Edificio. calle Corona Sueca 8796 B", "Corona Sueca 8796 B", "Edificio"),
    # Sin tipo de vía conocido
    ("Carmen Sylva 2326, departamento 605", "Carmen Sylva 2326", "DPTO 605"),
    ("Río Calle-Calle 0296", "Río Calle-Calle 0296", ""),
    # Pasaje sale siempre de la Dirección, aunque el pasaje tenga un número por nombre o haya DPTO (Diego, 1 de Diciembre)
    ("Pasaje 9 Rodolfo Oroz 2157", "Rodolfo Oroz 2157", "Pasaje 9"),
    ("Pasaje Seis Araucana 760", "Araucana 760", "Pasaje 6"),
    ("Pasaje Diez - Ester Hunneus de Claro 2163", "Ester Hunneus de Claro 2163", "Pasaje 10"),
    ("Pasaje 3 Los Aromos 15, casa 2", "Los Aromos 15", "Casa 2. Pasaje 3"),
    ("Calle Uno 123", "Calle Uno 123", "Calle"),
    ("Pasaje Miguel de Cervantes 4135 C, departamento 22", "Miguel de Cervantes 4135 C", "DPTO 22. Pasaje"),
    ("Pasaje Guardi 8980, lote N° 29", "Guardi 8980", "Lote N° 29. Pasaje"),
    ("pasaje Amenofis 16533", "Amenofis 16533", "Pasaje"),
    # Varias propiedades
    ("Edificio. Avenida Vicuña Mackenna 1281, departamento 801-B / Edificio. Avenida Vicuña Mackenna 1281, Departamento 1816-B",
     "Vicuña Mackenna 1281", "Edificio DPTO 801-B / Edificio DPTO 1816-B"),
    ("calle Zurich 248, departamento 94 / calle Ebro 2751, departamento 1303", "Zurich 248 / Ebro 2751", "DPTO 94 / DPTO 1303"),
    # Lo que no es una dirección con número queda tal cual
    ("la parcela número cuatro y derechos equivalentes a un 3,125% en los Bienes Comunes", 
     "la parcela número cuatro y derechos equivalentes a un 3,125% en los Bienes Comunes", ""),
    ("Parcela número cuarenta y nueve del Sector A", "Parcela número cuarenta y nueve del Sector A", ""),
    ("", "", ""),
    (None, "", ""),
]
for texto, d, t in CASOS:
    r = M5.dividir_direccion(texto)
    revisar(f"Dirección {texto!r:.70}", r == (d, t), str(r))

# Excel
tmp = Path(tempfile.mkdtemp())
M5.REPORTES_DIR = str(tmp)
base = {"rol": "1", "año": "2025", "corte": "C.A. de Santiago", "tribunal": "4° Juzgado Civil de Santiago",
        "demandante": "Banco", "demandado": "Pérez", "direccion": "Avenida Domingo Tocornal 049, departamento 31",
        "comuna": "Puente Alto", "fojas": "123", "observaciones": ""}
metricas = {"ediciones": ["2026-12-02"],
            "ya_informadas": [{"tribunal": "9° Juzgado Civil de Santiago", "rol": "2", "año": "2024",
                               "direccion": "Pasaje Kivi 491", "publicado": "1 de diciembre del 2026"}],
            "sin_rol": [{"tribunal": "1° Juzgado Civil de Santiago", "caratula": "X con Y",
                         "direccion": "calle Chiloé 1221, departamento 403", "comuna": "Santiago", "pagina": "B10", "motivo": "m"}],
            "apartadas": [{"tribunal": "3° Juzgado Civil de Santiago", "rol": "3", "año": "2023",
                           "direccion": "calle Moneda 812, oficina 901", "comuna": "Santiago", "motivo": "Oficina"}]}
causa = dict(base)
ruta = M5.generar_reporte([causa], metricas=metricas)
ws = openpyxl.load_workbook(ruta)["Remates"]
cab = [c.value for c in ws[1]]
revisar("Principal sin Fs. y con Tipo Inmu después de Dirección", cab == ["ROL", "Año", "Corte", "Tribunal", "Demandante",
        "Demandado", "Dirección", "Tipo Inmu", "Comuna", "Observaciones"], str(cab))
revisar("Corte y Tribunal sin cambios (los lee la tarea del PJUD)", ws.cell(row=2, column=3).value == "Santiago"
        and ws.cell(row=2, column=4).value == "4° Juzgado Civil de Santiago")
revisar("Fila con la dirección limpia y el Tipo Inmu", ws.cell(row=2, column=7).value == "Domingo Tocornal 049"
        and ws.cell(row=2, column=8).value == "DPTO 31")
revisar("El diccionario del robot no cambia (la memoria y la tasación usan sus datos)",
        causa["direccion"] == "Avenida Domingo Tocornal 049, departamento 31" and "dir_limpia" not in causa)
filas = {}
for row in ws.iter_rows(values_only=True):
    if row and row[0] in ("Tribunal",) and row[3] == "Dirección":
        filas.setdefault("enc", []).append(row[:7])
# Las tablas de abajo se corren de columna desde el 12 de Diciembre de 2026 (Corte y Tribunal angostos), así que se
# comparan los textos de cada fila en orden, sin las celdas vacías.
todo = [tuple(v for v in r if v not in (None, "")) for r in ws.iter_rows(values_only=True)]
revisar("Ya informadas con Tipo Inmu", ("Tribunal", "ROL", "Año", "Dirección", "Tipo Inmu", "Publicado en El Mercurio") in
        [t[:6] for t in todo] and any(t[:6] == ("9° Juzgado Civil de Santiago", "2", "2024", "Kivi 491", "Pasaje",
                                               "1 de diciembre del 2026") for t in todo))
revisar("Sin rol con Tipo Inmu", any(t[:7] == ("1° Juzgado Civil de Santiago", "X con Y", "Chiloé 1221", "DPTO 403", "Santiago",
                                               "B10", "m") for t in todo))
revisar("Tabla aparte con Tipo Inmu", any(t[:7] == ("3° Juzgado Civil de Santiago", "3", "2023", "Moneda 812", "Oficina 901",
                                                    "Santiago", "Oficina") for t in todo))

# Tope de la tasación
revisar("Tope de 40 tasaciones y 25 minutos", T.TIEMPO_MAX == 25 * 60 and "or 40)" in (RAIZ / "motor" / "tasacion.py").read_text(encoding="utf-8"))

print()
print("RESULTADO.", "TODO OK" if not fallas else f"{fallas} FALLAS")
sys.exit(1 if fallas else 0)
