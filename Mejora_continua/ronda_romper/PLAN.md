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

Medido el 28 de Diciembre de 2026 en la noche con el código publicado (728300b), en copias, sin internet y sin cobro. Los arreglos están solo como candidatos (arreglos_candidatos.patch, en esta carpeta), sin aprobar y sin publicar. Los scripts están en scripts/, con las rutas de esa zona de pruebas.

Corrección al plan. Las respuestas de IA guardadas cubren completas 49 de las 75 ediciones, no 33.

### Casos reales encontrados (no artificiales)

- 6355-2025 (17° Civil de Santiago, casa del conjunto habitacional Alto Lo Planella, Puente Alto, dominio 2008). Pasa los filtros y el código de hoy lo elimina como terreno sin calle, sin dejarlo en ninguna tabla. El abogado lo recibió el 27 de Octubre porque esa regla entró el 14 de Noviembre. En la RM hay 5 causas así (también 3969-2025, 1107-2025, 6427-2025 y 14927-2023). 3969, 1107 y 6427 tienen dominio 2020 o posterior.
- Un aviso civil pegado a un partidor se elimina con él. C-574-2025 (27, 29 y 30 de Noviembre) y C-10-2025 (2, 4 y 5 de Noviembre). Ninguno le servía al abogado (terreno del Maule y derechos del 5%).
- Un partidor pegado detrás mezcla sus datos. 118-2026 salió con dominio 2026 en vez de 2024, 8703-2020 con 2004 en vez de 2013 y 10-2025 (3 de Noviembre) con una dirección ajena, Pasaje Pintados 5929.

### Causas raíz

- R1. El corte exige un punto antes del encabezado, y muchos avisos terminan en un correo electrónico (motor/cortador.py, INICIO). El diario imprime en mayúsculas los primeros caracteres de cada aviso, y eso reconoce 6.844 de 6.900 comienzos.
- R2 y R3. La salvaguarda de "dos roles en un mismo trozo" corre después de eliminar partidores, voluntarias, Policía Local, Cobranza, Familia y Trabajo (motor/edicion.py), y después de derechos, terrenos, tabla aparte y ya informadas (motor/filtros.py, aplicar).
- R4. La regla de la tanda 12 salva el "sitio" de una población, pero no el "lote" (motor/filtros.py, clase_inmueble).
- R5. C-11901-24 se lee como el rol 1-1901 (motor/cortador.py, segundo patrón).

### Pérdidas calladas de la tabla principal, antes y con los arreglos candidatos

Etapa 1. Unos 1.540 avisos distintos, un daño a la vez, con el aviso anterior y el siguiente.

| Daño | Casos | Antes | Con arreglos |
|---|---|---|---|
| Pegado a un partidor que termina en correo | 1.547 | 290 | 8 |
| Lo mismo, conservando la palabra REMATE si la trae | 1.547 | 36 | 1 |
| Partidor pegado detrás | 1.547 | 23 | 3 |
| REMATE en minúscula o partido | 2.402 | 20 | 5 |
| Sin REMATE, sin punto final, o ambas | 3.930 | 14 | 7 |
| Rol mal impreso, 9 formas | 13.154 | 89 | 18 |
| Tribunal dañado, 4 formas | 5.911 | 79 | 72 |
| Falta un renglón, u ocho | 3.094 | 43 | 41 |
| Falta la segunda mitad del aviso | 1.547 | 78 | 6 |
| Falta la primera mitad del aviso | 1.547 | 105 | 82 |
| Media columna cruzada con el aviso siguiente | 1.540 | 71 | 54 |

Por página (216 páginas de 49 ediciones, casos con pérdida callada, solo antes). Falta una columna entera 74, queda solo su cornisa 77, falta media columna 57, faltan 10 renglones 8, columna sin su 1616 11, página sin posiciones 3, columnas desordenadas con posiciones 2, desordenadas y sin posiciones 57, columna corrida 0.

Etapa 2. IA que no responde o da una sola lectura, 0 calladas de 1.535. Si las dos lecturas se equivocan igual con una frase que sí está en el aviso, no lo nota nadie (dirección del tribunal 362 de 377 causas de la principal, terreno sin calle 400 de 409). En la realidad no se encontró ninguno. 1.532 inmuebles en verde revisados con ocho detectores por código, 0 direcciones equivocadas. Una lectura sola confunde calle con terreno 4 veces en 1.938.

Etapa 3. Causa buena pegada detrás de un aviso de cada tipo, 150 casos por fila, sin el cierre del primero.

| El primero es | Antes | Con arreglos |
|---|---|---|
| Partidor | 115 | 6 |
| Policía Local | 108 | 1 |
| Ya informada | 72 | 0 |
| Voluntaria | 70 | 9 |
| Cobranza, Familia o Trabajo | 59 | 3 |
| Oficina o sitio | 53 | 0 |
| Terreno sin calle | 51 | 2 |
| Derechos | 22 | 1 |
| Principal, dominio, Banco Estado o fuera de la RM | 2 a 5 | 0 a 2 |

Descartes reales revisados uno por uno por código o a la vista. 375 excluidas por dominio, 180 de Banco Estado, 24 de derechos y las comunas de fuera de la RM, 0 equivocadas.
Comuna mal impresa. "Santiago Centro", "Pte. Alto" o dos letras cruzadas en un nombre corto quedan fuera de la RM. 0 casos reales.

Etapa 4. 75 Excel reales con 1.525 causas en la principal, 0 perdidas y 0 números de dirección perdidos. Con 0, 1, 100 y 400 causas está todo. Un texto que empieza con "=" queda como fórmula, pero la lectura de la carátula exige que empiece con letra o número. Nada que arreglar.

### Costo de los arreglos candidatos, en las 75 ediciones

- 12 causas distintas cambian de resultado, todas buscadas. 28 pruebas bien.
- 7 filas más en la tabla principal en 75 días, avisos pegados que hoy quedan escondidos en Ya informadas. No se tasan, así que no cuestan.
- Unos pocos textos cambian y Haiku los leería de nuevo (fracciones de centavo).

- Un día sin causas nuevas no genera Excel, así que ese día la tabla aparte no la ve nadie (main.py). Son 3 días de 75. Con R4 hay 1 día en que eso escondería una causa (1107-2025, 22 de Noviembre).

### Propuesto no arreglar

- Media columna perdida. No se distingue de un recuadro publicitario, que deja el mismo hueco en páginas sanas.
- Las dos lecturas de la IA equivocadas igual. 0 casos reales.
- Un renglón perdido dentro de la dirección, comuna con erratas y tribunal de fuera de Santiago sin número. Nunca vistos.
- Página sin posiciones. 0 de 321.

### Cierre (28 de Diciembre de 2026, noche)

- Diego decidió que el lote no interesa, aunque sea de una población. R4 queda descartado y 6355-2025 se elimina por regla. Donde arriba dice que era una pérdida real, léase una causa eliminada por una regla vigente.
- R1, R2, R3 y R5 son la tanda 14. Las cifras "con arreglos" de arriba son del primer prototipo. Las definitivas están en ciclo3_tanda14/MEDICION_TANDA14.md, después de dos vueltas de un revisor independiente. El parche de esta carpeta es la versión final.
