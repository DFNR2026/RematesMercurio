# Ronda de romper a propósito

Aprobada por Diego el 27 de Diciembre de 2026, después de la falla de ese día. Se hace en un chat aparte. Si encuentra algo que arreglar, sale como tanda 14.

## Por qué

La auditoría del 22 y 23 de Diciembre revisó con ediciones en que el programa había funcionado y no trató de romperlo. El 27 una noticia lo botó. Al dañar páginas a propósito aparecieron pérdidas que nadie veía (tanda 13, 221 de 232 sin aviso en páginas vacías, hoy 0). Falta hacer lo mismo con las etapas que vienen después.

## Qué se busca

Que una causa se pierda o salga mal **sin que nadie se entere**. Las caídas ya se probaron con 4.379 ediciones deformadas y no hubo ninguna, así que no son el foco.

Un daño está bien resuelto si pasa una de estas cosas.
1. El resultado no cambia.
2. La causa sale con una Observación que lo dice.
3. El informe sale como incompleto (código 4).

Es una pérdida callada si la causa desaparece, cambia de tabla o muestra un dato equivocado como bueno, sin ninguna de las tres.

## Etapas y daños para partir

| Etapa | Archivos | Daños |
|---|---|---|
| 1. Corte de avisos | motor/cortador.py, motor/orden_columnas.py, motor/edicion.py | Sin la palabra REMATE al comienzo, punto final que falta, dos avisos pegados, rol mal impreso o partido, tribunal cortado entre columnas, columnas desordenadas, página sin posiciones, aviso que cruza de página |
| 2. Respuesta de la IA | motor/direccion.py, motor/ia_comun.py | Sin respuesta, una sola lectura de las dos, respuesta cortada o con otro formato, las dos lecturas iguales y equivocadas, comuna o número de otro aviso |
| 3. Filtros | motor/extraccion.py, motor/filtros.py | Un dato mal leído que descarta. Año del rol, año del dominio, comuna, tribunal, demandante, remate de derechos, terreno sin calle, ya informada |
| 4. Excel | modulo5_reporte.py, main.py | Textos larguísimos, que empiezan con "=", vacíos, cero o cien causas. Se abre el Excel y se cuenta que estén todas |

El orden es por riesgo. La etapa 3 importa tanto como la 1, porque los terrenos sin calle y los partidores ni siquiera salen en el Excel. Las direcciones son la prioridad de Diego.

## Cómo

- Un daño a la vez, sobre un aviso o una página, en ediciones reales. Se compara contra la edición sana con rol, tabla, dirección, comuna, dominio y Observación.
- Primero se mide con el código publicado y se anota la cifra. Un arreglo se propone solo con la causa raíz vista.
- Cada arreglo se mide tres veces. Pérdidas calladas antes y después, ediciones sanas marcadas por error (tiene que ser 0) y diferencias en los 1.787 avisos guardados (solo las buscadas).
- Se pesa cada hallazgo. Lo que exige varias rarezas juntas y nunca se ha visto se anota y no se arregla.
- Al final, un agente independiente que no haya visto el trabajo intenta romperlo de nuevo.

## Con qué

- Ediciones. 75 completas, del 1 de Septiembre al 23 de Diciembre, en D:\Agendar_Remates\capturas. Solo se leen y se copian. Hay que pedir acceso de solo lectura a esa carpeta.
- Respuestas de la IA ya pagadas. INFORMES_REPORTES/kaizen_dic/ia_respuestas/direccion. Cubren las 33 ediciones de este proyecto. Para las demás se usa la IA simulada de base_perd.py.
- Python 3.14 (el código no corre con el 3.10 de la terminal). Con uv, `uv venv --python 3.14` y las librerías de requirements.txt.
- Scripts para partir. ciclo3_tanda13/danar_paginas.py (daña y cuenta pérdidas), base_h.py y base_fuzz2.py (mutaciones al azar hasta el Excel), base_perd.py (IA simulada), base_medir.py y base_comparar.py (antes y después). Traen rutas de la zona de pruebas anterior, hay que ajustarlas.

## Límites

Todo en copias, fuera de D:\Mercurio hasta tener el arreglo medido. Sin internet, sin Haiku, sin inciti, sin Supabase y sin correos, o sea, sin ningún cobro. Agendar_Remates no se modifica. Nada se publica sin pasar por una rama con prueba_entrada.yml.

## Resultado

Pendiente. Aquí se anota la tabla de pérdidas calladas por etapa, antes y después, y lo que se decidió no arreglar con su razón.
