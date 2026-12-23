"""Sección 1616 que no aparece a las 7 (17 de Diciembre de 2026, decisión de Diego).

Ese día El Mercurio subió tarde las páginas de clasificados. El robot leyó todo lo que había, no encontró la
cornisa 1616 y le avisó al abogado que "no logró entrar al diario", lo que no era cierto.
Ahora main.py sale con código 5 y diario.py avisa a las 7 que se presume que la sección no está publicada y
sigue a las 8, 9 y 10. Todo con Supabase, Gmail, el diario y main.py de mentira. No usa internet ni cobra nada.
"""
import io
import os
import sys
import zipfile
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
ok = 0

# --- 1. modulo1_mercurio. Cuándo una edición cuenta como "sin sección" ------------------------------------------
import modulo1_mercurio as M  # noqa: E402

def lectura(informe):
    M._leer = lambda f, u: informe
    M.extraer_mercurio("2026-12-17", dry_run=True)
    return M.obtener_metricas()

m = lectura({"rollos": [], "paginas_leidas": 21, "alarmas": ["Ninguna página de la edición trae la cornisa 1616"]})
assert m["ediciones"] == [] and len(m["sin_seccion"]) == 1, m
ok += 1
# Si alguna página no se pudo leer, la sección podría estar ahí. No cuenta como sin sección (sigue siendo código 3).
m = lectura({"rollos": [], "paginas_leidas": 20, "alarmas": ["No se pudo leer B11 (X). timeout",
                                                             "Ninguna página de la edición trae la cornisa 1616"]})
assert m["ediciones"] == [] and m["sin_seccion"] == [], m
ok += 1
# Sin páginas leídas es edición no disponible (código 2), tampoco cuenta.
try:
    lectura({"rollos": [], "paginas_leidas": 0, "alarmas": []})
    raise AssertionError("debía levantar EdicionNoDisponible")
except M.EdicionNoDisponible:
    pass
ok += 1

# --- 2. servidor/diario.py. Avisos e intentos -------------------------------------------------------------------
from servidor import diario as D  # noqa: E402


class Supa:
    def __init__(self, hay=()):
        self.hay = dict.fromkeys(hay, "x")

    def existe(self, ruta):
        return ruta in self.hay

    def subir_texto(self, texto, ruta):
        self.hay[ruta] = texto

    def subir(self, *a, **k):
        pass

    def bajar(self, ruta, destino):
        destino = Path(destino)
        if destino.suffix == ".zip":
            buf = io.BytesIO()
            zipfile.ZipFile(buf, "w").close()
            destino.write_bytes(buf.getvalue())
        else:
            destino.write_text(str(self.hay.get(ruta, "0")), encoding="utf-8")


class Proc:
    def __init__(self, codigo):
        self.returncode, self.stdout = codigo, f"salida de prueba, código {codigo}\n"


correos = []
D.enviar = lambda para, asunto, cuerpo, adjuntos=None, html=None: correos.append((tuple(para), asunto, cuerpo))
D.para_todos = lambda: ["abogado@x", "diego@x"]
os.environ["CORREO_DIEGO"] = "diego@x"
for nombre in ("bajar_historial", "bajar_busquedas", "guardar_captura", "subir_tasaciones", "subir_busquedas"):
    setattr(D, nombre, lambda *a, **k: None)
D.bajar_tasaciones = lambda: True
D.shutil.copy2 = lambda *a, **k: None
D.FECHA, D.MODO, D.P = "2026-12-17", "real", ""
# Todo lo que diario.py escribe en el disco va a una carpeta temporal, no a la raíz del proyecto.
import tempfile  # noqa: E402
TMP = Path(tempfile.mkdtemp(prefix="sin1616_"))
D.RAIZ, D.INFORMES, D.CARPETA_IA = TMP, TMP / "Informe final", TMP / "ia_respuestas"
D.INFORMES.mkdir()
(TMP / "causas_ojv.xlsx").write_bytes(b"historial")
(TMP / "_causas_antes.xlsx").write_bytes(b"historial")
D.guardar_memoria = lambda *a, **k: None
D.MARCA, D.MARCA_6AM = "enviados/2026-12-17.txt", "avisos/2026-12-17_todavia_no.txt"
D.MARCA_FINAL, D.MARCA_SIN_1616 = "avisos/2026-12-17_sin_informe.txt", "avisos/2026-12-17_sin_1616.txt"
D.CONTADOR = "intentos/2026-12-17.txt"


def intento(hora, codigo, supa, forzado=False):
    """Una corrida automática (o a mano) a la hora dada, con main.py devolviendo el código dado."""
    D.E = supa
    D.AHORA = datetime(2026, 12, 17, *hora)
    D.FORZADO = forzado
    D.FINAL = forzado or D.AHORA.hour >= 7
    if forzado:
        os.environ["INTENTO_FINAL"] = "1"
    else:
        os.environ.pop("INTENTO_FINAL", None)
    D.correr_main = lambda entorno: (codigo, Proc(codigo).stdout)
    correos.clear()
    return D.main()


# 2a. El caso del 17 de Diciembre. Código 5 a las 6 avisa "todavía", a las 7:05 avisa que se sigue a las 8, 9 y 10.
s = Supa()
intento((6, 3), 5, s)
assert len(correos) == 1 and correos[0][1].endswith("Todavía no hay informe"), correos
assert "sección 1616" in correos[0][2] and "a las 8, a las 9 y por última vez a las 10" in correos[0][2], correos[0][2]
ok += 1
intento((7, 5), 5, s)
assert len(correos) == 1, correos
para, asunto, cuerpo = correos[0]
assert para == ("abogado@x", "diego@x") and asunto.endswith("Todavía no aparecen los remates"), correos
assert "No se ha encontrado la sección 1616 en ninguna parte de El Mercurio del jueves 17 de diciembre del 2026" in cuerpo
assert "Se presume que todavía no se ha publicado" in cuerpo
assert "Se seguirá intentando a las 8, a las 9 y el último intento será a las 10 de la mañana" in cuerpo
assert "no logró entrar al diario" not in cuerpo
assert D.MARCA_SIN_1616 in s.hay and D.MARCA_FINAL not in s.hay
ok += 1
# 8 y 9 siguen fallando. Sin correos.
intento((8, 0), 5, s)
intento((9, 0), 5, s)
assert correos == [] and D.MARCA_FINAL not in s.hay
ok += 1
# 10, último intento. Avisa que no se intenta más, con "entre las 5 y las 10".
intento((10, 0), 5, s)
asuntos = [c[1] for c in correos]
assert any(a.endswith("Hoy no hay informe") for a in asuntos) and any("Código 5" in a for a in asuntos), asuntos
cuerpo = [c[2] for c in correos if c[1].endswith("Hoy no hay informe")][0]
assert "entre las 5 y las 10 de la mañana" in cuerpo and "siguió sin aparecer" in cuerpo, cuerpo
assert "no logró entrar al diario" not in cuerpo
assert D.MARCA_FINAL in s.hay
ok += 1
# Un intento de respaldo a las 10:03 ya no hace nada.
intento((10, 3), 5, s)
assert correos == []
ok += 1

# 2b. La sección aparece a las 9. Sale el Excel normal (código 0 sin Excel = correo sin causas, basta para la prueba).
s = Supa()
intento((7, 5), 5, s)
intento((8, 0), 5, s)
assert correos == []
intento((9, 0), 0, s)
assert len(correos) == 1 and correos[0][1].endswith("Sin causas nuevas"), correos
assert s.hay.get(D.MARCA) == "enviado sin causas nuevas"
intento((10, 0), 5, s)                      # el de las 10 ve la marca de enviado y no hace nada
assert correos == []
ok += 1

# 2c. Día normal con falla de lectura (código 3) a las 7:05. Igual que antes, sin intentos extra.
s = Supa()
intento((7, 5), 3, s)
cuerpo = [c[2] for c in correos if c[1].endswith("Hoy no hay informe")][0]
assert "entre las 5 y las 7:05 de la mañana" in cuerpo and "no logró entrar al diario" in cuerpo
assert D.MARCA_FINAL in s.hay and D.MARCA_SIN_1616 not in s.hay
intento((8, 0), 3, s)
assert correos == []
ok += 1

# 2d. Día normal que salió bien a las 5. Los intentos de las 8, 9 y 10 no hacen nada.
s = Supa()
intento((5, 3), 0, s)
for h in (8, 9, 10):
    intento((h, 0), 0, s)
    assert correos == []
ok += 1

# 2e. Ya en la extensión, a las 8 falla por otra cosa (código 3). No avisa a las 8, y a las 10 avisa con "entre las 5 y las 10".
s = Supa()
intento((7, 5), 5, s)
intento((8, 0), 3, s)
assert correos == []
intento((10, 0), 3, s)
cuerpo = [c[2] for c in correos if c[1].endswith("Hoy no hay informe")][0]
assert "entre las 5 y las 10 de la mañana" in cuerpo
ok += 1

# 2f. Corrida a mano con código 5. Es último intento, no extiende, avisa como falla final.
s = Supa()
intento((11, 10), 5, s, forzado=True)
assert any(c[1].endswith("Hoy no hay informe") for c in correos) and D.MARCA_SIN_1616 not in s.hay
ok += 1

# 2g. El intento de las 7:05 nunca corrió y no hay marcas. El de las 8 trabaja como último intento, como antes.
s = Supa()
intento((8, 0), 3, s)
assert any(c[1].endswith("Hoy no hay informe") for c in correos) and D.MARCA_FINAL in s.hay
ok += 1

print(f"test_sin_1616 {ok} OK")
