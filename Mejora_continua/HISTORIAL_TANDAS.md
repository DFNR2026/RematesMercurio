# Historial de tandas de mejora de la lectura

Creado el 11 de Noviembre de 2026 a pedido de Diego. Una ficha por tanda, en orden, con el problema que buscaba arreglar, cada cambio en palabras simples, el resultado medido y cómo salió su corrida real. Es el índice para acordarse de qué se hizo. El detalle fino de cada tanda está en su carpeta (Mejora_continua/ciclo2_tandaN), el catálogo de fallos en la sección 5 de GUIA_MEJORA_LECTURA.md y los commits en git. Al publicar una tanda nueva se le agrega su ficha aquí, y al revisar su corrida real se completa la línea "Corrida real". Lo anterior no se borra.

Cómo leer cada cambio. El código entre paréntesis es el tipo de fallo del catálogo de la guía. "Antes" es lo que hacía el programa y "Ahora" lo que hace desde la tanda.

---

## Ciclo 1 (30 de Octubre al 1 de Noviembre de 2026)

**Qué buscaba arreglar.** Los primeros fallos de dirección y carátula vistos en los Excel del 19 al 30 de Octubre, más la falta de evidencia para diagnosticar.

**Cambios.**
- (D1) Antes, dos números en palabras unidos por "y" se sumaban ("doscientos treinta y dos y doscientos treinta y cuatro" daba 466). Ahora se leen como dos números. Caso 20862-2024. Commit b652f2f.
- (C1 a C5) Antes, el código no reconocía cinco formas de escribir la carátula ("autos X con Y Rol", "Rol N, X con Y.", comilla de un solo lado, "Caratulado X/ Y" sin puntuación, "caratulada,,X/ Y"). Ahora las lee. Commit 03a77dd.
- (Captura diaria) Antes, el texto de los avisos se perdía al terminar cada corrida. Ahora se guarda cada día en Supabase, capturas/FECHA.zip. Commit 4c00652.

**Resultado medido.** En 1.145 avisos de 12 ediciones, 10 carátulas y 2 direcciones recuperadas y cero pérdidas.

**Corrida real.** 31 de Octubre con rojos 4 de 100 y 1 de Noviembre con rojos 5 de 94. Pasaron.

---

## Ciclo 2, tanda 1. Direcciones en rojo (8 de Noviembre de 2026)

**Qué buscaba arreglar.** Direcciones correctas que quedaban en rojo por reglas del programa demasiado estrictas, y una página del diario que se leía revuelta. La semana del 2 al 8 de Noviembre había 67 rojos en 709 avisos (9,4%).

**Cambios.**
- (D8) Antes, cuando dos secciones del diario empezaban a la misma altura, la página se cortaba mal y se revolvían los avisos (el 5 de Noviembre entraron al Excel 7 avisos que no eran remates). Ahora el orden de columnas no corta la página en ese caso.
- (D3) Antes, una frase copiada por la IA con comillas rectas en vez de curvas no se encontraba en el aviso. Ahora las comillas rectas y curvas cuentan como iguales. Las mayúsculas siguen sin perdonarse.
- (D4a) Antes, si una lectura traía el número del acceso vehicular de más ("Carmen 660" contra "Carmen 660 y 650"), las dos lecturas no coincidían. Ahora queda el número común.
- (D4b) Antes, si una lectura traía la unidad y la otra no, quedaba en rojo. Ahora queda la unidad si su frase se comprueba en el aviso, y si no, la dirección sin unidad.
- (D6) Antes, una unidad con letra y sin número ("Casa H") se rechazaba. Ahora se acepta.
- (D5a) Antes, una calle sin número ("s/n") se rechazaba. Ahora se acepta si la frase no trae ninguna marca de número.
- (D9) Antes, "departamento 2.708" se leía como 2. Ahora se lee el número con punto de miles.
- (D10) Antes, "vivienda número cuatro-A" no se leía. Ahora sí.
- (D1b) Antes, "cuatro y un" sumaba 5. Ahora no suma.
- (D5c) Antes, una sola palabra "mínimo" seguida de una lista a) b) hacía contar mal los remates. Ahora se cuentan bien.

**Resultado medido.** En 1.849 avisos de 19 ediciones, 21 direcciones de rojo a verde, cero de verde a rojo y cero carátulas perdidas.

**Corrida real.** 9 de Noviembre, rojos 5 de 109 (4,6%, antes 9,4%). Pasó.

**Commits.** cc8f5c1 (código) y a856eff (documentos). Carpeta ciclo2_tanda1.

---

## Ciclo 2, tanda 2. Formato de condominios y edificios (8 y 9 de Noviembre de 2026)

**Qué buscaba arreglar.** El programa trataba todo inmueble como calle, número y unidad. En un condominio la calle de la unidad, la entrada y el estacionamiento pueden ser distintos, y el abogado no veía eso.

**Cambios.**
- (F1 de formato) Antes, la celda Dirección traía solo calle, número y unidad. Ahora, cuando la dirección está comprobada, el aviso trae un remate y dice condominio o edificio, la celda dice el tipo (condominio de departamentos, de casas, solo condominio, o edificio), su nombre, la dirección, la calle interior, los estacionamientos y bodegas, y la entrada si es otra calle. Todo por código, sin IA, en el archivo nuevo motor/conjunto.py. "Conjunto habitacional" no cuenta como condominio.
- Cuatro correcciones al formato encontradas al revisar las 289 celdas una por una. Listas de estacionamientos con "y", un piso que no es estacionamiento, no repetir la unidad y no repetir "Edificio".

**Resultado medido.** En 1.849 avisos, 289 direcciones cambian solo de texto, cero colores, carátulas o remates movidos.

**Corrida real.** 10 de Noviembre, 19 de 19 filas con condominio o edificio salieron con el formato nuevo. Pasó. Quedaron dos nombres de edificio sin leer (ONIX y "de La Recoleta Urbano"), arreglados en la tanda 4.

**Commits.** 2b83a2d (código) y 981673f (documentos). Carpeta ciclo2_tanda2.

---

## Ciclo 2, tanda 3. Carátulas y fojas (9 y 10 de Noviembre de 2026)

**Qué buscaba arreglar.** La inscripción del dominio escrita de formas que el código no leía, con lo que la causa quedaba sin año y entraba a la principal con la Observación "No se encontró el año" (21 de 87 filas del 2 al 9 de Noviembre). También carátulas sin leer y causas de BancoEstado que se colaban a la principal.

**Cambios.**
- (Fojas F1 a F4 y F7) Antes, la inscripción solo se leía con la palabra "fojas". Ahora se lee también con "Fs.", "fs", "fjs", "f.", "números" en plural, la letra F junto a las fojas y "N.°", y "Reg." y "Prop." ya no cortan la frase antes del año.
- (C8 a C14, C3b y C5b) Antes, varias formas de carátula no se leían. Ahora se leen después de "expediente", con barra antes del rol, con la comilla sin cerrar, con el rol sin guion y con tres errores de tipeo del diario (punto y coma en vez de comilla, minúscula al inicio, "expediente cat.").
- (BE) Antes, una causa de BancoEstado entraba a la principal si su carátula quedaba vacía o decía "Banco de Estado". Ahora se reconocen esas formas, y con la carátula vacía se busca el banco en el aviso fuera de las frases de pago.

**Resultado medido.** En 1.958 avisos de 20 ediciones, 39 avisos ganan carátula y 327 ganan inscripción, cero pérdidas y cero cambios de color o dirección. 63 causas pasan de la principal a Excluidas por dominio reciente y 3 de BancoEstado a Descartadas. La Observación del año en la principal baja de 184 a 29.

**Corrida real.** 11 de Noviembre, rojos 4 de 78, y 2 de 12 filas de la principal con la columna Fs. vacía (antes 21 de 87). Pasó. Una de esas dos filas mostró un fallo nuevo, la fojas con punto (F10), pendiente.

**Commits.** a7ca807 (código) y e4a320b (documentos). Carpeta ciclo2_tanda3.

---

## Ciclo 2, tanda 4. Direcciones y corte de dominio 2019 (10 y 11 de Noviembre de 2026)

**Qué buscaba arreglar.** Inmuebles de otras regiones que entraban a la principal porque su dirección quedaba en rojo y se perdía también la comuna (1267-2019 de Talca). Dos direcciones en rojo por fallos puntuales y nombres de edificio que no se leían. Aparte, el pedido de los abogados de subir el corte del dominio.

**Cambios.**
- (T4a) Antes, con la dirección en rojo se perdía también la comuna, y la causa entraba a la principal como si fuera de la RM. Ahora se conserva la comuna si las dos lecturas dan la misma y se comprueba en el aviso, sin dar nunca la dirección. Así un inmueble de Talca va a Descartadas.
- (D4e) Antes, si una lectura agregaba "esquina 5 Norte" a la calle y la otra no, quedaba en rojo. Ahora queda la calle común.
- (D12) Antes, un número en palabras pegado a una coma ("Ciento Seis,") se leía como 100. Ahora se lee completo.
- (E1) Antes, un nombre de edificio de 3 o 4 letras (ONIX, Fam, Open, Novo) se tomaba como subdivisión y la celda decía solo "Edificio.". Ahora sale el nombre.
- (E2) Antes, un nombre de edificio que empieza con "de" ("de La Recoleta Urbano") no se leía. Ahora sí, salvo que después venga un número o una calle.
- (R1) Antes, pasaba a la principal el dominio anterior a 2020. Ahora pasa solo el anterior a 2019, porque con dominio de 2019 la deuda queda muy cerca del valor comercial (pedido de los abogados). La Observación del año y los títulos del Excel dicen 2019.

**Resultado medido.** En 2.054 avisos de 21 ediciones, 4 avisos de rojo a verde y cero de verde a rojo, cero carátulas o remates movidos. 117 filas de la principal pasan a Excluidas por el corte 2019 (48 causas), y 8 filas pasan a Descartadas por estar fuera de la RM.

**Corrida real.** 12 de Noviembre, log 116927650288. Rojos 4 de 79 (5,1%), sin errores. El corte 2019 funciona (títulos, Observación y dos causas con dominio 2019 en Excluidas) y 755-2023 sale "Edificio ONIX". Pasó. Corrección de lo esperado. 1267-2019 republicado cayó en Ya informadas por la regla de los 4 días, no en Descartadas. La revisión encontró un fallo nuevo, la inscripción toda en palabras (F11, 7170-2026), pendiente.

**Commits.** eb1d7d7 (direcciones), a990722 (corte 2019) y 6817729 (documentos). Carpeta ciclo2_tanda4.

---

## Ciclo 2, tanda 5. El ° impreso como un 3 (10 y 12 de Noviembre de 2026)

**Qué buscaba arreglar.** El 9 de Noviembre el diario imprimió "REMATE 2 3 JUZGADO", con el signo ° como un 3 suelto. El programa leyó el 3° Juzgado Civil cuando era el 2°, el abogado recibió el tribunal equivocado y la memoria quedó con una llave falsa. El mismo error rompió la inscripción "Fojas 15422 N 3 22232".

**Cambios.**
- (G1) Antes, "2 3 JUZGADO" se leía como el 3° Juzgado. Ahora, si el número es un 3 suelto y justo antes hay otro número de una o dos cifras, el tribunal es ese número anterior. No se confunde con un número de calle ("1409 3 Juzgado" sigue siendo el 3°) ni con una fecha.
- (G2) Antes, la inscripción "N 3 22232" no se leía. Ahora "N 3" vale como "N°" solo si después viene otro número.

**Resultado medido.** En 904 avisos distintos de 21 ediciones cambia 1 aviso y 1 causa (21355-2023 pasa al 2° Civil y gana su dominio de 2022, que lo manda a Excluidas). Cero colores, direcciones, carátulas o remates movidos. En la edición del 12 de Noviembre no cambia ninguno de los 79 avisos.

**Qué no arregla.** El 3 suelto dentro de la dirección ("Avenida Ecuador N 3 3866"), donde lee Haiku y el programa comprueba contra el aviso. La fila vieja de la memoria con el 3° se deja como está (decisión de Diego).

**Corrida real.** 13 de Noviembre, log 117492932486. Primer intento, código 0, rojos 5 de 132 (3,8%), sin errores. Pasó. El diario trajo tres bloques de remates (B, C y G) y 38 avisos parecen haber entrado dos veces, con 3 causas sin tribunal. Es del diario y no de esta tanda (G1 no borra tribunales), pendiente de medir. Medido el 13 de Noviembre con la captura del día. La sección siguió de B11 a C8 sin flecha y G la reimprimió entera. Eran 37 avisos repetidos y no 38, y no cambiaron ninguna fila del Excel. El daño fue un solo aviso partido en dos (1445-2024). De las 3 causas sin tribunal, una es ese aviso partido y las otras dos son formas nuevas de escribir el tribunal (6458-2022 y 3127-2024). Detalle en ciclo2_tanda6/MEDICION_TANDA6.md.

**Commits.** 5851cfd (código) y 17572c2 (documentos). Carpeta ciclo2_tanda5.

---

## Respaldo de las respuestas de Haiku (10 y 13 de Noviembre de 2026)

**Qué buscaba arreglar.** Para rehacer un día en una copia hacían falta dos archivos, la captura del día y el archivo grande con todas las respuestas de Haiku (estado/ia_respuestas.zip), que además no tenía respaldo. Si ese archivo llegaba dañado, la corrida se caía antes de leer el diario, en los 7 intentos del día.

**Cambios.**
- (S1) Antes, capturas/FECHA.zip traía solo el texto de las páginas, navegacion.json y la salida de main.py. Ahora trae también las respuestas de Haiku de los avisos de ese día, así cada día se rehace solo con su captura. Si no se pueden agregar, la captura se sube igual sin ellas.
- (S2) Antes, si estado/ia_respuestas.zip llegaba dañado, la corrida se caía con un error antes de main.py. Ahora guarda el archivo dañado aparte en respaldos/ y sigue, y Haiku lee de nuevo los avisos del día.

**Resultado medido.** Solo cambia servidor/diario.py. Con la edición del 10 de Noviembre, 96 respuestas para 96 avisos y el zip pasa de 196 a 254 KB. Repetido el 13 de Noviembre con la edición del 13 (la de tres bloques), 99 respuestas, el zip pasa de 392 a 452 KB y el día rehecho solo con el zip da los mismos colores (126 verde, 5 rojo y 1 sin dato). Las 12 pruebas del proyecto y test_respaldo dan TODO OK.

**Corrida real.** 14 de Noviembre, log 117985216553. Primer intento, código 0, correo a las 5:06. La línea del log dice "Captura del día guardada en Supabase (15 archivos, 111 respuestas de Haiku, 297 KB)", con 111 respuestas para 111 avisos leídos. La captura pesó 305.148 bytes, unos 38 KB más que el sábado 7 de Noviembre (267 KB). Las respuestas comprimidas pesan 70 KB, así que la diferencia con lo esperado (50 a 100 KB más) es porque los textos del día eran más cortos. El día rehecho solo con la captura, sin estado/ia_respuestas.zip, da lo mismo que el servidor (117 avisos, 6 partidores, 108 verde y 3 rojo, 109 causas, 0 llamadas a Haiku). Sin la línea del archivo dañado ni la de respuestas que no se pudieron agregar. Pasó.

**Commits.** 902c802 (código) y 9f0ae19 (documentos), publicados el 13 de Noviembre a las 16:36. Carpeta respaldo_respuestas.

---

## Ciclo 2, tanda 6. Tanda de los sueltos (12 al 14 de Noviembre de 2026)

**Qué buscaba arreglar.** Fallos sueltos de varios días y el reclamo de los abogados del 13 de Noviembre, que creyeron inventadas dos causas reales porque llegaron sin tribunal. Aparte, tres reglas nuevas pedidas por Diego (causas voluntarias, terrenos sin calle y oficinas, sitios y terrenos).

**Cambios.**
- (V1) Antes, una causa voluntaria (rol con letra V, como V-238-2025) entraba a las tablas. Ahora se elimina del todo, como los partidores.
- (F10) Antes, "Fojas 49651. Número 69670" no se leía por el punto. Ahora sí (2334-2025, dominio 2024, va a Excluidas).
- (RM1) Antes, un remate de un juzgado de otra región se descartaba por Solo RM aunque la propiedad estuviera en la RM. Ahora entra si la propiedad trae una comuna de la RM, con una Observación (9 de 20 causas descartadas así en 23 ediciones).
- (K1) Antes, el 2° y el 3° Juzgado de Antofagasta no encontraban su Corte por un empate de nombres. Ahora gana el mismo número.
- (B1) Antes, si la sección seguía en otro cuerpo sin la flecha y un aviso quedaba cortado entre los dos, salían dos filas falsas (1445-2024, 13 de Noviembre). Ahora los dos bloques se leen como uno.
- (B2) Antes, un aviso que un tercer bloque reimprimía se cargaba dos veces e inflaba el log. Ahora no.
- (G3) Antes, si el aviso nombraba el tribunal solo al final, la causa llegaba sin tribunal (6458-2022). Ahora se lee el tribunal que va justo después del rol.
- (T1) Antes, los terrenos sin calle entraban como cualquier propiedad. Ahora desaparecen del todo, salvo que su frase diga casa o vivienda.
- (T2) Antes, las oficinas, los sitios sin casa y los terrenos con calle iban a la principal. Ahora van a una tabla aparte al final del Excel, solo por si acaso.
- P1 (frase completa de un terreno sin calle) se midió y no se publicó, porque con T1 esa frase ya no se muestra.

**Resultado medido.** En 13 ediciones, 1.244 avisos a 1.237, cero colores, carátulas o remates cambiados. T1 saca 82 filas (36 causas), T2 aparta 13 (5 causas, todas oficinas), G3 da tribunal a 6458-2022 y coincide en los otros 9 avisos con esa frase. En la edición del 14 de Noviembre la principal pasaría de 40 a 34 filas sin memoria. Las 13 pruebas con TODO OK y test_tanda6 con 54 OK.

**Corrida real.** 15 de Noviembre, log 118295967283. Primer intento, código 0, correo a las 5:05. Rojos 3 de 99. La línea nueva del log dice "Oficinas, sitios y terrenos aparte 1. Terrenos sin calle eliminados 9". La oficina 12754-2024 salió al final del Excel con su línea en el Resumen. Ninguna parcela, lote ni oficina en la principal. 6458-2022 salió en la principal con el 13° Juzgado Civil de Santiago, como nueva y no en Ya informadas, porque el 13 de Noviembre se anotó en la memoria sin tribunal (estaba advertido). El día rehecho con el código publicado da lo mismo que el servidor. Pasó. La fila 1296-2023 del Juzgado Civil de Valdivia en la principal no viene de esta tanda, es un aviso pegado a otro que por diseño no pasa por los filtros, y salía igual antes.

**Commits.** d3d2c84 (código) y 1759663 (documentos), publicados el 14 de Noviembre. Carpeta ciclo2_tanda6.

---

## Ciclo 2, tanda 7. Policía Local y los cuatro casos en espera (14 y 15 de Noviembre de 2026)

**Qué buscaba arreglar.** El 14 de Noviembre entró a la principal un remate de un Juzgado de Policía Local (13136-2022, "causa por daños en choque"). Diego pidió eliminarlos por completo y arreglar los cuatro fallos que estaban en espera por tener un solo caso.

**Cambios.**
- (PL1) Antes, un remate de Policía Local pasaba como cualquier otro. Ahora se elimina antes de la IA, como los partidores.
- (G4) Antes, "18° JUZGADO DE CIVIL DE Santiago" no se leía y la causa llegaba sin tribunal (3127-2024). Ahora sí.
- (G5) Antes, "DÉCIMO SÉPTIMO CIVIL de Santiago" sin la palabra Juzgado no se leía (1455-2023). Ahora se lee si va al comienzo del aviso.
- (F11) Antes, la inscripción escrita toda en palabras no se leía (7170-2026, dominio 2021). Ahora se lee cuando no hay ninguna en cifras.
- (M1) Antes, los dos mínimos de 28-2025 no se asignaban porque los lotes iban con "I.-" y "II.-" y el código contaba 1 remate. Ahora cuenta 2.

**Resultado medido.** En 15 ediciones y 1.447 avisos, cada arreglo cambia solo su caso. Cero colores, carátulas o direcciones de otros avisos. Las 14 pruebas con TODO OK y test_tanda7 con 16 OK.

**Corrida real.** 16 de Noviembre, log 118648913198. Primer intento, código 0, correo enviado. La línea de la edición dice "0 de Policía Local eliminados" (no hubo ninguno ese día). Rojos 3 de 78. Ningún aviso con las formas G4, G5, F11 ni M1 en esa edición, así que esos arreglos no se pudieron ver en una corrida real todavía. La principal trajo 1 sola causa (6456-2026), y Diego confirmó con los abogados que revisan a mano que es correcto. El día rehecho con el código publicado da lo mismo que el servidor. Pasó.

**Commits.** e6e5b02 (código) y 462637e (documentos), publicados el 15 de Noviembre. Carpeta ciclo2_tanda7.

---

## Ciclo 2, tanda 8. Juzgados no civiles y avisos pegados fuera de la RM (16 de Noviembre de 2026)

**Qué buscaba arreglar.** Dos decisiones de Diego del 16 de Noviembre. Los remates de juzgados que no son civiles no interesan, y un aviso pegado de fuera de la RM no debe llegar a la principal (1296-2023 de Valdivia, 15 de Noviembre).

**Cambios.**
- (NC1) Antes, los remates de Cobranza Laboral, Familia y Letras del Trabajo pasaban como cualquier otro. Ahora se eliminan antes de la IA, como Policía Local. Los Juzgados de Letras con competencia civil siguen.
- (PG1) Antes, un aviso pegado a otro iba siempre a la principal sin filtros. Ahora, si todas sus propiedades traen una comuna comprobada fuera de la RM, va a Descartadas.

**Resultado medido.** En 16 ediciones y 1.521 avisos, salen 19 avisos no civiles y 1296-2023 pasa a Descartadas. Cero colores, carátulas o direcciones en lo demás. Las 15 pruebas con TODO OK y test_tanda8 con 7 OK.

**Corrida real.** 17 de Noviembre. Salió con su correo y su captura (visto en Supabase). No se revisó con su log, porque Diego decidió revisarla solo si los abogados reportaban algo, y no reportaron nada. (Completado el 23 de Diciembre de 2026, decía "Pendiente".)

**Commits.** ec94c8c (código) y ea0f43a (documentos), publicados el 16 de Noviembre. Carpeta ciclo2_tanda8.

---

## Ciclo 3, tanda 9. Dirección no comprobada (21 de Diciembre de 2026)

**Qué buscaba arreglar.** Mini kaizen pedido por Diego. Del 2 al 21 de Diciembre, 4 de 47 causas de la tabla principal llegaron con "Dirección no comprobada" (17442-2023, 26166-2018, 1297-2023 y 9860-2024). Para Diego es el error más grave, porque el aviso trae la dirección. Las 4 eran fallas del programa. Había otras 3 causas con la misma clase de falla en Excluidas y Descartadas, donde no se veía.

**Cambios.**
- (D13) Antes, "el taller N° 5 del edificio" quedaba en rojo porque taller no era un tipo de unidad conocido. Ahora sí (17442-2023, Coquimbo 718). Un taller o un local no se busca en inciti y dice "No es casa ni departamento".
- (D14) Antes, si la IA daba "casa A13" con la frase "Unidad A13", quedaba en rojo. Ahora vale si "casa A13" está impreso en el aviso (22524-2024, 15214-2024).
- (D15) Antes, "19.761" y "19761" eran números distintos. Ahora son el mismo, y también se entiende "1,302" con coma (9860-2024, Los Peumos 19761).
- (D16) Antes, "B-cuatrocientos cinco" y "B-405" no coincidían. Ahora sí (1379-2025).
- (D17) Antes, un pasaje cuyo nombre es un número y que no tiene numeración quedaba en rojo. Ahora sale "Pasaje cincuenta y seis, lote 8, manzana 42" (26166-2018).
- (M2) Antes, dos remates numerados con el mismo mínimo se contaban como uno. Ahora como dos (1297-2023, Quinta Avenida 1437).

**Resultado medido.** En las 20 ediciones del 2 al 21 de Diciembre los rojos bajan de 26 a 6 de 641 avisos leídos. En 33 ediciones y 1.810 avisos, cero de verde a rojo y cero filas que cambien de tabla. Las 22 pruebas terminan bien. Detalle en ciclo3_tanda9/MEDICION_TANDA9.md.

**Corrida real.** 22 de Diciembre de 2026, a la primera, correo a las 5:06. Revisada con el Excel, la captura del día y los registros de Supabase. 0 rojos en 27 avisos leídos (esperados 0 a 2). 1297-2023 y 9860-2024 salieron en Ya informadas con su dirección, como se esperaba. El día repetido con el código anterior a la tanda no logra leer esos dos avisos (9860-2024 queda en rojo y 1297-2023 se cuenta como un solo remate). Ninguna causa cambió de tabla. Tanda cerrada.

**Commits.** 1ac3780 (código) y b5895e8 (documentos), publicados el 21 de Diciembre a las 21:27. Carpeta ciclo3_tanda9.

---

## Ciclo 3, tanda 10. Remates de derechos, avisos pegados y tasación (21 de Diciembre de 2026)

**Qué busca arreglar.** Tres cosas. La decisión de Diego del 21 de Diciembre de descartar del todo los remates de derechos. Los avisos pegados después de "Secretaría.-", que escondían una causa o le quitaban el número al tribunal. Y las 11 causas con "Tasación no encontrada" del 2 al 21 de Diciembre.

**Cambios.**
- (DR1) Antes, un remate del 6,25% de los derechos entraba como cualquier propiedad. Ahora va a Descartadas con ese motivo (26166-2018, 10-2025).
- (CR1) Antes, un aviso que empezaba después de "Secretaría.-" quedaba pegado al anterior (14497-2024 dentro de 3923-2025) y "VIGÉSIMO SÉPTIMO" se perdía (12684-2025 llegó sin número y es del 27° Civil). Ahora se separan.
- (Tasación) Antes, no se leía la torre del aviso, ni el segundo número de la calle, ni el sitio y la manzana. Ahora sí.

**Resultado medido.** DR1 encuentra 13 causas en 786 avisos distintos y ninguna por error. Tasación no encontrada baja de 11 a 5. Las 23 pruebas terminan bien. Detalle en ciclo3_tanda10/MEDICION_TANDA10.md.

**Corrida real.** 22 de Diciembre de 2026, junto con la de la tanda 9. El día repetido con la captura da las mismas 7 tablas que el servidor. 31 avisos cortados, cada uno con un solo rol y su propio encabezado, 3 de partidor y 1 voluntaria bien eliminados. 2 tasaciones pagadas (una por rol impreso y otra por dirección) y 0 no encontradas. Con la tanda y sin ella el día da lo mismo, porque no salió ningún aviso con los formatos que arregla. O sea, no rompió nada, pero sus tres arreglos todavía no se ven actuar en una corrida real. Se confirma cuando salga un remate de derechos, un aviso después de "Secretaría.-" o una causa con torre. Diego decidió publicarla la misma noche que la tanda 9, porque en Diciembre bajó el flujo de avisos y esperar una corrida serviría de poco. Las cifras esperadas y cómo distinguir de cuál tanda viene un problema están en la medición.

**Commits.** Tres de código, uno por historia (tasación, remates de derechos y avisos pegados), y uno de documentos. 545a53f (tasación), 0875f56 (derechos), 919431f (avisos pegados) y 924607d (documentos), publicados el 21 de Diciembre a las 22:09. Carpeta ciclo3_tanda10.

---

## Ciclo 3, tanda 11. Hallazgos de la auditoría integral (23 de Diciembre de 2026)

**Qué busca arreglar.** Las fallas de lectura que encontró la auditoría del 22 y 23 de Diciembre (auditoria_2026-12-22/AUDITORIA.md), con un caso que llegó mal al abogado, 9083-2024.

**Cambios.**
- (U1) Antes, dos departamentos rematados juntos salían como uno y se tasaba solo ese (9083-2024, 912 y 1.114). Ahora llevan una Observación que nombra los dos y no se tasan.
- (F12) Antes, el año de un embargo contaba como dominio (1315-2025). Ahora se salta.
- (F13) Antes, "Año2021" pegado y "CBR Talagante 2020" no se leían. Ahora sí (6415-2024 y 4343-2025 van a Excluidas, 17739-2023 gana su año).
- (G6) Antes, el tribunal se cortaba en el carácter 400 ("Santiag", 12813-2026). Ahora se lee completo, y un juzgado civil de Santiago sin número lleva Observación (12802-2025, 14497-2024).
- (DR2) Antes, "los derechos respecto del departamento" no contaba como remate de derechos (19807-2024). Ahora va a Descartadas.
- (CO1) Antes, una página sin la cornisa en su formato exacto se perdía entera sin aviso. Ahora se lee.
- (CO2) Antes, un cuerpo que no se pudo pedir, o una flecha a una página que no está, salían como "no requieren acción". Ahora cuentan como informe incompleto.
- (RM2) Antes, un juzgado de otra región sin comuna legible se descartaba. Ahora va a la principal con su Observación (decisión de Diego).

**Resultado medido.** En 33 ediciones, 1.787 avisos (819 textos distintos), cambian solo los casos buscados. 0 direcciones, carátulas o colores distintos. U1 encuentra 1 causa y ninguna por error. RM2 no mueve ninguna fila en las 22 ediciones de Diciembre. Las 25 pruebas terminan bien. Detalle en ciclo3_tanda11/MEDICION_TANDA11.md.

**Corrida real.** 24, 25 y 26 de Diciembre, tres días al primer intento (correos a las 5:05, 5:04 y 5:05, vistos en Supabase y Gmail, sin log). El conteo de tasaciones del mes pasó a 26, las 21 pagadas más las 5 del ensayo, como se esperaba. El 27 falló por otra causa, que ya existía antes de la auditoría (ver la ficha de la falla del 27 de Diciembre).

**Commits.** e5ae48f (lectura), e1276e0 (corrida diaria, segunda parte de continuidad) y fe4f904 (documentos), publicados el 23 de Diciembre de 2026 en la tarde. Antes de unir a main se leyó el diario real del día desde la rama tanda11, sin IA ni cobro (ejecución 51429042839).

---

## Ciclo 3, tanda 12. Reglas aprobadas tras la auditoría (23 de Diciembre de 2026)

**Qué busca arreglar.** Los puntos que quedaban en espera de la auditoría, con las respuestas de Diego del 23 de Diciembre.

**Cambios.**
- (DO1) Antes, una propiedad con un dominio anterior a 2019 y otro posterior pasaba sin decir nada (10806-2025, 2018 y 2024). Ahora sigue en la principal y la Observación muestra los años (decisión de Diego).
- (SP1) Antes, el sitio de una población sin calle se eliminaba como terreno (12275-2022, Batuco II). Ahora, si es de la RM o no se sabe la comuna, va a la tabla aparte del final (decisión de Diego). Parcelas, lotes y lo de fuera de la RM se eliminan igual que antes.
- (CO3) Antes, el Juzgado de Letras de Colina figuraba con la Corte de San Miguel. Ahora con la de Santiago (pjud.cl, noticia 136961).

**Resultado medido.** En 33 ediciones, 1.787 avisos, DO1 cambia 1 causa, SP1 cambia 3 y CO3 ninguna. 0 cambios fuera de lo buscado. Las 26 pruebas terminan bien. Detalle en ciclo3_tanda12/MEDICION_TANDA12.md.

**Corrida real.** 24, 25 y 26 de Diciembre, igual que la tanda 11. No se revisó con el log si salió alguno de sus casos.

**Commits.** afe1911 (lectura) y 9816775 (documentos), publicados el 23 de Diciembre de 2026 en la noche.

---

## Falla del 27 de Diciembre de 2026. Una noticia tomada por flecha de clasificados

**Qué pasó.** Los 7 intentos del domingo 27 terminaron en código 1 y no hubo informe. La página B6 traía una entrevista que empieza con "Viene de página B 4". La navegación tomó esa frase por la flecha "AVISOS ECONÓMICOS CLASIFICADOS VIENEN DE PÁGINA", armó un bloque B4-B6 y el programa se cayó con KeyError 'B4', porque el lector solo guardaba las páginas con cornisa o con flecha y B4 no tiene ninguna. El error está completo al final del correo de las 7:06, y la noticia se vio en el sitio del diario.

**Desde cuándo.** El defecto venía del motor original (7996493). El código de antes de la auditoría (e83d6f6) se cae igual. En 33 ediciones guardadas no había salido. La auditoría del 22 y 23 de Diciembre no lo vio, porque partió de capturas ya guardadas, y prueba_entrada.yml terminaba antes de abrir la captura.

**Cambios.**
- (N1) La flecha de entrada cuenta solo pegada a "AVISOS ECONÓMICOS CLASIFICADOS" o justo antes de la cornisa 1616. Las flechas verdaderas guardadas lo cumplen. Una noticia que comparte página con los remates tampoco cuenta.
- (N2) El lector guarda toda página que quede en un bloque.
- (N3) Si aun así falta una página, el programa sigue con las demás y el informe sale como incompleto, en vez de no salir.
- (N4) prueba_entrada.yml ahora también abre la captura y corta los avisos, sin IA y sin cobro.
- (N6) Los caracteres invisibles o rotos del diario se quitan. Uno solo en una carátula habría cortado el Excel (0 casos en 33 ediciones).
- (N5) El correo de falla a Diego empieza con "Qué pasó", con la etapa, el error y el lugar.
- De paso se corrigió una consecuencia de la tanda 11. Una noticia con "Viene de página A 1" habría marcado el informe como incompleto toda la mañana. No alcanzó a pasar.

**Resultado medido.** En 33 ediciones, 1.787 avisos, 0 diferencias en bloques, avisos, colores, alarmas y filas. 400 ediciones al azar con noticias y flechas, ninguna se cae ni pierde una página de remates. 27 pruebas bien. Prueba nueva test_noticia_flecha. Con el domingo 20 real más la noticia, main.py publicado se cae con KeyError B4 y el arreglado da el Excel con 9 causas. Un revisor independiente corrió 4.379 ediciones deformadas sobre la primera versión del arreglo, con 0 caídas.

**Corrida real.** 27 de Diciembre a las 11:49, a mano, para recuperar el día (ejecución 52125359781, log_2026-12-27_recuperado.txt). Código 0. Un solo bloque F6-F7-F8, 26 avisos cortados, 9 partidores, 1 voluntaria y 16 causas, todas con la dirección en verde. 0 nuevas, 7 excluidas por dominio (2020 a 2024), 2 fuera de la RM, 3 ya informadas y 4 terrenos sin calle eliminados. 0 tasaciones. 14 lecturas nuevas de Haiku, USD 0,0057. Correo "sin causas nuevas" a las 11:51. La primera automática fue la del 28 de Diciembre, al primer intento, correo a las 5:05, 10 causas, 1 nueva y 1 tasación (vista en Supabase, Gmail y el Excel, sin log). El log del 27 no dice los roles de los 4 terrenos eliminados.

**Commits.** 6c33a9b (código y prueba) y e69027d (documentos), publicados el 27 de Diciembre de 2026 desde la rama noticia_flecha, después de la prueba de lectura con la edición del día (26 avisos, 16 causas).

**Quedó anotado, sin casos vistos.** Una página de remates que llega vacía en medio de un bloque solo deja una nota ("Hueco") y el informe sale como completo. Si es la única página, sale el código 5. En 33 ediciones no hay ninguna. También dos páginas con el mismo número en un cuerpo, donde se lee solo la última. Van a la próxima tanda, medidas, junto con que el log diga los roles de los terrenos que elimina.

**Agendar_Remates.** Tiene la misma navegación y busca la página igual (motor/procesar_edicion.py, línea 471). También falló el 27. No se modificó desde aquí.

---

## Ciclo 3, tanda 13. Páginas de remates que se pierden en silencio (27 de Diciembre de 2026)

**Qué busca arreglar.** Los dos huecos que vio el revisor de la falla del 27, aprobados por Diego ese día. No hay casos reales, se cierran por prevención.

**Cambios.**
- (PP1) Antes, una página de remates que llegaba vacía o sin su título se perdía y el informe salía como completo. Ahora, si al bloque le falta el comienzo, el final o una hoja del medio, el robot reintenta y en el último intento manda el informe marcado como incompleto.
- (PP2) Antes, con dos páginas del mismo número en un cuerpo se leía solo una. Ahora se leen las dos.
- (PP3) El log dice el rol de cada terreno sin calle que elimina. Antes decía solo cuántos.

**Resultado medido.** Con 75 ediciones y una página dañada a la vez, las pérdidas sin aviso bajan de 221 a 0 (vacía), de 215 a 0 (sin título) y de 157 a 0 (número repetido). 0 ediciones sanas marcadas por error. 0 diferencias en 1.787 avisos. 28 pruebas bien. Prueba nueva test_pagina_perdida. Detalle en ciclo3_tanda13/MEDICION_TANDA13.md.

**Queda sin cubrir.** Una edición con una sola página de remates que llega vacía sale con código 5. Los cuerpos A, E, R y T no se leen.

**Corrida real.** 29 de Diciembre (Supabase, Gmail y Excel, sin log). No pasó. Se esperaba correo al primer intento y el informe salió a las 7:06 como "Puede estar incompleto", por una falsa alarma en la página B14. Esa página traía solo la sección 1611 Judiciales y no le faltaba nada. Peor aún, el programa la leyó como remates (eso viene de la tanda 11) y puso en la principal la 9000-2026, que es una notificación de demanda. Se corrige en la tanda 15.

**Commits.** 32fdeeb (código y pruebas) y 728300b (documentos), publicados el 28 de Diciembre de 2026 en la noche. Antes de unir a main se leyó la edición del día desde la rama tanda13 (ejecución 52411843734, un bloque B7, 13 avisos y 11 causas, sin marcarse como incompleta).

---

## Ciclo 3, tanda 14. Avisos pegados que se perdían sin que nadie se enterara (28 de Diciembre de 2026)

**Qué busca arreglar.** Lo que encontró la ronda de romper a propósito. Un aviso que empieza sin que el programa lo note queda pegado al anterior, y si el anterior se elimina, la causa buena se va con él. Pasó de verdad en Noviembre con 574-2025 (27, 29 y 30) y 10-2025 (2, 4 y 5). Ninguna le servía al abogado.

**Cambios.**
- (R1) Antes, el corte exigía un punto antes del encabezado, y muchos avisos terminan en un correo electrónico. Ahora también reconoce el comienzo por las primeras letras en mayúsculas que imprime el diario.
- (R2) Antes, un partidor, una voluntaria o un aviso de Policía Local, Cobranza, Familia o Trabajo se eliminaba con todo lo que trajera pegado. Ahora, si trae otro remate de un juzgado civil, va a la principal con su Observación.
- (R3) Antes, la regla de los dos roles corría después de los derechos, los terrenos, la tabla aparte y las ya informadas. Ahora corre primero.
- (R5) Antes, "C-11901-24" se leía como el rol 1-1901. Ahora no se lee como otro rol, y cuenta para saber si hay dos avisos pegados.

**Decisión de Diego (28 de Diciembre).** El lote se sigue eliminando, aunque sea de una población. No interesa. Con eso el arreglo R4 de la ronda queda descartado, y 6355-2025 se elimina por regla y no por error.

**Resultado medido.** En 75 ediciones cambian solo 9 causas (el 29 de Diciembre se anotó 10 por error, contando dos veces la 10-2025. Recontado el 31, son 9), todas para bien, y ningún aviso sano se parte. Un partidor que termina en correo pasa de 290 causas perdidas calladas a 6 en unos 1.540 avisos dañados a propósito. 29 pruebas bien. Prueba nueva test_tanda14. Un revisor independiente hizo dos vueltas. En la primera encontró dos daños nuevos y callados del arreglo (un teléfono que se volvía el número del juzgado, y R5 apagando la regla de los dos roles), que se corrigieron. En la segunda, ninguna causa quedó peor que con el código publicado. Detalle en ciclo3_tanda14/MEDICION_TANDA14.md.

**Corrida real.** Pendiente.

**Commits.** f6084ef (código y prueba), 5607703 (ronda de romper y medición) y 1dc52e5 (documentos), publicados el 31 de Diciembre de 2026. Antes de unir a main se leyó la edición real de ese día desde la rama tanda14 (ejecución 52992695328, bloque B11, 21 avisos y 20 causas). El 29 de Diciembre cedió su turno a la tanda 15, por la regla de un cambio de código por noche. El 31 se puso en el disco sobre la tanda 15 y se midió de nuevo. Las mismas 9 causas y 30 pruebas bien.

---

## Ciclo 3, tanda 15. Una notificación que salió como remate (29 de Diciembre de 2026)

**Qué busca arreglar.** Los abogados no encontraron en Remates la 9000-2026 (29° Civil, BCI, Lo Espejo). No es un remate. Es la notificación de una demanda, impresa en la página B14, sección 1611 Judiciales. Diego lo calificó de gravísimo, está prohibido inventar remates.

**Causa raíz.** La sección Judiciales empezó en B12, siguió en B13 y B14 y terminó en C7, donde recién empieza la 1616. B13 trae la flecha "MÁS AVISOS EN PÁGINA B14", el programa la siguió y, como B14 no tenía el título 1616, la leyó entera "por las dudas" (tanda 11, 23 de Diciembre). La misma página sin título hizo saltar la alarma de la tanda 13. De B14 salieron tres avisos falsos, la 9000-2026 en la principal (y tasada), Miguel Ángel 932 en Sin rol y la 6554-2025 en Excluidas. De C7 no faltó ningún remate, comparado a mano con el diario.

**Cambios.**
- (JU1) Antes, una página a la que llevaba una flecha se leía entera aunque fuera de otra sección. Ahora, si trae solo otras secciones, no se lee y no marca el informe como incompleto. Si trae cualquier huella de un remate de propiedades, se lee y se avisa como antes.
- (JU2) Antes, una notificación impresa por error dentro de la 1616 salía en la principal (2378-2024, edición del 6 de Octubre, anterior al robot). Ahora va a Descartadas con el motivo "No es un remate".

**Resultado medido.** En 75 ediciones (321 páginas) no había ningún caso como el de hoy. Cambia una sola causa, la 2378-2024. Con el título 1616 borrado a propósito en cada página, 0 pérdidas sin aviso. 29 pruebas bien. La prueba nueva test_tanda15 nota los 11 cambios que se le hicieron al código para engañarla. La primera versión del arreglo habría fallado con la B14 real, porque tomaba un "EXTRACTO. 28° JUZGADO" por huella de remate. Se vio al comprobarla contra el diario y se corrigió. Detalle en ciclo3_tanda15/MEDICION_TANDA15.md.

**Queda sin cubrir.** En 19 de 66 zonas de Judiciales guardadas hay palabras de remate. Si una página así queda sola tras una flecha, se lee y el informe sale como incompleto. Sus notificaciones van a Descartadas, pero una que hable de un remate con fecha podría pasar.

**Corrida real.** 30 y 31 de Diciembre. Pasó. Las dos salieron al primer intento, a las 5:05 (Supabase, Gmail y Excel, sin log), sin "Puede estar incompleto" y sin la 9000-2026 en ninguna tabla. Se compararon con el diario leído en el visor, un solo bloque B11 cada día. Todos los roles impresos están en el Excel o tienen su regla. Los dos que no aparecen el 31 son terrenos rurales eliminados (9818-2021 de Gorbea y 14916-2023 de La Serena). Ninguna fila es un remate falso. La regla "No es un remate" todavía no se ha usado en una corrida real.

**Commits.** 85eb895 (código y prueba) y 46366da (documentos), publicados el 29 de Diciembre de 2026. Antes de unir a main se leyó la edición real de ese día desde la rama tanda15 (ejecución 52538226439). Bloque C7, 13 avisos, 12 causas, B14 anotada como 1611 Judiciales y no leída, sin marcarse como incompleta. Por decisión de Diego los archivos van sin el nombre ni el domicilio de la persona demandada.

---

## Ciclo 3, tanda 16. Nada ante un árbitro sale en el Excel (31 de Diciembre de 2026)

**Qué busca arreglar.** "Olivero con Oliveros", un remate ante un tribunal arbitral, salía en Sin rol. Diego decidió que no salga nada de eso. Los de "juez árbitro" ya se eliminaban desde Octubre.

**Cambio.**
- (AR1) Antes, el árbitro se buscaba solo al comienzo del aviso y no se reconocía "TRIBUNAL ARBITRAL". Ahora se busca en todo el aviso. Si nombra además un juzgado que no sea el que designó al árbitro, no se elimina por esto, porque puede ser una causa civil con otro aviso pegado detrás.

**Resultado medido.** En 75 ediciones dejan de salir 3 avisos distintos, los tres ante árbitro. Olivero con Oliveros, Fuenzalida Urrejola 1077 (La Cisterna, 14 al 17 de Diciembre, en Sin rol) y 4079-2023 (18 de Octubre, en la principal). Nada más cambia. En 4.220 combinaciones de una causa civil con un aviso arbitral pegado detrás, 0 eliminadas por la regla. 31 pruebas bien. Prueba nueva test_tanda16.

**Corrida real.** Pendiente.

**Commits.** 0761e04 (código y prueba) y f2a49eb (documentos), publicados el 31 de Diciembre de 2026. La primera prueba en GitHub falló al iniciar sesión en el diario (52994900200, no se sabe la causa) y la repetición salió bien (52996268990, bloque B11, 21 avisos y 20 causas).

---

## Falla del 1 de Enero de 2027. Una ventana del diario tapaba el botón para iniciar sesión

**Qué pasó.** Los 7 intentos terminaron en código 3, "no se pudo leer el diario". La edición estaba publicada y se abría bien desde el Chrome de Diego (cuerpos A, B y C, 26 páginas).

**No se perdió ningún remate.** La edición del 1 de Enero no trae clasificados. Se leyeron las 26 páginas en el visor y ninguna tiene la sección 1616, la 1611 ni la palabra remate. Las dos sin texto (B6 y B8) son publicidad a página completa. Con el lector sano, ese día tocaba el aviso de "no aparece la sección 1616".

**Causa raíz.** El diario abrió la ventana "Cortesía para suscriptores papel" (modal_freeEdition) encima de la portada y tapó el botón "Iniciar Sesión". Los 7 registros dicen "Locator.click: Timeout 30000ms exceeded". El robot no llegó a escribir la clave. Se reprodujo el mismo día en el sitio real, sin iniciar sesión, y la ventana salía también en la edición del 31.

**La otra falla, la del 31.** Ese día a las 12:57 el mensaje fue "Timeout 28869ms exceeded". Después de poner la clave, el lector esperaba que la página cargara por completo. Es distinta de la del 1 de Enero y también se arregla aquí (CL1 y CL2). La primera versión de esta ficha las daba por la misma, con 90% de confianza y sin haber leído el registro. Claude Code lo comprobó antes de publicar y se detuvo.

**Cambios.** (motor/lector_mercurio.py)
- (CL3) La ventana de cortesía se oculta en cada página antes de que aparezca. No se llena ni se aprieta nada de ella. Prueba nueva test_ventana_tapa. En el sitio real, sin el cambio el clic falla, y con él se llega hasta el botón de entrar (sin escribir la clave ni apretarlo).
- (CL4) CL3 oculta esa ventana por su nombre. En el laboratorio, otra ventana cualquiera tapaba el botón igual y el robot fallaba de nuevo. Ahora, si algo tapa "Iniciar Sesión", "Entrar" o el botón HD, el robot lo aprieta directo. Prueba antes sin apretar, para no enviar nunca la clave dos veces.
- (CL1) Antes, el inicio de sesión exigía la carga completa. Ahora basta con que el diario responda y llegue el texto, y se espera hasta 10 segundos a que aparezca la cuenta. Una clave mala se sigue avisando.
- (CL2) Antes, cada página del diario también esperaba la carga completa. Ahora se lee apenas está su texto.

**Resultado medido.** Diario falso con Chromium de verdad. Pieza pegada en el login, en las páginas, en ambas, y un programa de publicidad que frena toda la página. El lector publicado falla a los 34 segundos, como el 31, y el nuevo lee las 4. Prueba test_carga_lenta. Con la ventana, 34 pruebas bien con todo lo que hay en el disco (tanda 17 incluida). El laboratorio está en falla_2027-01-01/lab_carga.py.

CL4, con el mismo diario falso. Ventana desconocida al abrir, a mitad del login y sobre el botón HD. Lo publicado en 43b0055 falla en las tres y el nuevo lee bien, con un solo envío de la clave en cada caso. 34 pruebas bien en el disco.

**Lección.** El correo de falla no trae el mensaje del error, solo el final del registro. Antes de dar una causa hay que leer el registro del mismo día, aunque otra falla parecida calce en los tiempos.

**Corrida real.** Pendiente, la del 2 de Enero a las 5:03.

**Commits.** 14b67bf (CL1 a CL3 y pruebas) y 43b0055 (documentos), publicados el 1 de Enero de 2027. Antes de unir a main se leyeron con la cuenta las ediciones del 31 (53164520467, B11, 21 avisos y 20 causas) y del 1 (53164725833, 18 páginas y ningún bloque). CL4, f661389 (código, prueba y laboratorio) y 68cc2d1 (documentos), el mismo día. Con la cuenta y la edición del 31 dio B11, 21 avisos y 20 causas (53176481947). Ese día no salió ninguna ventana desconocida, así que apretar directo solo está probado en el diario falso.

---

## Ciclo 3, tanda 17. Direcciones bien leídas que se botaban por una palabra (31 de Diciembre de 2026)

**Qué busca arreglar.** La 11737-2024 salió sin dirección el 30 de Diciembre. La IA la leyó bien las dos veces. Una lectura dijo "departamento 1617" y la otra "N° 1617 del 16 piso", y el código las tomó por distintas.

**Cambio.**
- (PU1) Antes, si las dos lecturas usaban otra palabra para la unidad, no había dirección. Ahora, si coinciden la calle, el número, la comuna y el número de la unidad con su letra, y al menos una palabra es genérica (unidad, vivienda o solo N°), vale. Queda la palabra más precisa que esté impresa. Si el aviso no dice si es casa o departamento, queda solo el número. No se inventa la palabra.

**Resultado medido.** En 1.798 avisos distintos con lectura guardada, los que quedan sin dirección comprobada bajan de 52 a 44 (11266-2023, 4846-2026, 2140-2019, 19929-2024, 10355-2024, 1097-2024, 15663-2025 y 11737-2024). Los 8 revisados contra el texto del aviso. Las 1.742 direcciones que ya salían no cambian. Con cerca de 12.000 lecturas dañadas a propósito, un número de unidad distinto nunca pasa como bueno. 32 pruebas bien. Prueba nueva test_tanda17. La prueba encontró un hueco en la primera versión ("A1617" pasaba por "N° 1617"), que se cerró.

**Costo.** No consulta más a la IA. Cada dirección rescatada que llegue a la principal se tasa en inciti como cualquier otra.

**Corrida real.** Pendiente.

**Commits.** b6f7ec1, publicado el 1 de Enero de 2027. Diego decidió publicarla ese día, sin esperar la corrida del 2, que así estrena juntas las tandas 14, 16 y 17 y el arreglo del inicio de sesión. Si algo sale raro, se distingue así. Un aviso que falta o sobra es de la 14 o la 16, una dirección equivocada es de la 17, y un código 3 es del inicio de sesión.

---

## Ciclo 3, tanda 18, y columna Carta (1 de Enero de 2027)

**Qué busca.** Que la 9747-2025 deje de decir "departamento N 3 123", y que cada causa traiga la carta para el demandado lista para descargar.

**Cambios.**
- (G3) Antes "departamento N 3 123" se leía tal cual y como el departamento 3. Ahora es "departamento N° 123". Vale solo con la N sin su signo y otro número de dos o más cifras detrás.
- (CA1) Columna Carta en el Excel, con motor/carta.py. La fecha del remate y el nombre del demandado salen del aviso por código. El lector de fechas que ya existía acertaba 214 de 230, porque a veces tomaba una fecha antigua o el plazo de la garantía.

**Resultado medido.** En 33 ediciones y 1.773 avisos, todas las tablas quedan iguales salvo la dirección de la 9747-2025. Fecha del remate, 229 de 230 avisos distintos de Diciembre, y el que falta es un error de tipeo del diario (4249-2018, publicado en 2026 para el 29 de Diciembre de 2025). Nombre completo, 85 de 199 personas. 36 pruebas.

**Costo.** Ninguno. No llama a la IA ni a inciti.

**Si algo sale mal, el síntoma sería** "No se pudo crear la carta" en la celda, o el enlace que no abre. El informe sale igual.

**Corrida real.** Pendiente, la del 2 de Enero a las 5:03.

**Commits.** 2817281 (tanda 18), b601c40 (columna Carta), 339ad47 (módulo 4) y 89058b1 (documentos), publicados el 1 de Enero de 2027. Ensayos 53203519417 (21 de Diciembre, 2 cartas) y 53203752206 (22 de Diciembre, 1 carta y 1 empresa), sin fallas y sin cobro. Diego descargó una carta desde el enlace.

---

## En espera

- (31 de Diciembre de 2026) 11737-2024 salió sin dirección el 30. El aviso la trae, pero el diario imprimió "ubicado en N° 1617 del 16 piso, del Edificio Independencia Park, con acceso por calle Leonor Cepeda N° 952", sin la palabra departamento. Falta ver qué respondió la IA y por qué el código no lo pudo comprobar. Con la captura del 30. Encontrado y corregido el mismo día. Tanda 17.
- (31 de Diciembre de 2026) "REMATE TRIBUNAL ARBITRAL Marcelo Chandia Peña" sale en Sin rol (Olivero con Oliveros, 30 y 31 de Diciembre, y 5 días desde el 22 de Octubre). Es un remate real ante árbitro. Los de juez árbitro se eliminan por decisión de Diego del 17 de Octubre, y este se escapa porque no dice "juez árbitro". Decidido el mismo día, no sale nada de árbitros. Tanda 16.

Cuatro detalles vistos el 22 de Diciembre de 2026, medidos en 813 avisos distintos de 33 ediciones. No se arreglan por ahora, por ser muy pocos y sin daño en el Excel.

- Corregido el 1 de Enero de 2027, tanda 18. "N 3 123" por N° 123 en el departamento, el diario imprimió el ° como 3 (9747-2025, 1 causa). Es la misma falla del diario de G1 y G2. Haría fallar la búsqueda en inciti si la comuna se tasara, y Las Condes no se tasa.
- Una calle que se llama "Oficina" (Oficina Lastenia, 10393-2025, y Oficina Lina, 5158 del 6 de Octubre, 2 causas) hace que la causa se tome por oficina. Las dos son de Antofagasta, fuera de la RM.
- El diario escribió el rol de avalúo en lugar del número del departamento (1297-2023, "departamento 5755-133" es el 1003, 1 causa).
- 784-2024 es una casa en condominio y se tasó como departamento (1 de 21 tasaciones pagadas en Diciembre). El valor lo calcula inciti, pero el tipo se lo manda el programa (tipo_sii en motor/tasacion.py, sin m² de terreno manda "departamento"). inciti exige los m² de terreno para tasar una casa y el SII no los trae para esta. Diego no quiere abrir este tema (22 de Diciembre), se deja como está.

De la auditoría integral no queda nada en espera. Dominio con dos años, sitios de población y Corte de Colina entraron a la tanda 12. Descartado, tasar de nuevo si la causa vuelve con otra propiedad (0 casos en 489 causas repetidas, y Diego lo encontró extraño), y nuda propiedad y usufructo (0 casos en 49 páginas de remates).

Nota anterior. Nada por ahora. F11, M1, G4 y G5 entraron a la tanda 7 por decisión de Diego del 14 de Noviembre. Texto anterior, que queda como registro.

Inscripción toda en palabras (F11, 7170-2026). Dos mínimos de 28-2025, con la causa raíz ya encontrada el 13 de Noviembre (los lotes van con "I.-" y "II.-" y números en palabras, y el código solo asigna un mínimo a un inmueble con número en cifras). Dos formas del tribunal que el código no lee, "JUZGADO DE CIVIL" (3127-2024) y "DÉCIMO SÉPTIMO CIVIL" sin la palabra Juzgado (1455-2023). La tercera, el tribunal nombrado solo al final (6458-2022), salió de la espera y va en la tanda 6.
