"""Tanda 17 (31 de Diciembre de 2026). Una dirección bien leída se botaba porque las dos lecturas usaban otra palabra para la unidad.

11737-2024. El aviso imprime "N° 1617 del 16 piso" sin decir departamento. Una lectura dio "departamento 1617" y la otra "N° 1617 del
16 piso". Las respuestas son las que guardó el robot el 30 de Diciembre. No usa internet ni cobra nada.
"""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor import tasacion as T  # noqa: E402
from motor.direccion import resolver  # noqa: E402

fallas = 0


def revisar(nombre, ok, detalle=""):
    global fallas
    if not ok:
        fallas += 1
        print("FALLA", nombre, detalle)


def par(texto, calle, numero, comuna, fd, u1, u2, f1, f2=None):
    lec = [{"inmuebles": [{"tipo": "calle", "calle": calle, "numero": numero, "unidad": u, "comuna": comuna, "frase_direccion": fd,
                           "frase_unidad": f, "frase_comuna": f"comuna de {comuna}"}]} for u, f in ((u1, f1), (u2, f2 or f1))]
    salidas = []
    for l in (lec, lec[::-1]):          # el orden de las lecturas no puede cambiar el resultado
        r = resolver(l, texto, 1)
        salidas.append(r["inmuebles"][0]["direccion"] if r["color"] == "verde" else "ROJO")
    revisar("El orden de las lecturas no importa", salidas[0] == salidas[1], salidas)
    return salidas[0]


CEPEDA = ("2° JUZGADO CIVIL DE SANTIAGO, remátese el 20 de enero de 2027, el inmueble ubicado en N° 1617 del 16 piso, del Edificio Independencia Park, "
          "con acceso por calle Leonor Cepeda N° 952, comuna de Independencia, Región Metropolitana, inscrito a fojas 4361 número 6208")
A = (CEPEDA, "calle Leonor Cepeda", "952", "Independencia", "con acceso por calle Leonor Cepeda N° 952")
F = "ubicado en N° 1617 del 16 piso, del Edificio Independencia Park"
d = par(*A, "departamento 1617", "N° 1617 del 16 piso", F)
revisar("11737-2024", d == "calle Leonor Cepeda 952, N° 1617", d)
p = T.partes_direccion({"dir_base": d, "calle": "calle Leonor Cepeda"})
revisar("La tasación busca la unidad 1617", p and p["numero"] == "952" and T.unidad_aviso(p) == ["1617"], p)
for a, b in (("departamento 1617", "N° 1618"), ("N° 1617", "N° 1618"), ("unidad 1617 A", "unidad 1617 B"), ("departamento 1617 A", "N° 1617"), ("A1617", "N° 1617")):
    r = par(*A, a, b, F)
    revisar(f"{a} y {b} siguen sin dirección", r == "ROJO", r)
sin = CEPEDA.replace("en N° 1617 del 16 piso", "en el piso 1617")
r = par(sin, *A[1:], "departamento 1617", "N° 1617", "ubicado en el piso 1617, del Edificio Independencia Park")
revisar("Sin la marca de número no se acepta", r == "ROJO", r)

CRUZ = ("consistente en la unidad 51 tipo ch 110 a del Condominio Alto La Cruz III, ubicada en calle privada Camino Bajos de Santa Cruz N° 437, casa 51, "
        "comuna de Padre Hurtado")
r = par(CRUZ, "calle privada Camino Bajos de Santa Cruz", "437", "Padre Hurtado", "calle privada Camino Bajos de Santa Cruz N° 437", "unidad 51", "casa 51",
        "la unidad 51 tipo ch 110 a del Condominio Alto La Cruz III")
revisar("15663-2025, gana la palabra precisa si está impresa", r.endswith("437, casa 51"), r)
r = par(CRUZ.replace(", casa 51", ""), "calle privada Camino Bajos de Santa Cruz", "437", "Padre Hurtado", "calle privada Camino Bajos de Santa Cruz N° 437",
        "unidad 51", "casa 51", "la unidad 51 tipo ch 110 a del Condominio Alto La Cruz III")
revisar("Si no está impresa, no se inventa la palabra casa", r.endswith("437, unidad 51"), r)
CR = ("calle privada Camino Bajos de Santa Cruz", "437", "Padre Hurtado", "calle privada Camino Bajos de Santa Cruz N° 437")
FC = "la unidad 51 tipo ch 110 a del Condominio Alto La Cruz III"
r = par(CRUZ, *CR, "unidad 51", "casa 52", FC)
revisar("Otro número con la unidad impresa", r == "ROJO", r)
LETRA = CRUZ.replace("unidad 51 tipo", "unidad 51 A tipo").replace("casa 51", "casa 51 B")
r = par(LETRA, *CR, "unidad 51 A", "casa 51 B", "la unidad 51 A tipo ch 110 a del Condominio Alto La Cruz III", "casa 51 B")
revisar("Otra letra con la unidad impresa", r == "ROJO", r)
conB = CEPEDA.replace("N° 1617 del", "N° 1617 B del")
r = par(conB, *A[1:], "N° 1617 B", "N° 1617 B", F.replace("1617 del", "1617 B del"))
revisar("No se bota la letra en silencio", r == "ROJO", r)
base = {"tipo": "calle", "calle": CR[0], "numero": "437", "frase_direccion": CR[3], "frase_unidad": FC}
dos = CRUZ + ", vecina a la comuna de Talagante"
r = resolver([{"inmuebles": [{**base, "unidad": "unidad 51", "comuna": "Padre Hurtado", "frase_comuna": "comuna de Padre Hurtado"}]},
              {"inmuebles": [{**base, "unidad": "casa 51", "comuna": "Talagante", "frase_comuna": "comuna de Talagante"}]}], dos, 1)
revisar("Otra comuna", r["color"] == "rojo", r)
QUEL = "la vivienda o unidad número setenta y uno, del Condominio Los Queltehues, con frente a Avenida El Canal número 21500, comuna de Pudahuel"
r = par(QUEL, "Avenida El Canal", "21500", "Pudahuel", "con frente a Avenida El Canal número 21500", "casa 71", "vivienda o unidad número setenta y uno",
        "la vivienda o unidad número setenta y uno")
revisar("11266-2023, queda corta y sin la palabra casa", r == "Avenida El Canal 21500, vivienda 71", r)
HUA = "calle re antu número 9539, que corresponde al lote y vivienda número seis de la manzana i, comuna de La Florida"
r = par(HUA, "calle re antu", "9539", "La Florida", "calle re antu número 9539", "vivienda 6", "lote y vivienda número seis de la manzana i",
        "lote y vivienda número seis de la manzana i")
revisar("19929-2024, vivienda antes que lote", r == "calle re antu 9539, vivienda 6", r)
OLI = "la propiedad ubicada en el número ciento sesenta, del Condominio Los Olivos, con acceso principal por Avenida Jorge Alessandri número 1431, comuna de Maipú"
r = par(OLI, "Avenida Jorge Alessandri", "1431", "Maipú", "Avenida Jorge Alessandri número 1431", "número ciento sesenta", "condominio 160",
        "la propiedad ubicada en el número ciento sesenta, del Condominio Los Olivos")
revisar("4846-2026", r == "Avenida Jorge Alessandri 1431, N° 160", r)
MIX = "el departamento 41, calle Los Pinos N° 260, comuna de Ñuñoa, y la casa 41"
r = par(MIX, "calle Los Pinos", "260", "Ñuñoa", "calle Los Pinos N° 260", "departamento 41", "casa 41", "el departamento 41", "la casa 41")
revisar("Dos palabras precisas distintas siguen sin dirección", r == "ROJO", r)

print("Tanda 17. " + ("BIEN" if not fallas else f"{fallas} FALLAS"))
sys.exit(1 if fallas else 0)
