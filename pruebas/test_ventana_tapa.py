"""Falla del 1 de Enero de 2027. Una ventana de cortesía del diario tapaba el botón "Iniciar Sesión" y el robot no llegaba a entrar.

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
 '<div id="modal_freeEdition" style="display:block;position:fixed;inset:0;z-index:9">Cortesía</div>'), DEMORA)</script>"""
ADENTRO = '<meta charset="utf-8"><a id="openPram"><span>Mi cuenta</span></a>'


async def entrar(pw, ocultar, demora):
    navegador = await pw.chromium.launch()
    ctx = await navegador.new_context()

    async def servir(ruta):
        cuerpo = ADENTRO if ruta.request.url.endswith("/adentro") else PORTADA.replace("DEMORA", str(demora))
        await ruta.fulfill(content_type="text/html; charset=utf-8", body=cuerpo)

    await ctx.route("**/*", servir)
    if ocultar:
        await ctx.add_init_script(L._SIN_VENTANA)
    page = await ctx.new_page()
    page.set_default_timeout(3000)
    await page.goto("http://diario.falso/")
    await page.wait_for_timeout(demora + 300)
    try:
        await L._login(page)
        return "entró"
    except Exception as e:
        return str(e).splitlines()[0]
    finally:
        await navegador.close()


async def main():
    L.avance = lambda m: None
    L.config.MERCURIO_USER, L.config.MERCURIO_PASS = "u", "p"
    async with async_playwright() as pw:
        r = await entrar(pw, False, 100)
        revisar("Sin ocultar la ventana, el clic falla como ese día", r.startswith("Locator.click: Timeout"), r)
        for demora in (100, 1500):
            r = await entrar(pw, True, demora)
            revisar(f"Con la ventana oculta se entra (aparece a los {demora} ms)", r == "entró", r)


asyncio.run(main())
codigo = inspect.getsource(L.leer_edicion)
revisar("El lector la oculta antes de abrir el diario",
        "add_init_script(_SIN_VENTANA)" in codigo and codigo.index("add_init_script") < codigo.index("await _abrir("))
print("Ventana encima. " + ("BIEN" if not fallas else f"{fallas} FALLAS"))
sys.exit(1 if fallas else 0)
