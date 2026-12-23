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


_main = [main_de_mentira]


def correr(entorno):
    p = _main[0]()
    return p.returncode, p.stdout


D.correr_main, D.vigilar_commits = correr, lambda: None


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

# --- 3. Segunda parte (23 de Diciembre de 2026) -------------------------------------------------------------------
class ProcC(Proc):
    def __init__(self, codigo, texto=""):
        self.returncode, self.stdout = codigo, texto


def main_que_da(codigo, excel=None, texto="Causas nuevas 7. Avisos sin rol 0"):
    def m(*a, **k):
        if excel:
            h = TMP / "causas_ojv.xlsx"
            h.write_bytes(h.read_bytes() + b"hoy;")
            (D.INFORMES / "Reporte 22 de diciembre del 2026 INCOMPLETO.xlsx").write_bytes(excel)
        return ProcC(codigo, texto)
    return m


INC = f"incompletos/{HOY}"
D.INCOMPLETO = INC

# 3a. Un informe incompleto a las 5 no se manda. Si el siguiente sale bien, llega completo y una sola vez.
s = Supa()
_main[0] = main_que_da(4, b"a medias")
bien(intento(s, 5) == 0 and correos == [] and D.MARCA not in s.hay, correos)
bien(s.hay["estado/causas_ojv.xlsx"] == b"viejo;" and s.hay[f"{INC}.xlsx"] == b"a medias", "el historial no se toca")
_main[0] = main_de_mentira
bien(intento(s, 5, 23) == 0 and len(con_excel()) == 1 and "incompleto" not in correos[0][1], correos)

# 3b. Incompleto toda la mañana. A las 6 se avisa que se sigue intentando y a las 7:05 se manda lo que haya.
s = Supa()
_main[0] = main_que_da(4, b"a medias")
intento(s, 5)
intento(s, 6)
bien(len(correos) == 1 and correos[0][1].endswith("Todavía no hay informe"), correos)
bien(intento(s, 7, 5) == 0 and len(con_excel()) == 1 and "Puede estar incompleto" in correos[0][1], correos)
bien(s.hay["estado/causas_ojv.xlsx"] == b"viejo;hoy;", "ahora sí se guarda el historial")

# 3c. Incompleto a las 5 y a las 7:05 el programa falla del todo, o no saca Excel. Se manda el que quedó guardado.
for ultimo in (main_que_da(3), main_que_da(4)):
    s = Supa()
    _main[0] = main_que_da(4, b"a medias")
    intento(s, 5)
    _main[0] = ultimo
    bien(intento(s, 7, 5) == 0 and len(con_excel()) == 1 and "Puede estar incompleto" in correos[0][1], correos)
    bien(s.hay["estado/causas_ojv.xlsx"] == b"viejo;hoy;", s.hay["estado/causas_ojv.xlsx"])

# 3d. La edición entera no aparece (código 2). A las 7:05 se avisa y se sigue a las 8, 9 y 10. A las 9 sale.
s = Supa()
_main[0] = main_que_da(2)
bien(intento(s, 7, 5) == 0 and len(correos) == 1 and "abogado@x" in correos[0][0] and D.MARCA_FINAL not in s.hay, correos)
intento(s, 8, 0)
bien(correos == [], correos)
_main[0] = main_de_mentira
bien(intento(s, 9, 0) == 0 and len(con_excel()) == 1, correos)

# 3e. Supabase caído toda la mañana. El abogado recibe el aviso a las 7 y a las 10, no en cada intento.
class SupaCaida(Supa):
    def existe(self, ruta):
        raise RuntimeError("Supabase caído")


s, al_abogado = SupaCaida(), 0
for h, m in ((5, 3), (6, 3), (7, 5), (8, 0), (9, 0), (10, 0)):
    intento(s, h, m)
    n = sum("abogado@x" in c[0] for c in correos)
    al_abogado += n
    bien(n == (1 if h in (7, 10) else 0), (h, correos))
bien(al_abogado == 2, al_abogado)

# 3f. main.py colgado se corta de verdad y queda como código 1 (con el correr_main real y un main.py de mentira).
import importlib  # noqa: E402
import subprocess as SP  # noqa: E402
real = importlib.util.spec_from_file_location("diario_real", RAIZ / "servidor/diario.py")
R = importlib.util.module_from_spec(real)
real.loader.exec_module(R)
os.chdir(TMP)
(TMP / "main.py").write_text("import subprocess,sys,time\nprint('empieza', flush=True)\nsubprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'])\ntime.sleep(60)\n")
R.LIMITE_MAIN = 2
import time as _t  # noqa: E402
t0 = _t.time()
if hasattr(os, "killpg"):                    # en Windows no se puede cortar también al hijo. El robot corre en Linux
    codigo, salida = R.correr_main(dict(os.environ))
    bien(codigo == 1 and "empieza" in salida and "se cortó" in salida and _t.time() - t0 < 20, (codigo, salida))
(TMP / "main.py").write_text("print('hola')\nraise SystemExit(4)\n")
R.LIMITE_MAIN = 30
bien(R.correr_main(dict(os.environ)) == (4, "hola\n"), "código y salida normales")
os.chdir(RAIZ)

# 3g. Aviso de los 45 días sin commits. Solo a Diego.
from datetime import date  # noqa: E402
R.enviar, R.AHORA = enviar, datetime(2027, 2, 6, 5, 3)
for dias, sale in ((0, 0), (44, 0), (45, 1), (46, 0), (50, 1), (56, 0), (57, 1), (58, 1), (61, 1)):
    R.dias_sin_commit = lambda dias=dias: (dias, date(2026, 12, 23))
    correos.clear()
    R.vigilar_commits()
    bien(len(correos) == sale and all(c[0] == ("diego@x",) for c in correos), (dias, correos))

# 3h. Tasaciones que pagó un ensayo. Se suman una sola vez a la memoria.
from motor import tasacion as T  # noqa: E402
fila = {"fecha": "2026-12-01", "hora": "20:15:00", "causa": "1-2020|x", "rol_avaluo": "1-1", "resultado": "tasada", "cobrada": "si"}
T.agregar_memoria(fila, TMP / "ens.csv")
s = Supa()
s.hay["pruebas/ensayo/estado/tasaciones.csv"] = (TMP / "ens.csv").read_bytes()
D.E = s
for _ in range(2):
    D.sumar_tasaciones_de_ensayo()
bien(len(T.leer_memoria(D.TASACIONES)) == 1, "una sola fila")

# 3i. inciti rechaza la cuenta. Un solo aviso a Diego.
D.TAS_RESUMEN.write_text('{"rechazo": 401}', encoding="utf-8")
correos.clear()
D.avisar_key_inciti()
D.avisar_key_inciti()
bien(len(correos) == 1 and correos[0][0] == ("diego@x",), correos)
D.TAS_RESUMEN.unlink()

print(f"test_continuidad {ok} OK")
