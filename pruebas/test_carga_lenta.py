"""Falla del 31 de Diciembre de 2026. El robot entraba a la cuenta del diario y se rendía esperando una pieza de otro sitio (foto, publicidad).

Página de mentira. Cualquier espera de la carga completa se agota, como en esa falla. No usa internet, ni navegador, ni claves.
"""
import asyncio
import os
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor import lector_mercurio as L  # noqa: E402

fallas = 0


def revisar(nombre, ok, detalle=""):
    global fallas
    if not ok:
        fallas += 1
        print("FALLA", nombre, detalle)


class Navega:
    def __init__(self, pagina, hasta):
        self.p, self.hasta = pagina, hasta

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        self.p._exigir(self.hasta)


class Pieza:
    def __init__(self, pagina, sel):
        self.p, self.sel = pagina, sel

    async def click(self, **k):
        if self.sel == "#gopram":
            self.p.demora = self.p.nombre_demora
            self.p.entro = self.p.clave_buena

    async def fill(self, v):
        pass

    async def is_visible(self, **k):
        if self.p.demora:
            self.p.demora -= 1
            return True
        return not self.p.entro

    async def inner_text(self):
        return "Iniciar sesión"


class Pagina:
    """Responde, pero nunca termina de cargar. Con texto=False ni siquiera llega el texto."""
    keyboard = type("T", (), {"press": staticmethod(lambda k: asyncio.sleep(0))})()

    def __init__(self, clave_buena=True, texto=True, nombre_demora=0):
        self.clave_buena, self.texto, self.nombre_demora = clave_buena, texto, nombre_demora
        self.entro, self.demora, self.esperas = False, 0, []

    def _exigir(self, hasta):
        self.esperas.append(hasta)
        if hasta == "commit" or hasta == "domcontentloaded" and self.texto:
            return
        raise L.PlaywrightTimeout("Timeout 28869ms exceeded.")

    def locator(self, sel):
        return Pieza(self, sel)

    def expect_navigation(self, timeout=None, wait_until="load"):
        return Navega(self, wait_until)

    async def wait_for_load_state(self, estado="load", timeout=None):
        self._exigir(estado)

    async def goto(self, url, wait_until="load", timeout=None):
        self._exigir(wait_until)

    async def wait_for_timeout(self, ms):
        pass


def login(**k):
    p = Pagina(**k)
    try:
        asyncio.run(L._login(p))
        return "entró"
    except Exception as e:
        return str(e)


L.avance = lambda m: None
L.config.MERCURIO_USER, L.config.MERCURIO_PASS = "u", "p"
revisar("Una pieza que no llega no bota el login", login() == "entró", login())
revisar("Aunque frene también el texto", login(texto=False) == "entró", login(texto=False))
revisar("El nombre de la cuenta demora unos segundos", login(nombre_demora=4) == "entró", login(nombre_demora=4))
revisar("Una clave mala se sigue avisando", login(clave_buena=False).startswith("Login fallido"), login(clave_buena=False))
p = Pagina(texto=False)
try:
    asyncio.run(L._abrir(p, "https://ejemplo"))
    ok = True
except Exception:
    ok = False
revisar("Abrir una página tampoco exige la carga completa", ok and p.esperas[0] == "commit", p.esperas)

# En el resto del lector nada espera la carga completa
codigo = "\n".join(re.sub(r"(?<!:)//.*|#.*", "", x) for x in Path(L.__file__).read_text(encoding="utf-8").splitlines())
revisar("Las páginas no esperan el onload", "onload" not in codigo)
for m in re.finditer(r"(?:\.goto|\.expect_navigation)\([^\n]*", codigo):
    revisar("Cada apertura dice hasta dónde espera", 'wait_until="commit"' in m.group(0), m.group(0))

print("Carga lenta. " + ("BIEN" if not fallas else f"{fallas} FALLAS"))
sys.exit(1 if fallas else 0)
