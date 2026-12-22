"""Tanda 9 de mejora de la lectura (kaizen de Diciembre de 2026), dirección. Taller (D13), unidad impresa en otra parte del
aviso (D14), punto y coma de miles en el número de la calle (D15), letra con guion antes de un número en palabras (D16),
pasaje cuyo nombre es un número (D17) y dos remates numerados con el mismo mínimo (M2). Avisos reales del 2 al 21 de Diciembre
con sus lecturas de Haiku, en datos_tanda9. Sin internet y sin IA. Uso python pruebas/test_tanda9.py desde la raíz."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from motor import direccion as DR
from motor.extraccion import minimo_y_costas
from motor.numeros_texto import palabras_a_cifras

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    if not condicion:
        fallas += 1
    print(("OK    " if condicion else "FALLA ") + nombre, detalle if not condicion else "")


CASOS = json.loads((Path(__file__).resolve().parent / "datos_tanda9" / "avisos_diciembre.json").read_text(encoding="utf-8"))


def n_de(texto):
    m = minimo_y_costas(texto)["minimo"]
    return len(m["lista"]) if m.get("lista") else 1


def leer(caso, k=0):
    c = CASOS[caso][k]
    return DR.resolver(c["lecturas"], c["texto"], n_de(c["texto"]))


# --- Avisos reales que quedaron en rojo en Diciembre ---------------------------------------------------------------
for caso, k, esperado in [
        ("17442-2023", 0, ["calle Coquimbo 718, taller n° 5"]),
        ("17442-2023", 1, ["calle Coquimbo 718, taller N° 5"]),
        ("26166-2018", 0, ["Pasaje cincuenta y seis, lote 8, manzana 42"]),
        ("26166-2018", 1, ["Pasaje cincuenta y seis, lote 8, manzana 42"]),
        ("9860-2024", 0, ["calle Los Peumos 19761"]),
        ("1297-2023", 0, ["Quinta Avenida 1437, departamento 5755-133", "Quinta Avenida 1437, departamento 1403"]),
        ("22524-2024", 0, ["calle Unión 0790, casa A13"]),
        ("15214-2024", 0, ["Calle Parque Sur 12901, casa F 12"]),
        ("1379-2025", 0, ["calle Salas 8973, departamento B-405"])]:
    r = leer(caso, k)
    revisar(f"{caso} ({k + 1}) queda en verde", r["color"] == "verde" and [i["direccion"] for i in r["inmuebles"]] == esperado,
            f"{r['color']} {[i['direccion'] for i in r['inmuebles']]} {r['motivos']}")

# --- Los que deben seguir en rojo --------------------------------------------------------------------------------------
for caso in ("13255-2025", "8218-2025", "13253-2025"):
    revisar(f"{caso} sigue en rojo", leer(caso)["color"] == "rojo")


def x(**k):
    b = {"tipo": "calle", "calle": None, "numero": None, "unidad": None, "comuna": None, "frase_direccion": None,
         "frase_unidad": None, "frase_comuna": None}
    return {**b, **k}


def color(a, b, texto, n=1):
    r = DR.resolver([{"inmuebles": [a]}, {"inmuebles": [b]}], texto, n)
    return r["color"], [i["direccion"] for i in r["inmuebles"]]


# --- D14. La unidad inventada sigue en rojo ------------------------------------------------------------------------------
t = "la Unidad A13 del sector A, calle Unión N° 0790, comuna de Macul"
a = x(calle="calle Unión", numero="0790", unidad="casa A13", frase_direccion="calle Unión N° 0790", frase_unidad="Unidad A13 del sector A")
revisar("D14 una casa que el aviso no nombra sigue en rojo", color(a, a, t)[0] == "rojo")
t2 = t + ", casa A130 del plano"
revisar("D14 casa A130 no comprueba casa A13", color(a, a, t2)[0] == "rojo")

# --- D15. Miles --------------------------------------------------------------------------------------------------------
t = "propiedad ubicada en calle Los Peumos N° 19.761, comuna de Pudahuel"
a, b = (x(calle="calle Los Peumos", numero=n, frase_direccion="calle Los Peumos N° 19.761") for n in ("19.761", "19761"))
revisar("D15 19.761 y 19761 son el mismo número", color(a, b, t) == ("verde", ["calle Los Peumos 19761"]), str(color(a, b, t)))
c = x(calle="calle Los Peumos", numero="1976", frase_direccion="calle Los Peumos N° 19.761")
revisar("D15 un número distinto sigue en rojo", color(c, c, t)[0] == "rojo")
t = "con acceso principal por calle Nataniel Cox número 1,302, comuna de Santiago"
a = x(calle="calle Nataniel Cox", numero="1302", frase_direccion="calle Nataniel Cox número 1,302")
revisar("D15 coma de miles", color(a, a, t) == ("verde", ["calle Nataniel Cox 1302"]), str(color(a, a, t)))
t = "calle Sotomayor N° 575 y N° 577, comuna de Macul"
a = x(calle="calle Sotomayor", numero="575 y 577", frase_direccion="calle Sotomayor N° 575 y N° 577")
revisar("D15 dos números siguen siendo dos", color(a, a, t) == ("verde", ["calle Sotomayor 575 y 577"]))

# --- D16. Letra y número en palabras -----------------------------------------------------------------------------------
for e, s in [("departamento número B-cuatrocientos cinco", "departamento número B-405"), ("casa cuatro-A", "casa 4-A"),
             ("departamento B-405", "departamento B-405"), ("Nor-dos", "Nor-dos"), ("calle O-higgins", "calle O-higgins")]:
    revisar(f"D16 {e}", palabras_a_cifras(e) == s, str(palabras_a_cifras(e)))

# --- D17. Pasaje con nombre de número ------------------------------------------------------------------------------------
t = "propiedad ubicada en Pasaje Uno Norte, lote número ocho, comuna de Lo Espejo"
a = x(calle="Pasaje", frase_direccion="Pasaje Uno Norte, lote número ocho")
revisar("D17 no corta 'Pasaje Uno Norte' en 'Pasaje Uno'", color(a, a, t)[0] == "rojo")
t = "propiedad ubicada en Pasaje Los Olmos número, comuna de Lo Espejo"
a = x(calle="Pasaje Los Olmos", frase_direccion="Pasaje Los Olmos número")
revisar("D17 si falta el número de la calle sigue en rojo", color(a, a, t)[0] == "rojo")
t = "propiedad ubicada en Pasaje Los Olmos número 20, lote número ocho, comuna de Lo Espejo"
a = x(calle="Pasaje Los Olmos", frase_direccion="Pasaje Los Olmos número 20, lote número ocho")
revisar("D17 si la IA omite el número impreso sigue en rojo", color(a, a, t)[0] == "rojo")
a = x(calle="Pasaje", frase_direccion="Pasaje, comuna de Lo Espejo")
revisar("D17 solo 'Pasaje' nunca es una dirección", color(a, a, "ubicada en Pasaje, comuna de Lo Espejo")[0] == "rojo")

# --- M2. Remates numerados con el mismo mínimo -----------------------------------------------------------------------------
revisar("M2 dos remates en 1297-2023", n_de(CASOS["1297-2023"][0]["texto"]) == 2)
revisar("M2 el mínimo repetido sin lista sigue siendo uno", n_de("El departamento 5. Mínimo 2.172 UF. Se reitera, mínimo 2.172 UF.") == 1)
revisar("M2 una lista de condiciones no cuenta", n_de("1.- La casa de calle Uno 5. Mínimo $ 50.000.000. 2.- Los postores deben. 3.- El mínimo es $ 50.000.000.") == 1)
revisar("M2 una lista que empieza en 2 no cuenta", n_de("2.- La casa. Mínimo $ 50.000.000. 3.- La casa. Mínimo $ 50.000.000.") == 1)

# --- D13. Un taller no se busca ni se tasa ------------------------------------------------------------------------------
import tempfile
from datetime import date
from motor import tasacion as T


class SinUso:
    busquedas = 0

    def buscar(self, *a):
        self.busquedas += 1
        return 200, [{"rol": "1-5", "address": "COQUIMBO 718 DP 5", "useType": "HABITACIONAL", "util": 40, "total": 0, "comunaCode": "13101"}]

    def tasar(self, cuerpo):
        raise AssertionError("no se debe tasar")


tmp = Path(tempfile.mkdtemp())
api = SinUso()
c = {"rol": "17442", "año": "2023", "tribunal": "27° Juzgado Civil de Santiago", "observaciones": "", "n_propiedades": 1, "_textos": [],
     "_tasar": [{"direccion": "calle Coquimbo 718, taller n° 5", "calle": "calle Coquimbo", "comuna": "Santiago", "dir_ok": True, "tipo": "calle"}]}
T.tasar_causas([c], api=api, hoy=date(2026, 12, 22), archivo=tmp / "t.csv", resumen=tmp / "r.json")
revisar("D13 un taller queda como 'No es casa ni departamento', sin buscar", c["tas_uf"] == T.T_NO_HAB and api.busquedas == 0, str(c.get("tas_uf")))

print()
print("TODO OK" if not fallas else f"{fallas} FALLAS")
sys.exit(1 if fallas else 0)
