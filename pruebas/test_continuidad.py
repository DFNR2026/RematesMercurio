"""Que un corte de Supabase o de Gmail a mitad de camino no deje al abogado sin sus causas (22 de Diciembre de 2026).

Antes, si algo fallaba después de guardar el historial y antes de mandar el correo, el intento siguiente veía las causas de
hoy como ya informadas y mandaba "Sin causas nuevas". Y si Gmail fallaba a las 7:05, el Excel quedaba guardado y nadie lo
mandaba. Todo con Supabase, Gmail y main.py de mentira. No usa internet ni cobra nada.
Uso python pruebas/test_continuidad.py desde la raíz del proyecto.
"""
import io
import os
import sys
import tempfile
import urllib.error
import zipfile
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from servidor import diario as D  # noqa: E402
from servidor import estado as ESTADO  # noqa: E402

ok = 0


def bien(condicion, detalle=""):
    global ok
    assert condicion, detalle
    ok += 1


# --- 1. servidor/estado.py. Reintentos ----------------------------------------------------------------------------
class Resp(io.BytesIO):
    status = 200


def supabase_que_falla(errores):
    """urlopen de mentira. Falla con cada error de la lista y después responde bien."""
    pedidos = []

    def abrir(req, timeout=0):
        pedidos.append(req)
        if len(pedidos) <= len(errores):
            e = errores[len(pedidos) - 1]
            raise urllib.error.HTTPError("u", e, "x", {}, io.BytesIO(b"x")) if isinstance(e, int) else e
        return Resp(b"contenido")
    ESTADO.urllib.request.urlopen = abrir
    return pedidos


os.environ.update(SUPABASE_URL="https://x", SUPABASE_KEY="x", CORREO_DIEGO="diego@x", CORREO_ABOGADO="abogado@x")
_urlopen = ESTADO.urllib.request.urlopen
ESTADO.time.sleep = lambda s: None
TMP = Path(tempfile.mkdtemp(prefix="continuidad_"))
p = supabase_que_falla([503, TimeoutError("lento")])
ESTADO.bajar("a", TMP / "a")
bien((TMP / "a").read_bytes() == b"contenido" and len(p) == 3, len(p))
p = supabase_que_falla([502])
ESTADO.subir(TMP / "a", "a")
bien(len(p) == 2 and p[1].data == b"contenido", len(p))
p = supabase_que_falla([404] * 3)
bien(ESTADO.existe("a") is False and len(p) == 1, "un 404 no se repite")
p = supabase_que_falla([503] * 3)
try:
    ESTADO.subir(TMP / "a", "a")
    raise AssertionError("tenía que fallar")
except RuntimeError as e:
    bien("respuesta 503" in str(e) and len(p) == 3, e)
ESTADO.urllib.request.urlopen = _urlopen


# --- 2. servidor/diario.py. El día completo con una falla a mitad de camino ---------------------------------------
class Supa:
    """Guarda en memoria. falla(ruta) decide qué subida se cae."""
    def __init__(self):
        self.hay, self.falla = {"estado/causas_ojv.xlsx": b"viejo;", "estado/ia_respuestas.zip": self._zip()}, lambda r: False

    @staticmethod
    def _zip():
        b = io.BytesIO()
        zipfile.ZipFile(b, "w").close()
        return b.getvalue()

    def existe(self, ruta):
        return ruta in self.hay

    def bajar(self, ruta, destino):
        Path(destino).write_bytes(self.hay[ruta])

    def subir(self, local, ruta, tipo=""):
        if self.falla(ruta):
            raise RuntimeError(f"Supabase no guardó {ruta} (respuesta 503)")
        self.hay[ruta] = Path(local).read_bytes()

    def subir_texto(self, texto, ruta):
        if self.falla(ruta):
            raise RuntimeError(f"Supabase no guardó {ruta} (respuesta 503)")
        self.hay[ruta] = texto.encode("utf-8")


HOY = "2026-12-22"
D.RAIZ, D.INFORMES, D.CARPETA_IA = TMP, TMP / "Informe final", TMP / "ia_respuestas"
D.TASACIONES, D.TAS_ANTES, D.TAS_RESUMEN = TMP / "t.csv", TMP / "ta.csv", TMP / "tr.json"
D.BUSQ, D.BUSQ_ANTES = TMP / "b.csv", TMP / "ba.csv"
D.INFORMES.mkdir()
D.FECHA, D.MODO, D.P = HOY, "real", ""
D.MARCA, D.MARCA_FINAL = f"enviados/{HOY}.txt", f"avisos/{HOY}_sin_informe.txt"
D.MARCA_6AM, D.MARCA_SIN_1616 = f"avisos/{HOY}_todavia_no.txt", f"avisos/{HOY}_sin_1616.txt"
D.CONTADOR = f"intentos/{HOY}.txt"
D.guardar_captura = lambda salida: None
correos, gmail_falla = [], [lambda para, asunto: False]


def enviar(para, asunto, cuerpo, adjuntos=None, html=None):
    if gmail_falla[0](para, asunto):
        raise OSError("Gmail caído")
    correos.append((tuple(para), asunto, [a.name for a in adjuntos or []]))


D.enviar = enviar


class Proc:
    returncode = 0

    def __init__(self, texto):
        self.stdout = texto


def main_de_mentira(*a, **k):
    """Como main.py. Si el historial ya trae las causas de hoy no hay causas nuevas ni Excel. Si no, las anota y hace el Excel."""
    h = TMP / "causas_ojv.xlsx"
    if b"hoy;" in h.read_bytes():
        return Proc("Causas nuevas 0. Avisos sin rol 0")
    h.write_bytes(h.read_bytes() + b"hoy;")
    (D.INFORMES / "Reporte 22 de diciembre del 2026.xlsx").write_bytes(b"excel")
    return Proc("Causas nuevas 7. Avisos sin rol 0")


D.subprocess.run = main_de_mentira


def intento(supa, hora, minuto=3, dia=22, forzado=False):
    """Un intento en una máquina nueva de GitHub, con lo que hace el programa si algo se cae."""
    for f in D.INFORMES.iterdir():
        f.unlink()
    D.E, D.AHORA, D.CORREO, D.EXTENDIDO = supa, datetime(2026, 12, dia, hora, minuto), "", False
    D.FORZADO, D.FINAL = forzado, forzado or hora >= 7
    os.environ["INTENTO_FINAL"] = "1" if forzado else ""
    correos.clear()
    try:
        return D.main()
    except Exception as e:
        D.al_fallar(f"{type(e).__name__} {e}")
        return "se cayó"


def una_vez(comienzo):
    n = []

    def falla(ruta):
        if ruta.startswith(comienzo) and not n:
            n.append(1)
            return True
        return False
    return falla


def con_excel():
    return [c for c in correos if c[2]]


# 2a. Día normal. Un correo con Excel, y el historial nuevo y su respaldo guardados.
s = Supa()
bien(intento(s, 5) == 0 and len(correos) == 1 and con_excel(), correos)
bien(s.hay["estado/causas_ojv.xlsx"] == b"viejo;hoy;" and s.hay[f"respaldos/causas_ojv_antes_{HOY}.xlsx"] == b"viejo;", s.hay)
bien(intento(s, 5, 23) == 0 and correos == [], "ya enviado, no hace nada")

# 2b. Falla una subida después del historial. El intento siguiente manda el Excel con las causas, y no "Sin causas nuevas".
for ruta in ("estado/ia_respuestas.zip", "informes/", "enviados/"):
    s = Supa()
    s.falla = una_vez(ruta)
    bien(intento(s, 5) == "se cayó" and correos == [], (ruta, correos))
    bien(intento(s, 5, 23) == 0 and len(con_excel()) == 1, (ruta, correos))
    bien(s.hay["estado/causas_ojv.xlsx"] == b"viejo;hoy;", (ruta, s.hay["estado/causas_ojv.xlsx"]))
    bien(s.hay[f"respaldos/causas_ojv_antes_{HOY}.xlsx"] == b"viejo;", (ruta, "el respaldo sigue siendo el de antes de hoy"))

# 2c. Una fecha pasada nunca parte del respaldo de ese día, porque se perderían las filas de los días siguientes.
s = Supa()
s.hay[f"respaldos/causas_ojv_antes_{HOY}.xlsx"] = b"viejo;"
s.hay["estado/causas_ojv.xlsx"] = b"viejo;hoy;manana;"
intento(s, 11, dia=24, forzado=True)
bien(s.hay["estado/causas_ojv.xlsx"] == b"viejo;hoy;manana;", s.hay["estado/causas_ojv.xlsx"])

# 2d. Gmail falla a las 7:05. A Diego le llega el aviso, al abogado no se le dice que no hay informe, y a las 8 sale el Excel.
s = Supa()
gmail_falla[0] = lambda para, asunto: "SIN PJUD" in asunto
bien(intento(s, 7, 5) == "se cayó" and [c[0] for c in correos] == [("diego@x",)], correos)
bien(D.MARCA_FINAL not in s.hay, "el día sigue abierto")
gmail_falla[0] = lambda para, asunto: False
bien(intento(s, 8, 0) == 0 and len(con_excel()) == 1 and "abogado@x" in correos[0][0], correos)
bien(intento(s, 9, 0) == 0 and correos == [], correos)

# 2e. Gmail sigue caído para el Excel a las 10. Ahí sí se le avisa al abogado.
s = Supa()
gmail_falla[0] = lambda para, asunto: "SIN PJUD" in asunto
for h in (7, 8, 9):
    intento(s, h)
    bien(all("abogado@x" not in c[0] for c in correos), correos)
intento(s, 10, 0)
bien(any("abogado@x" in c[0] and c[1].endswith("Hoy no hay informe") for c in correos), correos)
gmail_falla[0] = lambda para, asunto: False

# 2f. El Excel salió y solo falló guardar la marca a las 7:05. No sale ningún "Hoy no hay informe".
s = Supa()
veces = []
s.falla = lambda ruta: ruta.startswith("enviados/") and (veces.append(1) or len(veces) == 2)
bien(intento(s, 7, 5) == "se cayó" and len(correos) == 1 and con_excel(), correos)
bien(D.MARCA_FINAL not in s.hay, s.hay.keys())

# 2g. Si el día quedó cerrado sin informe, no se intenta más, como siempre.
s = Supa()
s.hay[D.MARCA_FINAL] = b"x"
bien(intento(s, 8, 0) == 0 and correos == [], correos)

print(f"test_continuidad {ok} OK")
