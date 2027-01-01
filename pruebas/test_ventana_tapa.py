"""Falla del 1 de Enero de 2027. Una ventana de cortesía del diario tapaba el botón "Iniciar Sesión" y el robot no llegaba a entrar.

La de cortesía se oculta por su nombre. Cualquier otra que tape un botón no lo detiene, lo aprieta directo y una sola vez.
Diario de mentira servido dentro del navegador. Usa Chromium, pero no usa internet, ni claves de verdad, ni cobra.
"""
import asyncio
import inspect
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from playwright.async_api import async_playwright  # noqa: E402
from motor import lector_mercurio as L  # noqa: E402

fallas = 0


def revisar(nombre, ok, detalle=""):
    global fallas
    if not ok:
        fallas += 1
        print("FALLA", nombre, detalle)


# La ventana aparece sola después de cargar, encima de todo, como en el diario
PORTADA = """<meta charset="utf-8">
<a id="openPram" href="#" onclick="document.querySelector('#form').style.display='block';return false"><span>Iniciar Sesión</span></a>
<div id="form" style="display:none"><input id="txtUsername"><input id="txtPassword" type="password">
<button id="gopram" onclick="location.href='/adentro'">Entrar</button></div>
<script>setTimeout(() => document.body.insertAdjacentHTML('beforeend',
 '<div class="modal-backdrop" style="position:fixed;inset:0;z-index:8"></div>' +
 '<div id="VENTANA" style="display:block;position:fixed;inset:0;z-index:9">Aviso</div>'), DEMORA)</script>"""
ADENTRO = '<meta charset="utf-8"><a id="openPram"><span>Mi cuenta</span></a>'


async def entrar(pw, ventana, demora, espera, ocultar=True):
    """Devuelve (resultado del login, si la ventana tapa el botón, cuántas veces se envió la clave)."""
    navegador = await pw.chromium.launch()
    ctx = await navegador.new_context()
    envios = []

    async def servir(ruta):
        adentro = ruta.request.url.endswith("/adentro")
        if adentro:
            envios.append(1)
        await ruta.fulfill(content_type="text/html; charset=utf-8",
                           body=ADENTRO if adentro else PORTADA.replace("DEMORA", str(demora)).replace("VENTANA", ventana))

    await ctx.route("**/*", servir)
    if ocultar:
        await ctx.add_init_script(L._SIN_VENTANA)
    page = await ctx.new_page()
    await page.goto("http://diario.falso/")
    await page.wait_for_timeout(espera)
    try:
        await page.locator("#openPram > span").click(trial=True, timeout=1000)
        tapado = False
    except L.PlaywrightTimeout:
        tapado = True
    try:
        await L._login(page)
        r = "entró"
    except Exception as e:
        r = str(e).splitlines()[0]
    await navegador.close()
    return r, tapado, len(envios)


async def main():
    L.avance = lambda m: None
    L.config.MERCURIO_USER, L.config.MERCURIO_PASS = "u", "p"
    async with async_playwright() as pw:
        for nombre, args, esperado in (
                ("La de cortesía, oculta", ("modal_freeEdition", 100, 400), ("entró", False, 1)),
                ("La de cortesía, oculta aunque aparezca tarde", ("modal_freeEdition", 1500, 0), ("entró", False, 1)),
                ("La de cortesía, si cambia el modo de ocultarla", ("modal_freeEdition", 100, 400, False), ("entró", True, 1)),
                ("Otra ventana cualquiera", ("modal_sorpresa", 100, 400), ("entró", True, 1)),
                ("Otra ventana que aparece a mitad del login", ("modal_sorpresa", 600, 0), ("entró", False, 1))):
            r = await entrar(pw, *args)
            revisar(nombre, r == esperado, r)


asyncio.run(main())
codigo = inspect.getsource(L.leer_edicion)
revisar("El lector la oculta antes de abrir el diario",
        "add_init_script(_SIN_VENTANA)" in codigo and codigo.index("add_init_script") < codigo.index("await _abrir("))
for f in (L._login, L._activar_hd):
    revisar(f"{f.__name__} aprieta todo con _apretar", ".click(" not in inspect.getsource(f) and "_apretar(" in inspect.getsource(f))
print("Ventana encima. " + ("BIEN" if not fallas else f"{fallas} FALLAS"))
sys.exit(1 if fallas else 0)
