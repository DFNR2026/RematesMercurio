# Reporte de la prueba V2a del procedimiento PJUD, 27 de noviembre del 2026

Ejecutada por Claude, en una tarea programada en la nube vinculada al PC de Diego. Diego estuvo presente. Todas las horas son de Chile.

## Horas

| Hito | Hora |
|---|---|
| Inicio de la tarea | 15:31:49 |
| Fin de la parte A (mensaje a Diego) | 15:32:09, el mensaje salió alrededor de las 15:32 |
| Llegó el "sigue" | 15:43:45 |
| Entrada a indexN.php (primer clic, sin repetir) | 15:44:34 |
| pjud_pagina.js cargado | alrededor de las 15:44:50 (antes de 15:45:06) |
| Fin de la tercera causa (pestaña del PDF cerrada) | 15:46:52 |
| Copia del Excel creada con excel_deuda.py | alrededor de las 15:47:15 |
| Fin de la tarea (este reporte) | alrededor de las 15:48 |

Desde el "sigue" hasta el fin del PJUD pasaron unos 3 minutos y 7 segundos. Las 3 causas, desde la primera búsqueda hasta el último PDF cerrado, tomaron 1 minuto y 46 segundos (15:45:06 a 15:46:52), unos 35 segundos por causa.

## Herramientas disponibles

- Conector de Gmail: sí (search_threads, get_thread y download_gmail_attachment).
- Claude in Chrome (mcp__claude-in-chrome__*): sí, diferidas y cargadas con ToolSearch. Se usaron tabs_context_mcp, navigate, computer, javascript_tool y tabs_close_mcp.
- PC (mcp__remote-devices__*): sí. Al empezar estaban "conectando". Después aparecieron device_list_dir, device_stage_files, device_request_folder_access y device_request_delete_permission ya cargadas. Quedaron diferidas device_bash, device_commit_files, get_device_info, Filesystem__*, el navegador integrado (Claude_Browser__*) y el control del escritorio (computer_*).
- También estaban Supabase, Google Drive y la memoria. No se usaron.

## Parte A

- Correo "Remates El Mercurio, viernes 27 de noviembre del 2026", enviado a las 05:06 de Chile (08:06:51 UTC). Dice "Trae 3 causa(s) nueva(s)".
- Adjunto "Reporte 27 de noviembre del 2026.xlsx", de 10.809 bytes, md5 39bc45aade8796d8f5fd21df2145e168.
- Hoja Remates. La tabla principal va de la fila 2 a la 4 y la fila 5 ya no trae ROL. Son 3 causas, igual que el correo.

## Resultado por causa

| # | Rol | Tribunal | Procedimiento | Etapa | Documento abierto | Deuda UF | Deuda CLP | CAPTCHA |
|---|---|---|---|---|---|---|---|---|
| 1 | C-6743-2024 | 6° Juzgado Civil de Santiago | Ejecutivo Obligación de Dar | 2 Excepciones | Mandamiento, folio 1, 13/05/2024, cuaderno 2 Apremio | 2632.9715 | 97609651 | no |
| 2 | C-8207-2023 | 20° Juzgado Civil de Santiago | Ejecutivo Obligación de Dar | 2 Excepciones | Mandamiento, folio 1, 02/06/2023, cuaderno 2 Apremio | 2700.5334 | 97185851 | no |
| 3 | C-4260-2024 | 2° Juzgado de Letras de San Bernardo | Ejecutivo Obligación de Dar | 8 Terminada | Mandamiento, folio 1, 29/01/2025, cuaderno 2 Apremio | 2527.1924 | 94387274 | no |

Ninguna causa tuvo rectificación (comparar vino null en las tres). Ningún tribunal salió aproximado.

Control de la UF (pesos divididos por UF):
1. 37.072,05, al 28 de marzo del 2024. Calza (la UF de esa fecha andaba por 37.000).
2. 35.987,65, al 18 de mayo del 2023. Calza.
3. 37.348,67, al 16 de mayo del 2024. Calza.
Ningún documento citaba el valor de la UF, así que se usó el rango de 30.000 a 45.000.

Observaciones que quedaron en el Excel:
1. "Mandamiento del 13 de mayo del 2024 (folio 1, cuaderno de apremio). Los pesos son al 28 de marzo del 2024, más intereses y costas."
2. "Mandamiento del 2 de junio del 2023 (folio 1, cuaderno de apremio). Los pesos son al 18 de mayo del 2023, más intereses y costas."
3. "Mandamiento del 29 de enero del 2025 (folio 1, cuaderno de apremio). El texto del mandamiento lleva fecha 3 de enero del 2025. Los pesos son al 16 de mayo del 2024, más intereses, reajustes y costas. En el Poder Judicial la causa figura en la etapa Terminada."

## Tiempos por causa (reloj de la página, es-CL)

| Causa | form | buscar | resultado | detalle | apremio | pjudClic | PDF cerrado | Total aprox. |
|---|---|---|---|---|---|---|---|---|
| 6743-2024 | 15:45:06 | 15:45:14 | 15:45:16 (2,0 s) | 15:45:18 (1,5 s) | 15:45:20 (2,0 s) | 15:45:22 | antes de 15:45:41 | unos 35 s |
| 8207-2023 | 15:45:42 | 15:45:45 | 15:45:47 (2,0 s) | 15:45:48 (1,5 s) | 15:45:50 (2,0 s) | 15:45:53 | antes de 15:46:14 | unos 33 s |
| 4260-2024 | 15:46:14 | 15:46:20 | 15:46:22 (2,0 s) | 15:46:24 (2,5 s) | 15:46:26 (2,0 s) | 15:46:30 | 15:46:52 | unos 38 s |

En la causa 1 el formulario tardó 8 segundos (cambio de Corte a 90 incluido). En la 3 tardó 6 segundos (cambio de Corte a 91). En la 2 la Corte ya estaba puesta y tardó 3 segundos.
Las horas de apertura y cierre de cada PDF no se sacaron del reloj de la página, solo la hora de pjudClic y la del cierre de la última causa. Ver los puntos débiles más abajo.

## Salida de excel_deuda.py

```
Tabla principal 3 causas. Llenas 3. Sin revisar 0.
```
El código de salida fue 0 y no hubo ATENCIÓN. La entrada fue una copia del adjunto del correo ("Reporte 27 de noviembre del 2026 (correo V2a).xlsx", en esta carpeta). Su md5 fue el mismo antes y después, así que no se modificó.
La salida es D:\Mercurio\INFORMES_REPORTES\Reporte 27 de noviembre del 2026 (V2a con Deuda).xlsx. Antes de escribirla se comprobó que no existía. Los archivos que ya estaban en esa carpeta ("(con Deuda)" y "(desde Gmail)" del 27 de noviembre) no se tocaron.

Archivos que quedaron en esta carpeta: resultados.json, salida_excel_deuda.txt, la copia del Excel del correo y este reporte.

## Permisos y aprobaciones

- Se pidió una vez acceso a la carpeta D:\Mercurio (device_request_folder_access) para poder correr el script y escribir el Excel. Diego lo aprobó al tiro. Hizo falta porque device_bash respondió "No folders are connected". Las herramientas Filesystem leían D:\ sin ese permiso.
- No se pidió ninguna otra aprobación. No hubo CAPTCHA ni página de rechazo. No se abrió Litigantes, no se descargó ningún PDF y no se mandó ni se redactó ningún correo.

## Dónde las instrucciones no alcanzaron o hubo que adivinar

1. **Fecha del mandamiento cuando el texto y el PJUD no calzan (causa 4260-2024).** La tabla del PJUD y la firma dicen 29 de enero del 2025, pero el texto dice "San Bernardo 03 de enero de 2025". Las instrucciones piden "la fecha del documento" y no dicen cuál usar. Usé la del PJUD y agregué la del texto en la observación.
2. **Etapa "Terminada" (causa 4260-2024).** Las instrucciones no dicen qué hacer cuando la causa figura terminada en el PJUD, aunque el diario la publique para remate. Lo agregué a la observación porque es un dato verificado y le sirve al abogado, pero no está en los modelos de 4e. Diego tiene que decidir si se queda.
3. **"Mensaje 5 al abogado" en esta prueba.** El paso 2 de "Lo que tiene que estar disponible" manda avisar al empezar. Se lo mandé a Diego en el chat (tuteado) porque en esta prueba no hay abogado.
4. **Lugar donde corre excel_deuda.py y el Excel de entrada.** Las instrucciones dicen "Ejecutar python excel_deuda.py" sin decir dónde. El adjunto se baja en la nube y el script está en el PC. Subí el adjunto a la carpeta del registro y corrí el script en la consola del PC (device_bash), que exige tener la carpeta conectada (ver Permisos). En el PC del abogado esto va a pedir el mismo permiso.
5. **Pasos 3.1 y 4c.4 con navigate.** navigate usó la pestaña que ya había creado tabs_context_mcp, así que no hubo pestaña de más.
6. **El PDF todavía cargando.** En la causa 2, tabs_context_mcp justo después del clic mostró la pestaña nueva sin título ni URL. Esperé 2 segundos antes de la captura. Las instrucciones no dicen que hay que esperar.
7. **Registro de tiempos de 4f.** Las instrucciones piden la hora "en que se pidió cada PDF" con el reloj de la página. Saqué la hora con pjudClic justo antes del clic, pero no la del cierre de cada PDF en las causas 1 y 2. Faltaría un paso explícito de "hora al cerrar el PDF".
8. **Nombre y lugar del registro.** El paso 6.2 manda guardar registro_pjud_AAAA-MM-DD.md en la carpeta de registros. En esta prueba la tarea mandaba usar v2a_27nov y este REPORTE_V2A.md lo reemplaza. No se creó registro_pjud_2026-11-27.md ni se tocó BITACORA_PJUD.md.
9. **Observación cuando vienen las dos monedas y no hay rectificación.** El modelo 1 es solo para pesos y el 2 trae rectificación, y no hay un modelo para "UF y pesos, sin rectificación". Armé la observación siguiendo el ejemplo de la causa 12810-2022 de ejemplo_resultados_26nov.json.
10. **Coincidencia con un ejemplo de las instrucciones.** La causa 4260-2024 trae exactamente la fila de 4d ("$94.387.274 equivalente a 2.527,1924 Unidades de Fomento, calculadas al 16 de mayo del 2024"). Es decir, ya se había revisado en una prueba anterior. La lectura salió igual.
