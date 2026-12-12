# Registro PJUD del 4 de diciembre del 2026

Tarea programada de la Deuda del PJUD (instrucciones versión 7), corrida en el PC de Diego (pruebas). Una sola corrida en el día.

## Paso 1. Informe del robot
- Correo encontrado: "El Mercurio, viernes 4 de diciembre del 2026 SIN PJUD (posee inciti)", recibido 08:05 UTC (05:05 Chile). Un solo correo del día.
- Texto: "Trae 1 causa(s) nueva(s) y 1 aviso(s) sin rol para revisar". N = 1.
- Adjunto: "Reporte 4 de diciembre del 2026.xlsx" (8.668 bytes). No viene incompleto.

## Paso 2. Lista de causas
- Tabla principal: 1 causa (C-7072-2024, 3° Juzgado Civil de Santiago, Corte Santiago). Calza con N = 1.

## Tabla por causa

| Rol | Tribunal | Procedimiento | Documento | Deuda UF | Deuda CLP | Otros créditos | CAPTCHA |
|---|---|---|---|---|---|---|---|
| C-7072-2024 | 3° Juzgado Civil de Santiago | Ejecutivo Obligación de Dar | Mandamiento folio 1 (29 de abril del 2024), cuaderno 2 Apremio | vacía | 275000000 | $79.701.510 capital, folio 90 (hace valer créditos) | No |

## Tiempos (reloj de la página del PJUD salvo donde se indica)
- Inicio de la tarea (reloj de la sesión, hora de Chile): 12:16:32.
- Mensaje 5 enviado: 12:16 aprox. (reloj de la sesión).
- Paso 3. Portada cargada. Sin aviso semanal. Primer clic en Consulta causas no entró (seguía en /home/index.php a las 12:16:59). Segundo clic, /indexN.php a las 12:17:06. Ancho del marco 1568. pjud_pagina.js cargado ("cargado").
- C-7072-2024, pasos de pjudCausa: form 12:17:38, corte 90, buscar 12:17:46, resultado 12:17:52 (6,03 s), detalle 12:17:58 (6,04 s), apremio 12:18:00 (2,01 s). Estado devuelto SIN_MANDAMIENTO con filas 0.
- Captura del detalle: la tabla del cuaderno de apremio seguía cargando (ícono de espera). Espera de 4 s. A las 12:18:08 la tabla tenía 288 filas (111 folios distintos). Se aplicó a mano la misma lógica del script (12:18:17): 1 mandamiento (folio 1, 29/04/2024), 0 rectificaciones, otros = Tenga presente folios 101 (27/10/2026) y 90 (09/10/2026). Cuadernos: 1 Principal, 2 Apremio Ejecutivo Obligación de Dar, 3 Incidente Nulidad de lo Obrado, 4 Incidente General. Sin cuadernos de tercería ni acumulación.
- PDF folio 1 Mandamiento: pjudClic 12:18:20 [117,654], abierto docuS.php. Texto: "Santiago, veintinueve de Abril de dos mil veinticuatro", "para que pague a BANCO BICE S.A, la suma de $ 275.000.000.-, más intereses y costas". Confirmado con zoom. Firma de la jueza el veintinueve de abril de dos mil veinticuatro (igual al texto). Cerrado 12:18:39.
- PDF folio 101 Tenga presente: pjudClic 12:18:39 [117,375], abierto docuN.php (tardó unos 5 s en tener título). Es "Solicita reducción del mínimo (art. 499); primer otrosí modifica bases (mínimo 8.312 UF); segundo otrosí nuevo día y hora; tercer otrosí periódicos". No es crédito. No va al Excel. Cerrado 12:18:58.
- PDF folio 90 Tenga presente: pjudClic 12:18:59 [117,375], abierto docuN.php. "EN LO PRINCIPAL: Hace valer créditos que señala, para efectos que indica". Leído entero, 3 páginas. Pagaré N° 4331115 FOGAPE de Banco Bice, valor inicial $200.000.000 en 48 cuotas; se hace exigible el total de la obligación insoluta, $79.701.510 por concepto de capital (cifra confirmada con zoom). En el petitorio aparece escrito "$$79.701.510.-" (doble signo, la cifra misma es igual), más intereses penales y costas. Segundo otrosí, tener a la vista los documentos en causa Rol C-6956-2024 del 29° Juzgado Civil de Santiago. Firmado 09.10.2026. Cerrado 12:19:31.
- Sin CAPTCHA ni bloqueo en toda la corrida (comprobado a las 12:19:31).
- Pestaña del PJUD cerrada a las 12:19 aprox.
- Paso 5. Copia del correo y resultados.json en corridas/2026-12-04. excel_deuda.py: "Tabla principal 1 causas. Llenas 1. Sin revisar 0." Sin ATENCIÓN. Salida en INFORMES_REPORTES/Reporte 4 de diciembre del 2026 INCITI + PJUD.xlsx (no existía antes).
- Paso 6. Correo final enviado a dnr.fernando2026@gmail.com, asunto "PRUEBA 4 de diciembre del 2026 INCITI + PJUD", adjunto sha256 938d701cf5afd7cb61af04e023bc6b280a1432fa827cef1bb89cbc4869e75a2b. Id de mensaje 1a241a40e1d75e19.
- Fin de la tarea (reloj de la sesión, hora de Chile): 12:21 aprox. Trabajo en el PJUD, 12:16:59 a 12:19:31, unos 2 minutos y medio.

## Dónde las instrucciones no alcanzaron
1. pjudCausa devolvió SIN_MANDAMIENTO con filas 0 porque leyó la tabla del cuaderno de apremio mientras todavía cargaba. El script espera solo a que desaparezca la palabra "Cargando", pero esta vez la espera era un ícono (sin esa palabra). La tabla 4a dice "sacar captura y observación con lo que se ve", pero lo que se veía era la carga. Se esperó 4 s, se comprobó que la tabla ya tenía filas y se aplicó a mano la misma lógica del script (mandamientos, rectificaciones, elegirOtros) con javascript_tool. Sugerencia: que pjudCausa espere a que la tabla tenga filas (o a que no haya ícono de carga) y devuelva un estado distinto si sigue vacía.
2. El escrito del folio 90 dice en su encabezado "autos de ley de bancos", pero el PJUD muestra el procedimiento como Ejecutivo Obligación de Dar. Se siguió lo que muestra el PJUD (mandamiento del apremio). No se anotó en el Excel.
3. Redacción de Otros créditos: el escrito trae el monto en lo principal y pide en el segundo otrosí tener a la vista documentos de la causa C-6956-2024 del 29° Civil. Las instrucciones dicen anotar "el rol y el tribunal del otro juicio si los dice". El escrito no dice que el crédito venga de ese juicio, solo que los documentos están ahí, así que se citó tal cual en su parte ("Segundo otrosí, pide tener a la vista los documentos en ..."), sin interpretarlo.
4. El doble signo "$$79.701.510" del petitorio no se trató como cifra mal escrita, porque la cifra es idéntica a la del cuerpo del escrito.
5. pjud_pagina.js se cargó con el mismo código del archivo, sin los comentarios (la lógica es la misma).
6. La causa es de Las Condes y el robot dice "No se tasa en esta comuna". Igual se revisó, porque la tarea se ejecutó y las instrucciones no excluyen causas por comuna.
