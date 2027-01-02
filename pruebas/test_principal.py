"""La tabla principal como datos para Agendar_Remates (1 de Enero de 2027). No usa internet ni cobra."""
import csv
import io
import os
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ.setdefault("SUPABASE_URL", "https://ejemplo")
os.environ.setdefault("SUPABASE_KEY", "x")
os.environ.setdefault("CORREO_DIEGO", "diego@ejemplo")
from motor import principal as M  # noqa: E402
from servidor import diario as D  # noqa: E402

fallas = 0


def revisar(nombre, bien, detalle=""):
    global fallas
    if not bien:
        fallas += 1
        print("FALLA", nombre, detalle)


leer = lambda t: list(csv.DictReader(io.StringIO(t)))  # noqa: E731
A = {"rol": "1", "año": "2025", "tribunal": "5º Juzgado Civil de Santiago", "direccion": "calle Uno 1, depto 2", "comuna": "Maipú", "ediciones": ["2027-01-03", "2027-01-04"],
     "demandado": "NOMBRE SECRETO", "demandante": "BANCO SECRETO", "tas_rol": "12-3", "tas_uf": 2000.5, "tas_clp": 83000000.0}
B = {"rol": "2", "año": "2025", "tribunal": "6º Juzgado Civil de Santiago", "tas_uf": "Tasación no encontrada", "tas_clp": None, "ediciones": ["2027-01-04"]}
with tempfile.TemporaryDirectory() as tmp:
    hoy = Path(tmp) / "hoy.csv"
    M.anotar([A, B], hoy)
    t = hoy.read_text(encoding="utf-8")
    f = leer(t)
    revisar("una fila por causa con su edición más nueva", [(x["edicion"], x["causa"]) for x in f] == [("2027-01-04", "1-2025|5º Juzgado Civil de Santiago"), ("2027-01-04", "2-2025|6º Juzgado Civil de Santiago")], f)
    revisar("valor entero y motivo en palabras", f[0]["valor_clp"] == "83000000" and f[1]["valor_clp"] == "" and f[1]["texto"] == "Tasación no encontrada", f)
    revisar("sin nombres de personas ni del banco", "SECRETO" not in t)
    revisar("sumar lo mismo dos veces no repite", M.sumar(M.sumar("", t), t) == M.sumar("", t))
    M.anotar([dict(A, tas_clp=None, tas_uf="falla", tas_rol=None)], hoy)
    g = leer(M.sumar(t, hoy.read_text(encoding="utf-8")))
    revisar("un intento sin tasación no borra la que ya estaba", len(g) == 2 and g[0]["valor_clp"] == "83000000" and g[0]["rol_avaluo"] == "12-3", g)

    nube, subidas, log = {}, [], []
    D.E.existe = lambda r: r in nube
    D.E.bajar = lambda r, l: Path(l).write_bytes(nube[r])
    D.E.subir = lambda l, r, tipo="": (subidas.append(r), nube.__setitem__(r, Path(l).read_bytes()))
    D.log = log.append
    D.PRINCIPAL = Path(tmp) / "no_existe.csv"
    D.subir_principal()
    revisar("sin tabla de hoy no sube nada", subidas == [])
    D.PRINCIPAL = hoy
    M.anotar([A], hoy); D.subir_principal()
    M.anotar([B], hoy); D.subir_principal(); D.subir_principal()
    destino = f"{D.P}estado/principal.csv"
    revisar("suma a lo guardado y no sube si no cambió", subidas == [destino] * 2 and len(leer(nube[destino].decode("utf-8"))) == 2, subidas)
    D.E.existe = lambda r: (_ for _ in ()).throw(RuntimeError("caída"))
    D.subir_principal()
    revisar("si Supabase falla la corrida sigue y queda en el registro", "La corrida sigue" in log[-1], log)
revisar("no deja archivos sueltos", not (RAIZ / "_principal_suma.csv").exists())
main = (RAIZ / "main.py").read_text(encoding="utf-8")
revisar("main.py la anota después de tasar y antes del Excel", main.index("tasar_causas(causas, metricas)") < main.index("anotar(causas)") < main.index("ruta = generar_reporte("))
print("test_principal", "BIEN" if not fallas else f"{fallas} FALLA(S)")
sys.exit(1 if fallas else 0)
