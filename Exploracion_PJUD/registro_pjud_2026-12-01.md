# Registro PJUD, 1 de diciembre del 2026

Tarea programada (ejecución manual) en el PC de Diego, siguiendo INSTRUCCIONES_PJUD.md versión 4.
Inicio 11:15:40, fin 11:18 (hora de Chile). Duración total cerca de 2 minutos y medio.

## Resumen

- Correo: "Remates El Mercurio, martes 1 de diciembre del 2026", enviado 05:06 (08:06 UTC). Texto: "Trae 1 causa(s) nueva(s)". N = 1.
- Tabla principal de la hoja Remates: 1 causa. Calza con N.
- Con monto: 1 (solo UF). Sin monto: 0.
- CAPTCHA: no. Bloqueo: no.
- Copia con Deuda: D:\Mercurio\INFORMES_REPORTES\Reporte 1 de diciembre del 2026 (con Deuda).xlsx (no existía antes).
- Copia del adjunto y resultados.json: D:\Mercurio\Exploracion_PJUD\v3_01dic\
- Salida de excel_deuda.py: "Tabla principal 1 causas. Llenas 1. Sin revisar 0." (sin ATENCIÓN).
- No se entregó nada ni se mandó o redactó correo (entrega por decidir).

## Tabla por causa

| Rol | Tribunal | Procedimiento | Documento | Deuda UF | Deuda CLP | CAPTCHA |
|---|---|---|---|---|---|---|
| C-4438-2025 | 5° Juzgado Civil de Santiago (PJUD: 5º Juzgado Civil de Santiago, exacto) | Ejecutivo Obligación de Dar | Mandamiento folio 1, cuaderno Apremio, 07/04/2025 | 1007.2768 | vacía | No |

Observación puesta: "Mandamiento del 7 de abril del 2025 (folio 1, cuaderno de apremio). El monto viene en UF. El documento también trae una cifra en pesos al 25 de marzo del 2025, pero está escrita incompleta ("$39.146.87."), así que no se anotó. Conviene revisarla en el documento. Más intereses y costas."

Detalle: 23 filas en Apremio, 1 mandamiento, 0 rectificaciones, sin comparar. Cuadernos: 1 Principal, 2 Apremio Ejecutivo Obligación de Dar. Etapa no se informa (regla del 27 de noviembre).

## Tiempos (reloj de la página del PJUD salvo donde se indica)

| Paso | Hora |
|---|---|
| Inicio de la tarea (reloj de la nube, hora de Chile) | 11:15:40 |
| Paso 1 Gmail (búsqueda, hilo, adjunto) | 11:15:40 a 11:16 aprox. |
| Paso 2 lista de causas | 11:16 aprox. |
| Paso 3 mensaje 5, portada, aviso cerrado, Consulta causas, /indexN.php en el primer clic, script cargado | 11:16 a 11:16:43 aprox. |
| pjudCausa form | 11:16:44 |
| corte 90 | entre 11:16:44 y 11:16:52 |
| buscar | 11:16:52 |
| resultado | 11:16:53 (0,5 s) |
| detalle | 11:16:54 (1,0 s) |
| apremio | 11:16:56 (2,0 s) |
| Pedido del PDF folio 1 (pjudClic devolvió [118,654], ANCHO 1568) | 11:16:58 |
| PDF abierto en docuS.php, leído con captura y zoom, pestaña cerrada | 11:17:18 |
| Paso 5 resultados.json, copia al PC, excel_deuda.py | 11:17:18 a 11:17:38 |
| Paso 6 registro | 11:17:38 a 11:18 aprox. |

Monto leído en el PDF (1 página): "la cantidad de 1.007,2768 U.F., en su equivalente en pesos al día 25 de marzo de 2025, a la suma de $39.146.87., más intereses y costas." Confirmado con dos zoom.

## Dónde las instrucciones no alcanzaron

1. Cifra en pesos mal escrita en el propio documento. El mandamiento dice "$39.146.87." (dos grupos de miles y una cifra de dos dígitos, con punto final). Tomada al pie de la letra serían $3.914.687, y el control de 4d da 3.914.687 / 1.007,2768 = 3.886 por UF, fuera del rango 30.000 a 45.000. Lo más probable es que falte un dígito (por ejemplo $39.146.87x, que daría unos 38.870 por UF, coherente con la UF de marzo del 2025), pero eso sería inventar. Las instrucciones dicen "si no calza, se relee el documento", y releído dice lo mismo. No dicen qué hacer cuando el error está en el documento. Decisión tomada: Deuda UF con 1007.2768, Deuda CLP vacía, y la observación explica por qué. Diego debería fijar la regla para estos casos.
2. Tabla 4d no tiene la forma "la cantidad de X U.F., en su equivalente en pesos al día ..., a la suma de $Y". Se trató como la fila "U.F. ... equivalentes al día ... a la suma de $...".
3. Paso 3.3 (aviso semanal) y 3.4 (Consulta causas): las coordenadas se tomaron de una captura a escala 0,5 (marco 1568x783). Funcionó al primer clic. Las instrucciones no dicen dónde están esos botones.
4. Paso 3 mensaje 5: se mandó como mensaje de la sesión (SendUserMessage). Las instrucciones no dicen por qué canal.
5. Paso 5.2: las instrucciones mandan copiar el adjunto y resultados.json a {{CARPETA_REGISTROS}} pero no a qué subcarpeta ni con qué nombre. Se usó Exploracion_PJUD\v3_01dic\ siguiendo el patrón de v2a_27nov, con "(correo)" en el nombre del adjunto, como en V2a.
6. La hora de inicio de la tarea salió del reloj de la nube y el resto del reloj de la página. Las instrucciones piden un solo reloj (4f) solo para los pasos del PJUD.
