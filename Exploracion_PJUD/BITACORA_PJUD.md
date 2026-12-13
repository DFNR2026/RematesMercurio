# Bitácora de la exploración del PJUD (Oficina Judicial Virtual)

Documento único de la fase exploratoria para volver a llegar al mandamiento o a las bases de remate de cada causa del Excel del Mercurio. Abierta por decisión explícita de Diego el 25 de Noviembre de 2026. Esta bitácora solo crece. Una corrección se anota abajo con su fecha y nunca se borra lo anterior. Cada afirmación lleva si está verificada (con su fuente) o es un supuesto, y su n cuando es una medición.

Objetivo de Diego. Una columna en el Excel del Mercurio con la deuda del mandamiento (o el dato que corresponda según el procedimiento). Hoy el Mercurio corre solo en GitHub a las 5 sin nadie mirando, y ahí el WAF lo frenaría. La fase debe responder si existe una forma realista de llegar a esa columna y cuál.

Reglas de Diego para esta fase. Nada de Playwright, Selenium ni ningún navegador automatizado propio. Nada de navegadores "stealth", cambiar la huella del navegador o parecidos. Todo en el Chrome real de Diego, a paso de persona, con Diego frente al PC. Un CAPTCHA lo resuelve Diego, nunca un medio automático. Pocas consultas y con pausas. No se guardan RUT, teléfonos ni correos de personas salvo decisión de Diego. Todo lo que cobre se avisa en negrita antes. No se toca el código del robot sin decisión aparte. Agendar_Remates y Matriz_Causas_Activas solo se leen.

## 1. Fuentes leídas el 25 de Noviembre

| Fuente | Dónde | Qué aporta |
|---|---|---|
| El_backend_proyecto_RM_PJUD.md | git show 53d757c (3 de Julio de 2026) | Flujo completo del motor viejo, selectores, fuzzy de Corte y tribunal, descarga |
| AVISO_WAF_PJUD_para_otros_proyectos.md | git show 7fb6474 | WAF F5 con Shape, CAPTCHA de imagen, cookies TS, bloqueo intermitente |
| ADDENDUM_MERCURIO_2026-06-12.md | git show 7fb6474 | Contexto de Junio, nada nuevo del PJUD |
| ojv_remates.py v10.2, modulo2_ojv.py, modulo3_extractor.py | git show 8edd5ee^ | El código que corría. Nació el 15 de Marzo de 2026 (135df5e) y se borró el 3 de Julio (8edd5ee) |
| CORRETAJE_PROPIEDADES.md | D:\Agendar_Remates (solo lectura) | Prueba del 12 de Noviembre con C-15362-2025 del 11° Civil |
| ENTRAMPADOS.md | D:\Matriz_Causas_Activas (solo lectura, acceso dado por Diego) | Historia del muro del WAF de Junio y Julio |
| Condiciones de uso de la OJV | oficinajudicialvirtual.pjud.cl/home/condicionesdeuso.php, leídas en el Chrome de Diego | Ver sección 4 |

## 2. Cómo se hacía entre Marzo y Julio de 2026 (verificado en el código de 8edd5ee^)

Playwright con su propio Chromium, ventana visible, slow_mo 100, sin login. Todas las causas del día seguidas con 2 segundos de pausa. Por causa, indexN.php, Consulta causas, competencia Civil (value 3), Corte y tribunal por parecido de texto (rapidfuzz token_set_ratio, umbral 80), libro C, rol y año, Buscar, abrir solo la fila con el rol y el año exactos, leer demandante y demandado en Litigantes, leer el procedimiento en el detalle.

Ruteo por procedimiento.

| Procedimiento en el detalle | Cuaderno | Documento | Cómo se elige la fila |
|---|---|---|---|
| Ejecutivo obligación de dar | Apremio | Mandamiento | Etapa "Mandamiento" y trámite "Mandamiento", recorriendo desde los folios bajos. Respaldo, etapa Mandamiento sin "requerimiento" |
| Desposeimiento | Apremio (el texto "Apremio de desposeimiento" contiene "Apremio") | Mandamiento | Igual que el ejecutivo |
| Ley de Bancos | Principal | Bases de remate | Filas con "propone bases" o "bases de remate", sin "aprueba", "aprobada" ni "aprobado". Si hay varias, la de folio más alto |
| Liquidación simplificada o concursal, ordinarios, partición, arbitral, ejecutivo de mínima cuantía | Ninguno | Ninguno | Se descartaban |

modulo3_extractor.py leía el PDF con PyMuPDF (OCR con Tesseract solo si el PDF traía menos de 100 caracteres), buscaba el monto con frases ("pague la suma de", "capital adeudado" en el mandamiento, "mínimo para las posturas", "precio mínimo" en las bases), pasaba la UF a pesos con mindicador.cl y main.py descartaba deudas sobre $300.000.000.

Qué se rompió. El 3 de Julio el commit 8edd5ee borró la capa del PJUD con el mensaje "WAF F5/Shape bloquea OJV 24/7".

## 3. Lo que dicen los registros anteriores del WAF (verificado en los documentos, no repetido hoy salvo donde se indica)

Pila de protección de la OJV según ENTRAMPADOS.md sección 2. F5 BIG-IP ASM (la página "The requested URL was rejected... Your support ID is"), Shape Security (JavaScript que puntúa el navegador, cookies TS) y Google reCAPTCHA invisible que puntúa en silencio.

Hallazgos de Julio que importan para esta fase.

| Fecha | Hallazgo | Fuente |
|---|---|---|
| Antes del 9 de Julio | La extensión de Claude en un Chrome real también caía en la segunda búsqueda de la sesión. El problema no era Playwright | ENTRAMPADOS.md sección 4 |
| 9 de Julio | La causa era la cookie de Shape TS03f870c8029, de unos 30 segundos de vida, que solo se renueva cuando la página recibe respuesta del servidor. Recargar la página antes de cada causa la renueva y el bloqueo desapareció (4 de 4 búsquedas, n=4) | ENTRAMPADOS.md sección 3 |
| 10 de Julio | Un cuaderno que no carga deja envejecer la cookie y debilita la causa siguiente | ENTRAMPADOS.md sección 9 |
| 11 de Julio | Diego navegó a mano unas 7 búsquedas seguidas sin bloqueo (n=7) | ENTRAMPADOS.md sección 10.3 |
| 12 de Julio | Con el bot de Matriz (Playwright) el bloqueo llegó cerca de la tercera causa con la cookie sana. Se atribuyó al análisis de comportamiento de Shape sobre la sesión automatizada | ENTRAMPADOS.md sección 11 |
| 27 de Julio | El botón Buscar lleva un token de reCAPTCHA v3 que genera el navegador (action validate_captcha_rit) | ENTRAMPADOS.md sección 15.6 |
| 12 de Noviembre | Claude en el Chrome de Diego, como Invitado, llegó a C-15362-2025 del 11° Civil. Diego hizo el clic al cuaderno de apremio. Mandamiento en el folio 1 (24 de Diciembre de 2025), 805,1377 UF. Sin CAPTCHA anotado (n=1) | CORRETAJE_PROPIEDADES.md de Agendar_Remates |

ENTRAMPADOS.md sigue con Bright Data y Zyte (navegadores e IP de terceros). Quedan fuera de esta fase por las reglas de Diego y no se consideran como opción.

## 4. Condiciones de uso de la OJV (verificado, leídas el 25 de Noviembre)

Cinco cláusulas, pensadas para la tramitación con Clave Única. Ninguna prohíbe de forma expresa la consulta como Invitado ni el uso asistido. La cuarta obliga a no usar el servicio de forma que pueda dañar, inutilizar o sobrecargar el portal o impedir su uso normal. La tercera remite a las condiciones generales de poderjudicial.cl, que no se leyeron. Lectura de Claude, pocas causas a paso de persona calzan con la cuarta y un recorrido masivo no. Claude no es abogado, conviene que lo mire uno de los abogados si pasa a ser diario.

## 5. Ley General de Bancos (verificado en la web el 25 de Noviembre)

El procedimiento especial hipotecario de la Ley General de Bancos (DFL 3 de 1997) está en el Título XIII, artículos 103 y siguientes. El 104 trata el mínimo de la subasta. Los artículos 60 y 64 que mencionó Diego tratan de otros temas (gestión y solvencia, encaje) y no regulan este juicio. Fuentes, iura.cl (artículo 103 del DFL 3) y fallos citados por diarioconstitucional.cl.

## 6. Mediciones en el Chrome de Diego (bitácora acumulativa)

Método. Extensión Claude in Chrome, pestaña nueva, Diego presente. Pausas de 1 a 3 segundos entre acciones. Sin abrir la pestaña Litigantes (trae RUT). Sin descargar al disco. Ante CAPTCHA o página de F5, detenerse y avisar.

### Causa 1. C-610-2025 del 30° Juzgado Civil de Santiago (Excel del 25 de Noviembre, tabla principal)

Elegida por Claude con el supuesto de que una aseguradora (Bice Vida) sería juicio ejecutivo. El supuesto resultó falso, es Ley de Bancos.

| Paso | Hora (aprox.) | Duración (aprox.) | Resultado |
|---|---|---|---|
| Abrir home/index.php | 11.31 | 5 s | Cargó con el aviso semanal y el sello de reCAPTCHA. Sin desafío |
| Cerrar aviso y clic en Consulta causas | | 3 s | Entró a indexN.php como Invitado. Sin desafío |
| Competencia Civil, C.A. de Santiago (value 90), 30º Juzgado Civil (value 288), libro C, rol 610, año 2025 | | 25 s | Menús cargaron bien |
| Buscar | | 9 s | 1 fila, C-610-2025, 15/01/2025, BICE VIDA COMPAÑÍA DE SEGUROS S.A/GODOY. Sin CAPTCHA |
| Abrir detalle con la lupa | 11.33 | 18 s | "Cargando..." y luego el detalle completo |
| Total hasta el expediente | 11.31 a 11.33 | 2 min 17 s | Sin CAPTCHA, sin F5, sin clic de Diego (n=1) |
| Abrir el PDF del folio 30 con la pestaña quieta unos 10 minutos | 11.43 | 5 s | Abrió en otra pestaña (docuN.php). Sin CAPTCHA |

Lo que muestra el detalle (verificado, capturas). Proc. Ley de Bancos. Etapa 6 Recursos y/o ejecución. Cuadernos "1 - Principal" y "2 - Medida precautoria", sin Apremio. 50 folios en el Principal, ninguno llamado Mandamiento. Folios útiles. 1 Ingreso demanda (15/01/2025). 13 Requerimiento de pago (21/04/2025). 27 Solicita liquidación (28/08/2025). 30 Propone bases de remate (25/09/2025). 50 Aprueba bases de remate.

Bases del folio 30 (verificado, leídas en pantalla, PDF con texto de 8 páginas). Departamento 210 del Block 43, Avenida Salvador Sur 1339, Ñuñoa. Dominio a fojas 61985 número 98698 del año 2007 del CBR de Santiago. Cláusula TERCERO, "El precio mínimo para comenzar las posturas será la suma de 587,724811 Unidades de Fomento", más $450.000 de costas personales y $16.000 de costas procesales. Remate por videoconferencia (Zoom).

Prueba del lector viejo (verificado en la nube de Claude, con el texto copiado de la pantalla, no con el PDF). Los patrones _CTX_BASES de modulo3_extractor.py sacan 587,724811 UF por el patrón "precio mínimo" (el sexto de la lista). Los tres primeros no calzan porque el texto dice "mínimo para comenzar las posturas".

Cambios del PJUD respecto de Julio (verificado hoy).

| Pieza | Julio (código viejo) | 25 de Noviembre |
|---|---|---|
| Descarga del documento | /civil/documentos/doculs.php con dtaDoc | /ADIR_871/civil/documentos/docuN.php con dtaDoc |
| Clave del cuaderno y del documento | JWT | JWT que vence a la hora de emitida (iat y exp separados por 3.600 s en la clave del selector de cuadernos) |
| Opciones del tribunal | "30° Juzgado Civil de Santiago" | "30º Juzgado Civil de Santiago" (o volada) |

### Pestaña quieta desde la mañana (25 de Noviembre, 17.50)

No se pudo medir. Diego dio el visto bueno al Paso 2c a las 17.50 y la pestaña de las 11.33 ya no estaba al alcance de la extensión (la sesión de Claude in Chrome se renovó y el grupo de pestañas viejo quedó fuera de su control). Queda pendiente medir cuánto dura una sesión quieta.

### Causa 2. C-1118-2026 del 3° Juzgado Civil de Santiago (Excel del 25 de Noviembre, tabla principal, sin carátula leída por el Mercurio)

| Paso | Hora (aprox.) | Duración (aprox.) | Resultado |
|---|---|---|---|
| Pestaña nueva, home/index.php | 17.50 | 5 s | Cargó con el aviso semanal. Sin desafío |
| Cerrar aviso y Consulta causas | | 5 s | indexN.php como Invitado. Sin desafío |
| Civil, C.A. de Santiago, 3º Civil (value 261), C, 1118, 2026 | | 20 s | Menús cargaron bien |
| Buscar | 17.51 | 9 s | 1 fila, C-1118-2026. Sin CAPTCHA |
| Abrir detalle | 17.52 | 10 s | Detalle abierto (F. Ing. 23/01/2026). Sin CAPTCHA |

Lo que muestra el detalle (verificado leyendo la página, sin captura). Proc. Ley de Bancos. Etapa 6 Recursos y/o ejecución. Un solo cuaderno, "1 - Principal". En la historia hay "Propone bases de remate", "Aprueba bases de remate" y "Fija día y hora remate bienes raíces".

Problema de la herramienta, no del PJUD. Desde el Buscar de esta causa las capturas de pantalla de la extensión fallaron (3 de 3, "Page.captureScreenshot timed out", renderer sin respuesta), mientras la lectura de la página siguió funcionando. Supuesto, la ventana de Chrome quedó en segundo plano o minimizada y Chrome dejó de dibujar la pestaña. Se detuvo la prueba para pedirle a Diego que deje la ventana visible.

### Retomada a las 19.55 (Diego tenía Chrome minimizado y luego apagó el PC por la tarde, dicho por Diego)

Lección de la herramienta. Con la ventana de Chrome minimizada la extensión no puede sacar capturas. Para estas pruebas la ventana tiene que quedar visible.

Pestaña quieta 2 horas (verificado). La pestaña con el detalle de C-1118-2026 quedó abierta de 17.52 a 19.56. Al hacer clic en el PDF del folio 31 se abrió una pestaña en blanco, sin PDF, sin CAPTCHA y sin página de F5. Supuesto, la clave del documento venció (dura una hora). Al recargar desde la portada todo volvió a funcionar sin desafío. Conclusión de n=1, una sesión quieta no se bloquea pero sus enlaces a documentos mueren, así que hay que recargar antes de cada causa.

### Causa 2 (continuación). C-1118-2026 del 3° Civil, recargada desde la portada a las 19.56

| Paso | Hora (aprox.) | Resultado |
|---|---|---|
| Portada, aviso, Consulta causas, Civil, Santiago, 3º Civil, 1118, 2026, Buscar, detalle | 19.56 a 19.57 | Sin CAPTCHA |
| PDF folio 31 "Propone bases de remate" (15/06/2026) | 19.57 | Abrió (docuN.php). 4 páginas con texto. Carátula "BICE VIDA CON ZUÑIGA PEÑA" (el Mercurio no la había leído). Inmueble en calle Antumalal 548, Quilicura, dominio fojas 30369 de 2006. Cláusula 4, mínimo 906,337383 UF más $250.000 y $91.600 de costas |
| PDF folio 36 "Presenta bases corregidas" (09/11/2026) | 19.57 | Abrió. El documento se titula "Propone nueva liquidación del crédito y su aprobación... segundo otrosí modifica bases". Liquidación actualizada del crédito al 9 de Octubre de 2026 por 923,774602 UF, y el mínimo pasa a 923,774602 UF más las mismas costas. El nombre del archivo PDF dice otra carátula (plantilla del abogado), el contenido es de esta causa |

Historia del Principal (verificado en pantalla). Folio 31 Propone bases (15/06/2026), 33 Aprueba bases (18/06/2026), 35 Fija día y hora remate (01/07/2026), 36 Presenta bases corregidas (09/11/2026), 37 Mero trámite con marca [Nulo] (13/11/2026), 38 Nulidad de lo Obrado (19/11/2026), 39 Certificado (20/11/2026).

Hallazgo sobre la regla vieja (verificado en el código de 8edd5ee^ y en esta causa). buscar_bases_remate solo toma filas con "propone bases" o "bases de remate". "Presenta bases corregidas" no tiene ninguna de las dos frases, así que la regla vieja habría tomado el folio 31 (906,337383 UF) y no el 36 (923,774602 UF, el más reciente). n=1 causa con bases corregidas de 2 Ley de Bancos.

Hallazgo de negocio (verificado en esta causa, n=1). En Ley de Bancos el escrito de bases corregidas trae la liquidación del crédito, o sea la deuda actualizada, y el mínimo se fija igual a esa deuda. En C-610-2025 existe un folio 27 "Solicita liquidación" (28/08/2025) que no se abrió.

### Causa 3. C-8703-2020 del 30° Civil (Excel del 25 de Noviembre, tabla principal, demandante Itaú Corpbanca)

| Paso | Hora (aprox.) | Duración (aprox.) | Resultado |
|---|---|---|---|
| Portada, aviso, Consulta causas | 19.58 | 8 s | Sin desafío |
| Civil, Santiago, 30º Civil, C, 8703, 2020, Buscar | 19.58 | 30 s | 1 fila. Sin CAPTCHA |
| Detalle | 19.59 | 10 s | Proc. Ejecutivo Obligación de Dar. Estado Proc. Concluido. Etapa 8 Terminada. Ubicación Corte de Apelaciones (remisión del 13/11/2026). Cuadernos 1 Principal y 2 Apremio Ejecutivo Obligación de Dar |
| Cambio al cuaderno 2 Apremio, hecho por Claude con el selector, sin clic de Diego | 19.59 | 8 s | Tabla recargada, 65 folios |
| PDF folio 1 Mandamiento (Etapa Mandamiento, trámite Mandamiento, 12/06/2020) | 19.59 | 6 s | Abrió (docuS.php, no docuN.php). 1 página con texto. "Pague... la suma de U.F.1393,8395 equivalentes al día 05 de Junio del año 2020 a la suma de $40.026.219, más intereses y costas" |

Otros folios del Apremio vistos. 2 Resolución Mandamiento (23/02/2024), 8 Requerimiento de pago (08/05/2024), 9 y 14 Fija mínimo Art. 488 CPC, 10 Propone bases (21/06/2024), 13 Presenta bases corregidas (27/08/2024), 17 Aprueba bases (23/10/2024), 35 y 41 Actualiza el mínimo (20/11/2025 y 06/03/2026).

Prueba del lector viejo (verificado con el texto copiado de la pantalla). modulo3 saca $40.026.219 (patrón genérico "la suma de", en pesos) y pierde las 1.393,8395 UF, porque el mandamiento escribe "U.F." antes del número y el patrón busca la UF después.

### Causa 4. C-652-2026 del 1° Civil de Viña del Mar (Excel del 25 de Noviembre, tabla principal, Corte de Valparaíso, demandante una cooperativa)

| Paso | Hora (aprox.) | Duración (aprox.) | Resultado |
|---|---|---|---|
| Portada, aviso, Consulta causas | 19.59 | 8 s | Sin desafío |
| Civil, C.A. de Valparaíso (value 30), 1º Juzgado Civil de Viña del Mar, C, 652, 2026, Buscar | 20.00 | 35 s | 1 fila. Sin CAPTCHA |
| Detalle | 20.00 | 10 s | Proc. Ejecutivo Obligación de Dar. Etapa 2 Excepciones en el Principal. Cuadernos 1 Principal y 2 Apremio Ejecutivo Obligación de Dar |
| Cambio al cuaderno 2 Apremio, hecho por Claude | 20.00 | 8 s | 23 folios |
| PDF folio 1 Mandamiento (09/03/2026) | 20.01 | 6 s | Abrió (docuS.php). 1 página con texto, firma electrónica de la jueza. "Ordena despachar mandamiento". Pague la suma de $19.541.599, intereses y costas |

Prueba del lector viejo (verificado con el texto copiado). modulo3 saca $19.541.599.

El mandamiento trae nombre y domicilio de la parte demandada. No se anotan aquí (regla de Diego).

### Resumen acumulado de mediciones al 25 de Noviembre, 20.01 (no se reescribe, se agregan filas)

| Causa | Tribunal | Procedimiento | Documento que da el monto | Monto | Lector viejo | CAPTCHA | Clic de Diego |
|---|---|---|---|---|---|---|---|
| C-610-2025 | 30° Civil Santiago | Ley de Bancos | Bases folio 30 | Mínimo 587,724811 UF | 587,724811 UF | No | No |
| C-1118-2026 | 3° Civil Santiago | Ley de Bancos | Bases folio 31 / bases corregidas y liquidación folio 36 | 906,337383 UF / 923,774602 UF (deuda al 09/10/2026) | Tomaría el folio 31 | No | No |
| C-8703-2020 | 30° Civil Santiago | Ejecutivo Obligación de Dar | Mandamiento folio 1 Apremio | 1.393,8395 UF = $40.026.219 al 05/06/2020 | $40.026.219 (pierde la UF) | No | No |
| C-652-2026 | 1° Civil Viña del Mar | Ejecutivo Obligación de Dar | Mandamiento folio 1 Apremio | $19.541.599 al 09/03/2026 | $19.541.599 | No | No |

Totales del día (n). 4 causas distintas, 5 búsquedas (la 1118 dos veces), 7 PDF pedidos (6 abiertos, 1 en blanco por la sesión vieja), 0 CAPTCHA visibles, 0 páginas de F5, 0 clics de Diego. Tiempo por causa desde la portada hasta el documento, entre 1,5 y 2,5 minutos a paso lento. Las búsquedas de la tarde fueron seguidas, de 19.56 a 20.01, recargando la portada antes de cada una. Dos de cuatro son Ley de Bancos y dos son ejecutivos. Todas las del Excel de hoy salieron en la primera búsqueda con el rol, el año y el tribunal que leyó el Mercurio.

Cambios del PJUD vistos hoy (se suman a la tabla de la causa 1). Los escritos se abren con docuN.php y las resoluciones (mandamientos) con docuS.php, los dos bajo /ADIR_871/civil/documentos/.

## 7. Preguntas de Diego y respuestas de Claude

25 de Noviembre. ¿Por qué el Chrome de Diego manejado por Claude funciona y logra ser indetectable? Respuesta en el chat, resumida en la sección 8.

## 8. Por qué el Chrome real pasa y una API no maneja un navegador (respuesta del 25 de Noviembre)

No es indetectable ni está hecho para esconderse. ENTRAMPADOS.md registra que antes del 9 de Julio la extensión también caía en la segunda búsqueda. Pasa hoy porque el Chrome de Diego es un navegador de verdad, con su perfil, historial, cookies e IP de casa, y porque Claude hace una causa a la vez con pausas y recargando la página, que es lo que el WAF espera de una persona. Lo que vigila Shape es el ambiente del navegador y el comportamiento de la sesión, y aquí los dos son de una persona con poco volumen (supuesto con base en ENTRAMPADOS.md, n=1 hoy).

Haiku por API solo recibe texto y devuelve texto, no tiene manos. Para hacer clics, un programa en el PC tiene que ejecutar sus órdenes dentro de un navegador. Ese programa es justamente Playwright, Selenium o una extensión hecha a medida, que es lo que Diego excluyó. La extensión Claude in Chrome cumple ese papel, pero la maneja la app de Claude y no un script propio. Para esta tarea la navegación es siempre la misma, así que la IA no hace falta para navegar. Solo ayudaría a leer un PDF raro, y el lector viejo con código ya saca el monto de unas bases como las de C-610-2025.

## 9. Opciones a comparar en el Paso 3 (sin decidir)

A. Paso aparte en el PC de Diego con su Chrome, después del correo de las 5 (segundo correo o Excel completo). B. Solo las causas que marque el abogado. C. Tarea programada de Claude que use el Chrome de Diego cada mañana. D (idea de Diego, 25 de Noviembre). Programa en el PC del abogado con una ventana donde adjunta el Excel y desde su PC se completa todo, con la duda de si necesita Claude instalado o si sirve la API con Haiku. Recordatorio, hoy "el programa no se corre en el PC de Diego", así que toda opción en un PC es una excepción que decide Diego.

## 9b. Paso 3. Comparación de opciones (25 de Noviembre, 21.50)

Base medida para comparar. 4 causas, 0 CAPTCHA, entre 1,5 y 2,5 minutos por causa hasta el documento (n=4). El Excel del 25 de Noviembre trajo 10 causas en la principal, así que un día así serían unos 20 a 25 minutos (supuesto, 10 por 2 a 2,5 minutos). Nunca se midieron más de 3 causas seguidas en una sesión.

Verificado en la documentación de Anthropic (code.claude.com/docs/en/chrome y support.claude.com, leído el 25 de Noviembre). Claude Code se puede abrir con Chrome con "claude --chrome", trabaja en una ventana de Chrome visible y, cuando encuentra un CAPTCHA o una página de inicio de sesión, se detiene y le pide a la persona que lo resuelva. Claude in Chrome requiere un plan pagado de Claude. Supuesto sin verificar, que funcione igual en una ejecución no interactiva (claude -p) lanzada desde un archivo.

Un .py solo, sin Claude, no puede navegar la OJV sin un navegador automatizado propio, que Diego excluyó. Por eso la opción D se entiende como un lanzador con ventana que abre Claude con Chrome en el PC del abogado.

| Opción | Cómo funciona | Trabajo para dejarla fija | Riesgo | Costo |
|---|---|---|---|---|
| A. PC de Diego después del correo de las 5 | Diego abre este chat (o uno fijo) con el Excel del día y Claude recorre las causas de la principal en su Chrome. Devuelve un Excel completo o un segundo correo | Bajo. Un procedimiento escrito y un lector de montos corregido | Bajo. Diego presente para el CAPTCHA. Depende de que Diego esté cada mañana y de no usar el PC esos 20 minutos | Sin cobro de API. Gasta uso del plan de Diego |
| B. Solo las causas que marque el abogado | Igual que A o D, pero con 2 o 3 causas elegidas | Muy bajo | El más bajo, menos consultas al PJUD | El menor. Se puede combinar con cualquier otra |
| C. Tarea programada de Claude con el Chrome de Diego | Una tarea fija a una hora, con el PC encendido, Chrome visible y la app de Claude abierta | Medio | Alto si nadie mira. Un CAPTCHA deja la tarea detenida. Choca con la regla de Diego de estar presente y con el freno anotado el 12 de Noviembre ("no dejarlo programado sin nadie mirando"). Aceptable solo si la hora es una en que Diego está frente al PC | Igual que A |
| D. Programa con ventana en el PC del abogado (idea de Diego) | El abogado adjunta el Excel en una ventana simple, esa ventana abre Claude Code con Chrome y un texto fijo, y al final queda el Excel con la columna. Si sale un CAPTCHA, lo resuelve el abogado | Medio a alto. Instalar Claude Code y la extensión en su PC, una cuenta pagada de Claude a nombre del abogado o de la oficina (no la de Diego), el lanzador y el texto fijo, y probarlo con él | Medio. El abogado tiene que estar frente al PC y entender qué hacer si se detiene. Excepción a la regla "el programa no se corre en el PC del abogado", la decide Diego | Una suscripción de Claude para la oficina. Sin cobro de API si el monto lo lee código |

Recomendación de Claude. Primero un piloto con la opción A durante unos 5 días hábiles, con todas las causas de la principal (unas 10 por día), Diego presente, midiendo el CAPTCHA con 10 causas seguidas y el tiempo total. Ese es el dato que falta y decide todo lo demás. Si pasa limpio, se arma la D para que el abogado no dependa de Diego, y B queda como modo de respaldo para días con muchas causas. C no se recomienda mientras nadie pueda mirar.

## 9c. Qué falta para que pase a función fija (25 de Noviembre)

1. Decidir con el abogado qué número muestra la columna. En los ejecutivos, la deuda del mandamiento (en UF y en pesos, con su fecha). En Ley de Bancos, la liquidación del crédito más reciente si existe, y si no, el mínimo de las bases.
2. Fijar las reglas de lectura con lo aprendido. Ruteo por procedimiento de la regla vieja, más las bases corregidas y la liquidación, la UF escrita antes del número, y qué se anota cuando no hay documento (causa reservada, sin Apremio, terminada, sin mandamiento).
3. Piloto de 5 días (opción A) midiendo el CAPTCHA con 10 causas seguidas.
4. Elegir A o D, y cómo llega el Excel y cómo vuelve (Excel completo o segundo correo).
5. Escribir el procedimiento fijo y el lector de montos como código aparte del robot. El robot de GitHub no cambia.
6. Que un abogado revise las Condiciones de uso de la OJV si pasa a uso diario.

## 9d. Decisiones de Diego (26 de Noviembre, 10.48)

1. Exploracion_PJUD entra a git. Diego dice que nadie entra a su repositorio. Nota de Claude, el repositorio DFNR2026/RematesMercurio es público y cualquiera puede verlo. Los datos de las causas son públicos por decisión de Diego del 6 de Noviembre y la bitácora no trae nombres ni domicilios de demandados ni claves.
2. La columna se llama deuda/mandamiento y muestra lo que se debe en UF y al lado en pesos (CLP).
3. Diego preguntó si el piloto necesita su PC encendido y si existe una forma automática sin ningún PC encendido. Respuesta de Claude en la sección 9e.

## 9e. ¿Se puede sin ningún PC encendido? (respuesta del 26 de Noviembre)

No dentro de las reglas de esta fase. Todo lo medido funciona porque es un Chrome real, en un PC con IP de casa y con una persona que puede resolver un CAPTCHA. Para hacerlo sin ningún PC encendido habría que usar un navegador en un servidor (GitHub, un VPS o la nube), y eso es un navegador automatizado con IP de centro de datos, justo lo que el WAF bloqueaba en Julio y lo que Diego excluyó. Los servicios de terceros (Bright Data, Zyte) también quedan fuera por sus reglas. Por eso el robot de las 5 vive bien en GitHub, porque El Mercurio no tiene esa protección, y la parte del PJUD necesita un PC encendido (el de Diego o el del abogado). Lo que sí puede cambiar después del piloto es cuánto hay que estar mirando. Si en muchos días no aparece ningún CAPTCHA, Diego puede decidir probar una tarea programada a una hora fija (opción C), que se detiene sola si aparece uno. Igual necesita el PC encendido, con Chrome visible y la app de Claude abierta.

## 9f. Decisiones y preguntas de Diego (26 de Noviembre, 11.04)

1. La columna se llama Deuda (término más amplio, porque en Ley de Bancos no hay mandamiento). Va en UF y al lado en CLP. Corrige el nombre "deuda/mandamiento" anotado en 9d, que queda como registro.
2. Si el documento trae una sola moneda, la otra celda queda en blanco. No se convierte.
3. Diego pregunta si existe un Chrome en la nube que una IA maneje sin ningún PC encendido, como GitHub Actions, y propone intentarlo igual porque no está probado.

## 9g. Chrome en la nube, lo que se sabe (26 de Noviembre)

Verificado en la documentación de Anthropic leída el 26 de Noviembre. Las tareas programadas de Claude corren en la nube sin ningún dispositivo encendido, pero cuando una tarea maneja Chrome necesita la app de escritorio abierta y conectada. Los navegadores documentados para Claude son el que trae la app de escritorio y el Chrome del usuario con la extensión, los dos en un PC. No se encontró en la documentación un Chrome de Anthropic en la nube que Claude pueda manejar sin PC. En esta sesión de chat tampoco hay una herramienta de navegador en la nube.

Corrección de lo dicho en 9e. Ahí se escribió que un navegador en un servidor es "justo lo que el WAF bloqueaba en Julio". Es impreciso. Lo verificado en ENTRAMPADOS.md es que el bot con Playwright en el PC de Diego (IP de casa) pasaba la primera búsqueda y caía en la segunda por la cookie, que recargando pasó 3 o 4 búsquedas y que cerca de la tercera causa cayó por el análisis de comportamiento. Bright Data y Zyte, que son navegadores en la nube, sí pasaron el WAF, pero esos servicios lo logran ocultando la automatización y resolviendo el CAPTCHA solos (sección 12.5 de ENTRAMPADOS, "CAPTCHA se resuelve solo"), que es lo que Diego prohibió. Un navegador común en un servidor, sin esos trucos, nunca se probó contra la OJV. Que se bloquee es un supuesto.

Forma honesta de probarlo, sin PC y sin trucos (propuesta de Claude, sin decidir). Un flujo de prueba aparte en GitHub Actions, en una rama propia y a mano, con un Chrome normal manejado por un script, sin opciones para esconder la automatización y sin resolver CAPTCHA. Una sola causa del Excel, recargando la portada, y guardando capturas y el texto de lo que vio en cada paso (formulario, CAPTCHA, página de F5 o resultado). Si aparece cualquier desafío se detiene y lo anota. No toca el robot y no cobra. Requiere que Diego levante para esta prueba su regla de no usar Playwright ni un navegador automatizado propio, porque sin PC no hay otra forma de que alguien haga los clics.

## 9h. Prueba en la nube con GitHub Actions (26 de Noviembre, preparada antes de correr)

Decisión de Diego del 26 de Noviembre, 11.14. Levanta para esta prueba la regla de no usar un navegador automatizado propio. Aclaración de Claude, lo que se prueba sí es Playwright manejando un Chrome común, porque sin PC alguien tiene que dar los clics y ese alguien es un script.

Archivos en Exploracion_PJUD/prueba_nube. prueba_ojv_nube.py (el script) y prueba_ojv_nube.yml (el flujo, que va a .github/workflows solo en la rama prueba-ojv-nube y corre al subir esa rama). No toca el robot (ningún flujo del robot se dispara con un push, verificado en los cinco .yml), no usa secretos, no cobra.

Qué hace. Google Chrome del servidor, ventana visible con xvfb, sin argumentos extra, sin cambiar el agente de usuario ni navigator.webdriver, sin resolver CAPTCHA. Una causa, C-610-2025 del 30° Civil (la del 25 de Noviembre, ya conocida). Portada, Escape para el aviso, Consulta causas, Civil, Corte 90, tribunal 288, C, rol, año, Buscar y detalle, con pausas fijas de 1 a 3 segundos y 10 a 15 segundos de espera tras Buscar y tras el detalle. En cada paso guarda captura, largo del texto, firmas de bloqueo de F5, si hay un reCAPTCHA con desafío visible y los nombres de las cookies (sin valores). No abre Litigantes ni PDF. Tapa cualquier RUT en el resumen. Si ve un bloqueo, se detiene.

Probado en la nube de Claude el 26 de Noviembre sobre páginas falsas (Python 3.12, Playwright 1.63.0, Google Chrome y xvfb). Con una OJV falsa llega al detalle (LLEGA_AL_DETALLE en 46,6 s) y tapa el RUT. Con una página de bloqueo de F5 se detiene en la portada (BLOQUEO_EN_PORTADA). No se pudo probar contra la OJV real desde ahí.

Resultados posibles, fijados antes de correr. LLEGA_AL_DETALLE con "Ley de Bancos" y los cuadernos 1 Principal y 2 Medida precautoria (lo mismo que se vio el 25 de Noviembre en el Chrome de Diego). BLOQUEO_EN_PORTADA, BLOQUEO_EN_FORMULARIO, BLOQUEO_AL_LLENAR, BLOQUEO_AL_BUSCAR o BLOQUEO_EN_DETALLE (página de F5 o CAPTCHA visible). SIN_RESULTADOS (posible rechazo callado del reCAPTCHA v3 del botón Buscar, porque la causa sí existe). NO_LLEGA_AL_FORMULARIO, FALLA_AL_LLENAR o RESULTADO_NO_RECONOCIDO (cambio de la página o falla del script, se revisa con las capturas). Apuesta de Claude, unos 65% de que termine en un BLOQUEO o en SIN_RESULTADOS, basada en Julio (el bot caía incluso desde la IP de casa) y en que aquí la IP es de un centro de datos. Si llega al detalle, es una sola causa (n=1) y no prueba que se sostenga con 10.

## 9i. ¿Existe un reemplazo de Claude que maneje un Chrome en la nube? (26 de Noviembre)

Sí existen, verificado en la web el 26 de Noviembre. ChatGPT Work tiene un navegador en la nube que sigue trabajando con el PC apagado. Browserbase y servicios parecidos venden navegadores en la nube para agentes de IA. Pero los planes que pasan sitios protegidos incluyen modo sigiloso, proxies residenciales y resolución automática de CAPTCHA, que es lo que Diego prohibió (el plan gratis de Browserbase no trae nada de eso). Y la IA no hace falta para navegar, porque los pasos son siempre los mismos, un script basta. Por eso la prueba de GitHub Actions responde también esta pregunta. Si un Chrome común en un servidor pasa, un agente en la nube también podría. Si se bloquea, los únicos que pasarían son los que esconden la automatización.

## 9j. Resultado de la prueba en la nube (26 de Noviembre, corrida 45837987347, verificado por Claude en el disco)

Fuentes. Reportes_Claude_Code/REPORTE_PRUEBA_OJV_NUBE_2026-11-26.md, INFORMES_REPORTES/prueba_ojv_nube (resumen.json, resumen.md, 01_portada.png, 02_formulario.png y log.txt) y git. Rama prueba-ojv-nube en 1f7f084 con solo los dos archivos (281 inserciones). main sigue en 0cf5aa7, igual a origin/main.

| Paso | Segundos | URL | Qué pasó |
|---|---|---|---|
| 01_portada | 17,3 | home/index.php | Cargó la portada completa con el sello de reCAPTCHA. No apareció el aviso semanal que sí sale en el Chrome de Diego. Cookies BIGipServer, PHPSESSID, TS01262d1d, TS3ee74f51027 y _GRECAPTCHA |
| 02_formulario | 44,4 | loginN.php | Tras el clic en Consulta causas la página pasó a loginN.php con el título "La URL solicitada ha sido rechazada", el texto ". (2) ." y "Su numero de soporte es". Aparecieron las cookies de desafío de Shape TSPD_101, TS9fb3b593029 y TS9fb3b593078. El script esperó el formulario 25 s y cortó |

Conclusión (n=1). Desde un servidor de GitHub, con un Chrome común manejado por Playwright y sin trucos, el WAF F5 rechazó la entrada al formulario como Invitado. La portada carga, la consulta no. Cae dentro de la apuesta fijada antes de correr (bloqueo o sin resultados, 65%). Coincide con ENTRAMPADOS.md sección 14.3, donde un navegador sin la sesión de invitado rebota a loginN.php.

Corrección de Claude sobre su propio script. El resultado salió como NO_LLEGA_AL_FORMULARIO y no como BLOQUEO_EN_FORMULARIO porque las firmas de bloqueo del script estaban solo en inglés ("requested url was rejected", "your support id") y la OJV mostró la página en español ("La URL solicitada ha sido rechazada", "Su numero de soporte es"). El bloqueo sí ocurrió, lo prueban el título y la captura. Para una próxima prueba hay que agregar las firmas en español.

Peso de lo que hizo Claude Code. Siguió después de encontrar dos veces "secret" en la búsqueda de claves, aunque el texto decía detenerse. Las dos son la palabra "secretos" en comentarios (línea 8 del .py y línea 2 del .yml, verificado por Claude), sin ningún valor, así que el riesgo fue nulo. La lista de patrones la escribió Claude y estaba mal elegida, porque "secret" calza con "secretos". Agregó la línea Co-Authored-By de su sesión. Dejó el worktree D:\Mercurio_prueba_ojv sin borrar, como se pidió. Avisó que upload-artifact@v4 usa Node 20.

Lo que queda abierto, sin decidir. Repetir la prueba para tener n mayor que 1 (con las firmas en español). Probar un agente de IA con navegador en la nube de otro proveedor (Diego, 26 de Noviembre, "toca testear esto si llega a fallar lo demás"). Borrar o conservar la rama prueba-ojv-nube y el worktree.

## 9k. ¿Sirve el plan gratis de ChatGPT para la prueba? (26 de Noviembre, verificado en help.openai.com)

No. El navegador en la nube de ChatGPT Work está en los planes de pago, excepto Free y Go. En la app de escritorio el plan gratis sí trae ChatGPT Work, pero sin ese navegador en la nube, así que no prueba lo que se quiere (trabajar sin PC). La misma ayuda de OpenAI reconoce que algunos sitios bloquean las tareas del navegador en la nube y que esas restricciones las pone el sitio. Probarlo exige pagar un plan (por ejemplo Plus). Decisión pendiente de Diego.

## 9l. Decisiones de Diego y cuentas de Claude para el abogado (26 de Noviembre, 14.25)

Decisión de Diego. Se descarta probar ChatGPT (la tarjeta fue rechazada al activar el mes gratis de Plus). Se sigue con lo que ya funciona, Claude en un Chrome real.

Pregunta de Diego. Si el abogado usará la app de Claude en su PC, ¿se puede crear un perfil secundario en la misma cuenta de Diego para que el abogado no vea sus chats y proyectos?

Respuesta de Claude (verificado en support.claude.com el 26 de Noviembre). En la documentación no aparece una función de perfiles dentro de una cuenta personal (supuesto que no existe, no se encontró). La ayuda dice que los planes de suscripción solo los pueden usar sus suscriptores, y en el plan Team cada asiento es solo de la persona asignada, sin compartir la clave ni dejar que otro use la cuenta. Por eso no corresponde que el abogado use la cuenta de Diego con otro perfil. Caminos que sí calzan. Que el abogado (o la oficina) tenga su propia cuenta pagada, porque Claude in Chrome pide plan pagado. O un plan Team con dos asientos, uno para Diego y otro para el abogado, cada uno con su cuenta separada. Team pide mínimo dos miembros, y quien ya tiene cuenta personal puede tener las dos y cambiar entre ellas.

## 9m. Ideas de Diego para la versión final y plan de validación (26 de Noviembre, 14.35)

Ideas de Diego. 1) Que Claude tome solo el informe desde Gmail, aunque el PC esté apagado, y que al prender el PC el abogado solo dé la orden. El correo que recibe el informe también lo usa Diego. 2) Usar las tareas programadas de Claude, sabiendo que el abogado deja el PC apagado, y resolver cómo se dispara al prenderlo. 3) Antes de comprar el plan Team (Diego vio USD 20 por puesto al mes con pago anual y USD 25 con pago mensual, mínimo dos puestos), dejar todo funcionando y validado al 100% en el PC de Diego.

Lo verificado en la documentación de Anthropic (26 de Noviembre).
Gmail. La página actual de conectores de Google dice que Claude puede abrir adjuntos de hasta unos 12 MB (en el chat necesita la ejecución de código activada). Otra versión de la misma página dice que solo ve los datos del adjunto y no su contenido. Hay contradicción, así que se prueba antes de contar con eso. El conector de Gmail lee y busca, y según claude.com no envía correos.
Tareas programadas. Las de Cowork corren en la nube aunque el PC esté apagado y usan los conectores. Cuando necesitan el navegador o archivos del PC, llegan a él por la app de escritorio, y si la app está desconectada no lo alcanzan. Sobre una tarea que pierde su hora hay versiones distintas. La guía de Claude Academy dice que Cowork la corre apenas se vuelve. La guía vieja de Claude Code Desktop dice que se salta. Se prueba.
Conector de Gmail. Está instalado en la cuenta de Diego pero no conectado (verificado en el registro de conectores).

Diseño propuesto, sin decidir. Una tarea en la nube lee temprano el correo del día con el Excel (PC apagado). Cuando el PC está prendido con Chrome y la app de Claude abiertos, Claude recorre las causas de la tabla principal en Chrome, lee la deuda con las reglas fijadas y deja una copia del Excel con las columnas Deuda UF, Deuda CLP y una observación. El disparo al prender el PC se resuelve con lo que muestre la prueba (corre sola al volver, o el abogado aprieta "ejecutar" o escribe una frase).

Plan de validación en el PC de Diego, propuesto. V1 armar el flujo completo una vez con el Excel del día. V2 probar el disparo con el PC apagado a la hora de la tarea. V3 piloto de 5 días hábiles. Criterios de aprobado propuestos para fijar antes de V3. Los 5 días terminan. Cada causa de la principal tiene Deuda o una observación que dice por qué no. Diego compara a mano 5 causas por día con el PDF y no aparece ningún monto equivocado. Los CAPTCHA se anotan y no pasan de 1 en los 5 días. El trabajo diario no pasa de 30 minutos. No se guardan RUT, teléfonos ni correos.

## 9n. Puente Gmail probado (26 de Noviembre, 14.50, verificado)

Diego conectó la Gmail del robot (la que recibe el informe junto al abogado) al conector Gmail de Claude. Claude buscó el correo "Remates El Mercurio, jueves 26 de noviembre del 2026" (enviado a las 5.07), leyó su texto ("Trae 13 causa(s) nueva(s)") y bajó el adjunto "Reporte 26 de noviembre del 2026.xlsx" con la herramienta download_gmail_attachment. 10.846 bytes, igual que informes/ en Supabase. Abre bien y trae 13 causas en la tabla principal. Copia en INFORMES_REPORTES ("Reporte 26 de noviembre del 2026 (desde Gmail).xlsx", sha256 703134b8...). No hace falta el puente con Supabase.

Corrección de 9m. Ahí se anotó que el conector de Gmail no envía correos (según claude.com). El conector conectado hoy pidió permisos para leer, redactar y enviar, y trae herramientas para crear borradores y enviar. Nota de Claude, en una tarea programada sin nadie mirando, Claude no envía correos a nombre de nadie sin una aprobación en el momento, así que la salida más segura es un borrador en Gmail o un archivo, y el envío lo hace una persona.

Orden de Diego para la versión final (26 de Noviembre, 14.44). PC apagado, GitHub corre el robot, el informe llega al correo, una tarea de Claude toma el informe y queda en pausa. PC prendido, el abogado entra a la app de Claude, escribe o hace algo y parte todo. Plan de Diego, hoy con su PC prendido y mañana 27 de Noviembre con el PC apagado para ver cómo se procede al prenderlo.

## 10. Correcciones

(Ninguna todavía.)

Al 26 de Noviembre, 15.40, la línea de arriba quedó vieja (se conserva). Correcciones anotadas en su sección. 9d a 9f, el nombre de la columna pasa de "deuda/mandamiento" a "Deuda". 9e a 9g, era impreciso decir que un navegador en un servidor es lo que el WAF bloqueaba en Julio. 9h a 9j, el script de la prueba en la nube clasificó como NO_LLEGA_AL_FORMULARIO un bloqueo real, porque sus firmas de bloqueo estaban solo en inglés. 9m a 9n, el conector de Gmail conectado sí puede redactar y enviar, no solo leer. Sección 6, la elección de C-610-2025 como ejecutivo resultó falsa (era Ley de Bancos).

## 11. Reglas para llegar a la deuda (lo aprendido al 26 de Noviembre, se corrige abajo si cambia)

Navegación (verificado con 4 causas en el Chrome de Diego, n=4).
1. Chrome real de Diego con la extensión Claude in Chrome, ventana visible y sin minimizar (minimizada, la extensión no saca capturas).
2. Antes de cada causa, recargar desde home/index.php. Cerrar el aviso semanal con "Cerrar", entrar a "Consulta causas" como Invitado.
3. Búsqueda por RIT. Competencia Civil, Corte por su value (C.A. de Santiago 90, C.A. de Valparaíso 30, C.A. de San Miguel 91), tribunal por su texto o value (los textos usan º con o volada, por ejemplo "30º Juzgado Civil de Santiago" value 288, "3º" value 261), libro C, rol y año. Pausas de 1 a 3 segundos entre pasos.
4. Abrir solo la fila con el rol y el año exactos. No abrir la pestaña Litigantes (trae RUT).
5. Leer "Proc." en el encabezado del detalle.
6. Los enlaces a documentos vencen. Una sesión quieta 2 horas devuelve una página en blanco al abrir un PDF. Si pasa, recargar desde la portada.
7. Ante cualquier CAPTCHA o la página "La URL solicitada ha sido rechazada" / "The requested URL was rejected", detenerse y avisar. No reintentar.

Documento según el procedimiento (regla vieja de 8edd5ee^ más lo aprendido).
| Procedimiento | Cuaderno | Documento | Qué número va a Deuda |
|---|---|---|---|
| Ejecutivo Obligación de Dar | 2 Apremio Ejecutivo Obligación de Dar (Claude lo cambia solo con el selector) | Folio con etapa Mandamiento y trámite Mandamiento, buscando desde los folios bajos (en las 2 causas fue el folio 1) | La suma que manda pagar el mandamiento, en la moneda en que viene |
| Desposeimiento | Apremio | Mandamiento | Igual que el ejecutivo (sin caso medido todavía) |
| Ley de Bancos | 1 Principal (no hay Apremio ni mandamiento) | El escrito más reciente que traiga la liquidación del crédito ("Presenta bases corregidas", "Propone nueva liquidación", "Solicita liquidación"). Si no hay, "Propone bases de remate" | La liquidación del crédito (es deuda). El mínimo de las bases no es deuda, se anota solo en la observación si sirve |
| Otros (ordinarios, liquidación concursal, partición, arbitral, mínima cuantía) | Ninguno | Ninguno | Celda vacía y la observación dice el procedimiento |

Columnas de salida (decisión de Diego). Deuda UF y Deuda CLP. Si el documento trae una sola moneda, la otra queda en blanco y no se convierte. Una columna de observación con el documento usado (folio, fecha, nombre del trámite) o por qué no hay deuda.

Lectura del monto. El lector viejo de modulo3_extractor.py sirve de base, con dos correcciones conocidas. Aceptar "U.F." antes del número (falló en C-8703-2020). Incluir "precio mínimo para comenzar las posturas" y "liquidación... la suma de ... Unidades de Fomento" para Ley de Bancos. Los PDF vistos traen texto, ninguno escaneado (n=6).

No se guarda. RUT, nombres o domicilios de demandados, teléfonos ni correos que salen en los documentos.

## 12. Plan de V1 y V2 (fijado el 26 de Noviembre, 15.40, para el chat siguiente)

V1, flujo completo con el PC de Diego prendido y Diego presente. Entrada, el Excel del día bajado de la Gmail del robot con el conector Gmail (búsqueda subject:"Remates El Mercurio" has:attachment del día, herramienta download_gmail_attachment). Recorrer en Chrome todas las causas de la tabla principal con las reglas de la sección 11 (o primero 5, a decisión de Diego). Salida, una copia del Excel con las columnas Deuda UF, Deuda CLP y Observación deuda, en D:\Mercurio\INFORMES_REPORTES, y además como borrador en la Gmail del robot si Diego lo aprueba (no se envía nada sin su aprobación en el momento). Medir por causa la hora, el tiempo, si apareció CAPTCHA o F5 y el documento usado. Anotar todo aquí. Es la primera vez con más de 4 causas seguidas, que es el dato que falta.

V2, el disparo con el PC apagado (pedido por Diego para el 27 de Noviembre). Una tarea programada de una sola vez, temprano (propuesta 6.30), que solo haga la parte de Gmail (bajar el Excel del día y armar la lista de causas) y termine con un mensaje que diga cuántas causas hay y que, al prender el PC con Chrome y Claude abiertos, se responda "sigue" en esa misma conversación. Diego prende el PC, entra a esa tarea y responde. Se mide si la tarea corrió con el PC apagado, si al responder la sesión alcanza el Chrome de Diego y qué tuvo que hacer Diego. La tarea no se crea sin el visto bueno de Diego.

Criterios de aprobado propuestos para V3 (piloto de 5 días hábiles), a confirmar por Diego antes de partir. Los 5 días terminan. Cada causa de la principal tiene Deuda o una observación que dice por qué no. Diego compara a mano 5 causas por día con el PDF y no aparece ningún monto equivocado. No más de 1 CAPTCHA en los 5 días. No más de 30 minutos de trabajo diario. Nada de RUT, teléfonos ni correos guardados.

Después de V3. Decidir entre A (PC de Diego) y D (PC del abogado con su propia cuenta, plan Team de dos puestos o cuenta pagada de la oficina) y la forma de entrega (Excel completo, borrador o segundo correo).

## 13. Estado al cierre del chat del 25 y 26 de Noviembre (15.40, verificado)

main y origin/main en 0cf5aa7 (bitácora hasta la sección 9e). Esta bitácora tiene sin commit las secciones 9f a 13. Exploracion_PJUD/prueba_nube (script y flujo de la prueba en la nube) sin seguimiento en main. Rama prueba-ojv-nube en GitHub en 1f7f084 con la prueba. Worktree D:\Mercurio_prueba_ojv en esa rama (desde la terminal Linux aparece como prunable porque no ve D:, desde Windows está bien). Resultados de la prueba en la nube en INFORMES_REPORTES\prueba_ojv_nube. Excel del 25 y del 26 de Noviembre en INFORMES_REPORTES. Conector Gmail conectado a la Gmail del robot en la cuenta de Claude de Diego. Supabase con la corrida del 26 de Noviembre a las 5.07 (informe, captura y enviado). El robot no se tocó en toda la fase.


## 14. V1, 10 causas seguidas en el Chrome de Diego (27 de Noviembre, 12.49 a 13.02, verificado)

Contexto. Este chat es el "chat siguiente" de la sección 12. El correo del robot del 27 de Noviembre (5.06) trae solo 3 causas en la principal (verificado con el conector Gmail, adjunto guardado en INFORMES_REPORTES como "Reporte 27 de noviembre del 2026 (desde Gmail).xlsx"). Como V1 pedía 10 seguidas, Diego eligió las 10 primeras de la principal del Excel del 26, que nunca se habían revisado. Aclaración de la confusión 10 contra 13. El Excel del 25 trae 10 causas en la principal y el del 26 trae 13.

Método. Igual que la sección 6 y la regla 11, con estos cambios. Pestaña nueva del grupo de Claude, ventana visible, Diego presente. Antes de cada causa se recargó home/index.php y se entró a Consulta causas. El formulario se llenó con un script en la página (los mismos menús, con pausas fijas de 2,5, 3, 1,5, 1 y 1 segundos, unos 9 segundos), que además abrió el detalle y cambió solo al cuaderno de Apremio en los ejecutivos. Los PDF se abrieron con un clic en el ícono y se leyeron en pantalla con captura y zoom, sin descargar al disco. No se abrió Litigantes.

### Resultados por causa (Excel del 26 de Noviembre, tabla principal, filas 1 a 10)

| # | Causa | Procedimiento | Documento que da el monto | Deuda UF | Deuda CLP | Otros PDF abiertos |
|---|---|---|---|---|---|---|
| 1 | C-9050-2023, 4° Civil | Ejecutivo Obligación de Dar | Mandamiento folio 1 (14/07/2023) | | $21.118.543 | |
| 2 | C-765-2026, 8° Civil | Ejecutivo Obligación de Dar (demandante Banco Santander) | Mandamiento folio 1 (09/03/2026) | 1.810,0666 | | |
| 3 | C-6679-2024, 8° Civil | Ejecutivo Obligación de Dar | Mandamiento folio 1 (22/04/2024) | | $49.109.773 | |
| 4 | C-1132-2026, 9° Civil | Ley de Bancos | Bases folio 24 (07/11/2026), citan la liquidación del 16/09/2026 | 894,5450 | $36.625.123 (al 16/09/2026) | |
| 5 | C-14570-2023, 15° Civil | Ejecutivo Obligación de Dar | Mandamiento corregido folio 4 (22/12/2023) | 1.471,3168 | $53.070.220 (al 18/08/2023) | Folio 1, decía $11.182.577 |
| 6 | C-20293-2024, 17° Civil | Ejecutivo Obligación de Dar | Resolución "Rectifica mandamiento" folio 4 (16/12/2024) | 1.991,5724 | $75.615.523 (al 28/10/2024) | Folio 1, mismo monto |
| 7 | C-20020-2023, 17° Civil | Ejecutivo de Desposeimiento | Mandamiento folio 3 (21/03/2024) | 1.399,4733 | $51.163.358 (al 29/11/2023) | Folio 1, mismo monto, nombraba mal al banco |
| 8 | C-10770-2024, 18° Civil | Ejecutivo de Desposeimiento | Mandamiento folio 7 (11/06/2025) | 1.614,7295 | $60.024.081 (al 12/04/2024) | Folio 1, mismo monto, texto cortado y banco equivocado |
| 9 | C-3719-2021, 19° Civil | Ejecutivo Obligación de Dar | Mandamiento folio 1 (26/04/2021) | | $11.778.790 | |
| 10 | C-12810-2022, 22° Civil | Ejecutivo Obligación de Dar | Mandamiento folio 1 (05/07/2023) | 1.985,0457 | $65.809.585 (al 05/07/2022) | |

Control de los montos. Donde el documento trae UF y pesos, el cociente da un valor de la UF que calza con su fecha (36.069,88 en agosto del 2023, 37.967,75 en octubre del 2024, 36.559,01 en noviembre del 2023, 37.172,84 en abril del 2024, 33.152,68 en julio del 2022 y 40.942,74 en septiembre del 2026, este último escrito en el mismo documento). Ningún PDF venía escaneado (n=13 PDF abiertos hoy, 19 en total con la sección 6).

Salida. Copia del Excel del 26 con tres columnas nuevas (Deuda UF, Deuda CLP y Observación deuda) en INFORMES_REPORTES, "Reporte 26 de noviembre del 2026 (V1 con Deuda).xlsx". Las filas 11 a 13 (Buin y dos de Antofagasta) dicen que no se revisaron. El original no se tocó. No se hizo borrador en Gmail.

### CAPTCHA y bloqueo

0 CAPTCHA, 0 páginas de F5, 0 clics de Diego en 10 causas seguidas, 10 búsquedas y 15 PDF pedidos (13 abiertos con contenido, 1 clic que no abrió nada por caer fuera del ícono y 1 que se reemplazó en la misma pestaña). Las 10 salieron en la primera búsqueda con el rol, el año y el tribunal que leyó el Mercurio. Acumulado con la sección 6, 14 causas distintas y 0 CAPTCHA (n=14, en 2 días, la sesión más larga de 10 seguidas).

### Tiempos

Total. De 12.49.13 (portada de la causa 1) a 13.02.40 (cierre del PDF de la causa 10), unos 13 minutos y medio para 10 causas, en promedio 81 segundos por causa. Desde la causa 3, con el método ya armado, el promedio baja a 73 segundos (n=8).

| Causa | Duración total | Qué la alargó |
|---|---|---|
| 1 | 2 min 10 s | Reconocer el formulario y armar el script |
| 2 | 1 min 33 s | Un reintento porque el formulario no había cargado a los 3 s |
| 3 | 1 min 6 s | |
| 4 | 1 min 25 s | Ley de Bancos, PDF de 7 páginas, hubo que avanzar a la página 2 |
| 5 | 1 min 41 s | Dos mandamientos y un clic que no abrió |
| 6 | 1 min 24 s | Dos PDF |
| 7 | 1 min 18 s | Dos PDF |
| 8 | 1 min 8 s | Dos PDF |
| 9 | 53 s | |
| 10 | unos 50 s | |

En qué se va el tiempo de una causa simple (causa 9, medida). Portada y Consulta causas 5 s. Formulario 9 s (pausas fijas puestas por Claude). Búsqueda 3,5 s. Detalle 2 s. Cambio a Apremio 2 s. Hasta aquí unos 22 segundos de máquina. Desde que se pide el PDF hasta pasar a la causa siguiente, 27 segundos, que son de Claude (captura, zoom para confirmar la cifra, anotar y cerrar).

Lo que tarda el PJUD (n=9, la causa 6 no tiene tiempos finos). Búsqueda entre 2,0 y 6,0 s, promedio 3,2 s. Detalle entre 1,5 y 3,0 s, promedio 2,3 s. Cambio de cuaderno 2 s. Abrir el PDF menos de 3 s.

Conclusión de tiempos (n=1 sesión). El PJUD respondió rápido y parejo, y la mayor parte del tiempo es de Claude leyendo y decidiendo, no de espera de la página. Lo que más agrega es abrir un segundo PDF cuando hay rectificación (4 de 10 causas) y los PDF largos de Ley de Bancos. Proyección para un día de 13 causas, unos 16 a 18 minutos (supuesto, 13 por 73 a 81 segundos), dentro del tope de 30 minutos propuesto para V3. La sección 9b estimaba 20 a 25 minutos para 10 causas.

### Lo aprendido (se suma a la sección 11, que no se reescribe)

1. El demandante no dice el procedimiento (n=10). Las 10 causas tienen un banco como demandante y solo 1 es Ley de Bancos. 7 son ejecutivos y 2 de desposeimiento. El procedimiento siempre se lee en "Proc." del detalle.
2. Corrección a la regla del mandamiento de la sección 11 (n=4 causas con rectificación de 10). La regla decía tomar el folio con etapa Mandamiento y trámite Mandamiento buscando desde los folios bajos. En 4 de 10 causas hay una resolución "Rectifica mandamiento", y en 1 de esas 4 (C-14570-2023) el monto cambió de $11.182.577 a 1.471,3168 UF. Regla nueva propuesta. Tomar el mandamiento más reciente del cuaderno de Apremio, que puede ser un folio "Mandamiento" posterior (causas 5, 7 y 8) o la misma resolución "Rectifica mandamiento" cuando trae el texto completo (causa 6). Si hay rectificación, conviene abrir también el folio 1 para dejar constancia en la observación.
3. Desposeimiento (n=2, primeros casos). Tiene tres cuadernos ("1 - Principal", "1 - Gestión preparatoria" y "2 - Apremio de desposeimiento"). El mandamiento está en el Apremio igual que en el ejecutivo y trae UF y pesos.
4. Ley de Bancos (n=1 hoy, 2 en total con C-1118-2026). Las bases de remate citan la liquidación del crédito con su fecha, en UF y en pesos, y fijan el mínimo igual a esa liquidación. En C-1132-2026 hay un folio 20 "Ordena liquidar el crédito" (03/09/2026) y la liquidación se practicó el 16/09/2026, pero no aparece como folio aparte. Se tomó de las bases.
5. Advertencia de negocio, sin decidir. El monto del mandamiento es lo que se demandó al inicio (en estas causas entre el 2021 y el 2026), sin intereses ni costas. No es la deuda de hoy. Para Ley de Bancos la liquidación es más reciente. La observación del Excel dice siempre la fecha del documento para que el abogado lo sepa. Diego decide si la columna se llama igual o se aclara.

### Tropiezos de la herramienta (no del PJUD)

1. Al recargar la portada, el formulario de Consulta causas a veces tarda más de 3 segundos (1 de 10). Se resolvió esperando hasta que aparezca.
2. Al cerrar una pestaña dentro de un lote de acciones, la extensión pierde el grupo y hay que volver a pedir el contexto de pestañas.
3. Dos clics seguidos a PDF distintos abren en la misma pestaña y queda solo el segundo. Hay que abrir de a uno.
4. La búsqueda dentro del visor de PDF (Ctrl+F) no se ve en la captura. Se avanzó por páginas.
5. Una salida del script fue bloqueada por el filtro de la extensión (causa 6), por eso esa causa no tiene tiempos finos. Desde la causa 7 el script limpia los textos antes de devolverlos.
6. El navegador de Diego tiene un zoom del 90% (devicePixelRatio 0,9). Las coordenadas del script hay que dividirlas por 1,81 para hacer clic en la captura.

Siguiente paso, sin decidir. V2 (tarea programada con el PC apagado) en un día hábil, solo con el visto bueno de Diego. Fijar con Diego la regla nueva del mandamiento, el nombre de la columna y los criterios de V3.

## 14b. V1 queda como tanda de referencia (27 de Noviembre, 13.15, decisión de Diego)

Diego pide guardar V1 como referencia. Es la primera tanda de 10 causas revisada completa y sin problemas (10 de 10 con monto, 0 CAPTCHA, 0 F5, 0 clics de Diego). Las tandas que vengan se comparan contra esta. Su registro crudo de tiempos va abajo en la sección 14d, tal como se anotó durante la prueba.

## 14c. Observaciones de Diego sobre V1 (27 de Noviembre, 13.12)

1. Paso redundante. Diego vio que después de cada causa se cierra el PDF, se vuelve a la portada (home/index.php), se entra otra vez a Consulta causas y se vuelve a elegir Civil y la Corte de Santiago. Pregunta si es a propósito.
Respuesta de Claude. Fue a propósito, por la regla 2 de la sección 11 ("antes de cada causa, recargar desde home/index.php"). Esa regla salió de un solo caso (n=1, sección 6), una pestaña quieta 2 horas cuyos enlaces a PDF ya no abrían. La clave de los documentos vence a la hora (verificado en la sección 6). Entre causas seguidas, con segundos de diferencia, esa clave está fresca, así que la recarga probablemente sobra (supuesto, nunca se probó buscar 10 causas seguidas sin recargar). Lo que cuesta la recarga en V1. Unos 3 a 5 segundos de portada y Consulta causas más unos 5,5 segundos de volver a elegir Competencia y Corte, en total unos 10 segundos de 73 por causa (14%). Propuesta, sin decidir. En la próxima tanda probar una sola variable, cerrar el detalle y cambiar solo tribunal, rol y año, y recargar desde la portada solo si pasó más de media hora o si un PDF abre en blanco. Si esto está mal, el síntoma sería un PDF en blanco, un formulario que no busca o un CAPTCHA que no aparecía con la recarga.

2. "Espera... cerrando sesión". Al terminar V1 Claude cerró todas sus pestañas del PJUD. Cuando Diego volvió a entrar, la página salió en blanco un momento con el aviso "Espera... cerrando sesión". Diego plantea, como teoría, que el sitio estaba guardando y vigilando lo hecho.
Lo verificado. El sitio da una sesión aunque se entre como Invitado (botón "Invitado" arriba a la derecha en Consulta causas, verificado en la captura de Diego). Lo supuesto (confianza 70%). La sesión de Invitado quedó abierta en Chrome al cerrar la pestaña sin salir, y al volver el sitio la cerró antes de dar una nueva, que es el manejo normal de sesiones. Que el servidor registre las visitas es lo normal en cualquier sitio, y el filtro F5 ve el tráfico, pero este aviso por sí solo no prueba una vigilancia especial. Cómo salir de la duda sin riesgo. Que Diego entre como Invitado, cierre la pestaña a mano y vuelva a entrar. Si aparece el mismo aviso, es el comportamiento normal del sitio y no algo de V1.

3. Diego valida el hallazgo de la rectificación del mandamiento (sección 14, punto 2) como algo que vale la pena cuidar.

## 14d. Registro crudo de tiempos de V1 (tal como se anotó, no se corrige)

```
# V1 PJUD 27-11-2026 (Excel del 26, 10 primeras de la principal)
portada 12:49:13 | consulta 12:49:25 (12 s)
C1 4° 9050-2023 | form 12:49:52 buscar 12:49:55 resultado 12:49:59 (4.0s) | detalle 12:50:06-12:50:09 (3.0s) | Ejecutivo OD, Etapa 8 Terminada, cuadernos Principal/Apremio/Tercería posesión/Tercería prelación | apremio 67 filas | pdf 12:50:35 folio 1 Mandamiento 14/07/2023 docuS | $21.118.543 más intereses y costas | fin 12:51:23 | captcha no
C2 8° 765-2026 | portada 12:51:23+ (form no cargó en 3s, reintento) form 12:51:43 buscar 12:51:52 resultado 12:51:54 (2.5s) | detalle 12:51:57 (2.5s) | Ejecutivo OD (dem. Banco Santander) Etapa 8 Terminada | apremio 12:51:59 (2.0s) 23 filas | pdf 12:52:04 folio 1 Mandamiento 09/03/2026 docuS | 1.810,0666 UF | fin ~12:52:25 | captcha no
C3 8° 6679-2024 | portada 12:52:56 form 12:52:58 buscar 12:53:07 resultado 12:53:09 (2.0s) | detalle 12:53:11 (2.0s) | Ejecutivo OD Etapa 8 Terminada, cuadernos Principal/Apremio/Tercería prelación | apremio 12:53:13 (2.0s) 37 filas | pdf 12:53:20 folio 1 Mandamiento 22/04/2024 docuS | $49.109.773 | fin 12:54:02 | captcha no
C4 9° 1132-2026 | form 12:54:05 buscar 12:54:14 resultado 12:54:16 (2.5s) | detalle 12:54:19 (2.5s) | Ley de Bancos Etapa 6, cuadernos Principal/Medida precautoria, 30 filas | folio 20 Ordena liquidar el crédito 03/09/2026, folio 24 Propone bases 07/11/2026 | pdf 12:54:37 folio 24 docuN 7 páginas, en pág 2 | mínimo = liquidación practicada 16/09/2026 = 894,5450 UF = $36.625.123 (UF $40.942,74) + $650.000 costas | fin ~12:55:20 | captcha no | nota: búsqueda ctrl+F del visor no se pudo ver en la captura, se avanzó por páginas
C5 15° 14570-2023 | portada 12:55:27 form 12:55:30 buscar 12:55:39 resultado 12:55:42 (3.0s) | detalle 12:55:45 (2.5s) | Ejecutivo OD Etapa 2 Excepciones | apremio 12:55:47 (2.0s) 42 filas | 2 mandamientos | pdf 12:56:00 | folio 1 Mandamiento 18/12/2023 = $11.182.577 | folio 3 Resolución Rectifica mandamiento 22/12/2023 | folio 4 Resolución Mandamiento 22/12/2023 = 1.471,3168 UF = $53.070.220 al 18/08/2023 | VALE folio 4 | HALLAZGO regla folio más bajo falla cuando hay Rectifica mandamiento (n=1) | tropiezo herramienta. dos clics seguidos a PDF abren en la misma pestaña (queda el segundo), un clic a 10 px del ícono no abrió nada | fin ~12:57:00 | captcha no
C6 17° 20293-2024 | portada 12:57:08 form ~12:57:11 (salida JS bloqueada por el filtro, sin tiempos finos) | Ejecutivo OD (cuaderno Apremio) | folio 1 Mandamiento 28/11/2024 = 1.991,5724 UF = $75.615.523 al 28/10/2024 | folio 3 escrito Rectifica demanda 16/12/2024 | folio 4 Resolución Rectifica mandamiento 16/12/2024 = mismo monto, agrega segunda deudora | pdf 12:57:45 y ~12:58:15 | fin ~12:58:35 | captcha no
C7 17° 20020-2023 | portada 12:58:32 form 12:58:35 buscar 12:58:44 resultado 12:58:50 (6.0s, la más lenta) | detalle 12:58:52 (2.5s) | Ejecutivo de DESPOSEIMIENTO (primer caso, n=1), Etapa 2 Excepciones, cuadernos 1 Principal / 1 Gestión preparatoria / 2 Apremio de desposeimiento | apremio 12:58:54 (2.0s) 55 filas | 2 mandamientos, 1 rectifica | pdf 12:59:04 folio 3 Resolución Mandamiento 21/03/2024 = 1.399,4733 UF = $51.163.358 al 29/11/2023 | folio 1 Mandamiento 18/03/2024 mismo monto, nombraba mal al banco (Santander en vez de Banco de Chile) | folio 4 Rectifica mandamiento 21/03/2024 | fin ~12:59:40 | captcha no
C8 18° 10770-2024 | portada 12:59:50 form 12:59:52 buscar 13:00:01 resultado 13:00:04 (2.5s) | detalle 13:00:05 (1.5s) | Ejecutivo de DESPOSEIMIENTO, Etapa 8 Terminada, cuadernos 1 Principal / 1 Gestión preparatoria / 2 Apremio de desposeimiento | apremio 13:00:07 (2.0s) 68 filas | 2 mandamientos, 1 rectifica | pdf 13:00:13 folio 7 Resolución Mandamiento 11/06/2025 = 1.614,7295 UF = $60.024.081 al 12/04/2024 | folio 1 Mandamiento 29/04/2025 mismo monto (texto cortado al inicio y banco equivocado) | fin ~13:00:50 | captcha no
C9 19° 3719-2021 | portada 13:00:58 form 13:01:03 buscar 13:01:12 resultado 13:01:15 (3.5s) | detalle 13:01:17 (2.0s) | Ejecutivo OD Etapa 2 Excepciones, 4 cuadernos (incluye Incidente Nulidad de lo Obrado y Tercería de Prelación) | apremio 13:01:19 (2.0s) 104 filas | 1 mandamiento | pdf 13:01:24 folio 1 Mandamiento 26/04/2021 = $11.778.790 (cuantía al pie igual) | fin ~13:01:40 | captcha no
C10 22° 12810-2022 | portada 13:01:51 form 13:01:55 buscar 13:02:04 resultado 13:02:07 (3.0s) | detalle 13:02:10 (2.5s) | Ejecutivo OD Etapa 6 Impugnación de Sentencia, cuadernos Principal/Apremio/Tercería de Pago | apremio 13:02:12 (2.0s) 66 filas | 1 mandamiento | pdf 13:02:17 folio 1 Mandamiento 05/07/2023 = 1.985,0457 UF = $65.809.585 al 05/07/2022 | captcha no
```

## 15. Tanda 2, 10 causas sin recargar la portada entre causas (27 de Noviembre, 13.22 a 13.31, verificado)

Pedido de Diego (13.19). Probar sin el paso redundante de la sección 14c. Una sola variable respecto de V1. Después de cada causa se cierra el detalle con su botón "Cerrar" y se cambian solo tribunal, rol y año (y la Corte cuando cambia). La portada se cargó una sola vez, al inicio. Todo lo demás igual que V1 (mismo script con las mismas pausas, misma lectura de PDF con captura y zoom, Chrome de Diego, Diego presente).

Causas. Las 10 sin revisar que no traen otra novedad, 7 de juzgados civiles de Santiago y 3 de la Corte de San Miguel. Quedan fuera las 2 de Antofagasta (Corte nunca buscada).

### Resultados por causa

| # | Causa (Excel) | Procedimiento | Documento | Deuda UF | Deuda CLP |
|---|---|---|---|---|---|
| 1 | C-17284-2025, 2° Civil (25) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (31/12/2025) | 2.763,8866 | $109.570.387 (al 09/12/2025) |
| 2 | C-8062-2025, 13° Civil (25) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (19/06/2025) | 1.328,8581 | $52.094.001 (al 05/06/2025) |
| 3 | C-12433-2025, 13° Civil (25) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (11/09/2025) | 1.241,2288 | $48.897.538 (al 01/09/2025), más $1.884.045 aparte |
| 4 | C-3331-2018, 14° Civil (25) | Ejecutivo de Desposeimiento | Mandamiento folio 1 (27/05/2020) | | $576.841.400 de capital |
| 5 | C-10441-2018, 22° Civil (25) | Ordinario Mayor Cuantía | Ninguno (regla 11) | | |
| 6 | C-6743-2024, 6° Civil (27) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (13/05/2024) | 2.632,9715 | $97.609.651 (al 28/03/2024) |
| 7 | C-8207-2023, 20° Civil (27) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (02/06/2023) | 2.700,5334 | $97.185.851 (al 18/05/2023) |
| 8 | C-15530-2018, 1° Civil de Puente Alto (25) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (19/10/2018) | | $6.214.320 |
| 9 | C-1176-2019, 2° Letras de Buin (26) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (04/07/2019) | | $7.496.279 |
| 10 | C-4260-2024, 2° Letras de San Bernardo (27) | Ejecutivo Obligación de Dar | Mandamiento folio 1 (03/01/2025, firmado el 29/01/2025) | 2.527,1924 | $94.387.274 (al 16/05/2024) |

Control de los montos. El cociente pesos sobre UF calza con la UF de cada fecha (39.643,59 en diciembre del 2025, 39.202,08 en junio del 2025, 39.394,46 en septiembre del 2025, 37.072,05 en marzo del 2024, 35.987,65 en mayo del 2023 y 37.348,67 en mayo del 2024).

CAPTCHA y bloqueo. 0 CAPTCHA, 0 F5, 0 clics de Diego. Las 10 salieron en la primera búsqueda. Acumulado 24 causas distintas sin CAPTCHA en 3 sesiones (4 del 25, 10 de V1 y 10 de esta tanda).

Salidas. En INFORMES_REPORTES, "Reporte 25 de noviembre del 2026 (con Deuda).xlsx" (las 10 de ese día, incluidas las 4 de la sección 6), "Reporte 27 de noviembre del 2026 (con Deuda).xlsx" (las 3 de ese día) y la fila de C-1176-2019 agregada a "Reporte 26 de noviembre del 2026 (V1 con Deuda).xlsx". En las tres el texto largo queda ajustado y el alto de fila calculado.

### Tiempos, V1 contra tanda 2

| Medida | V1 (con recarga) | Tanda 2 (sin recarga) |
|---|---|---|
| Total de 10 causas | 13 min 27 s | 8 min 38 s |
| Promedio por causa | 81 s | 52 s |
| Causa simple, un solo PDF y ciclo completo | 66 y 53 s, promedio 60 s (n=2, causas 3 y 9) | 49 a 52 s, promedio 50 s (n=6) |
| De terminar una causa a pedir la búsqueda de la siguiente | 12 a 14 s (portada, Consulta causas y formulario completo) | 2 a 3 s, 6 s cuando cambia la Corte |
| Búsqueda del PJUD, promedio | 3,2 s (n=9) | 3,0 s (n=10) |
| Detalle del PJUD, promedio | 2,3 s (n=9) | 2,2 s (n=10) |
| Causas con dos PDF por rectificación | 4 | 0 |
| Ley de Bancos (PDF largo) | 1 | 0 |

Lectura de la tabla. Sin recargar se ahorran unos 10 segundos por causa, lo mismo que se estimó en 14c, y el PJUD responde igual de rápido (la búsqueda y el detalle no cambiaron). La diferencia total de casi 5 minutos no es solo por la recarga. Unos 1,5 minutos son de la recarga (10 por 10 s). El resto viene de que V1 tuvo 4 PDF extra por rectificaciones y una Ley de Bancos larga, y de que en la causa 1 de V1 se armó el script. Además Claude anotó en paralelo y tardó algo menos por causa, así que parte de la mejora es de Claude y no del PJUD (supuesto, no se puede separar con n=1 tanda).

Proyección (supuesto). Un día de 13 causas tomaría unos 11 a 13 minutos sin recargar, más unos 30 segundos por cada rectificación.

### Lo aprendido (se suma a la sección 11)

1. No recargar funciona (n=10 seguidas). Propuesta de regla, a decidir por Diego. Cargar la portada solo al inicio, y volver a ella solo si pasó más de media hora, si un PDF abre en blanco o si el formulario no responde.
2. Cambiar de Corte sin recargar funciona (n=1, de Santiago a San Miguel). Valores de tribunal de la Corte de San Miguel (value 91) vistos hoy. 1º Juzgado Civil de Puente Alto 364, 2º Juzgado de Letras de Buin 378, 2º Juzgado de Letras de San Bernardo 401.
3. Rectificación del mandamiento. 0 de 10 en esta tanda. Acumulado 4 de 20 (n=20).
4. Desposeimiento. 1 más (C-3331-2018, con 6 cuadernos numerados 0, 0.0, 1.0, 2.0, 3.0 y 4.0). Acumulado 3. El Apremio sigue llevando "Apremio" en el nombre, así que el script lo encontró igual.
5. Primer juicio ordinario (C-10441-2018, n=1). Sin mandamiento, celda vacía por regla 11. Tiene un cuaderno "Cumplimiento incidental", donde se ejecuta la sentencia y podría haber una liquidación. No se abrió para no cambiar el método. Diego decide si se mira.
6. Primer mandamiento con dos montos (C-12433-2025, n=1). UF con su equivalente en pesos y además $1.884.045 aparte. En el Excel van la UF y su equivalente, y la observación avisa el monto aparte sin sumarlo.
7. Lo que dice el demandante sigue sin servir para adivinar el procedimiento. Las 10 tienen un banco como demandante y ninguna es Ley de Bancos (acumulado 20 de 20 con banco y 1 sola Ley de Bancos en V1 y la tanda 2).

### Tropiezos

1. El primer clic a Consulta causas no entró porque la portada seguía cargando (1 de 1 al inicio). Se repitió con más espera.
2. Ninguna salida del script fue bloqueada esta vez.

## 15b. Registro crudo de tiempos de la tanda 2 (tal como se anotó, no se corrige)

```
# Tanda 2 PJUD 27-11-2026, sin recargar portada entre causas (7 Santiago + 3 San Miguel)
T2C1 2° 17284-2025 (Excel 25) | portada 13:22:20, primer clic a Consulta causas no entró, segundo ~13:23:00 | form 13:23:05 (competencia + corte) buscar 13:23:13 resultado 13:23:15 (2.5s) | detalle 13:23:17 (1.5s) | Ejecutivo OD Etapa 8 Terminada | apremio 13:23:19 (2.0s) 21 filas | 1 mandamiento | pdf 13:23:24 folio 1 Mandamiento 31/12/2025 docuS | 2.763,8866 UF = $109.570.387 al 09/12/2025 | fin 13:23:55 | captcha no
T2C2 13° 8062-2025 (Excel 25) | SIN RECARGA cerrar detalle 13:23:56 form 13:23:56 buscar 13:23:58 resultado 13:24:01 (3.0s) | detalle 13:24:03 (2.0s) | Ejecutivo OD Etapa 8 Terminada | apremio 13:24:05 (2.0s) 76 filas | 1 mandamiento | pdf 13:24:11 folio 1 Mandamiento 19/06/2025 | 1.328,8581 UF = $52.094.001 al 05/06/2025 | captcha no
T2C2 fin 13:24:45
T2C3 13° 12433-2025 (Excel 25) | SIN RECARGA cerrar 13:24:46 form 13:24:46 buscar 13:24:48 resultado 13:24:51 (2.5s) | detalle 13:24:53 (2.0s) | Ejecutivo OD Etapa 2 Excepciones | apremio 13:24:55 (2.0s) 33 filas | 1 mandamiento | pdf 13:24:59 folio 1 Mandamiento 11/09/2025 | 1.241,2288 UF = $48.897.538 al 01/09/2025 MÁS $1.884.045 aparte (monto doble, n=1) | captcha no
T2C3 fin 13:25:34
T2C4 14° 3331-2018 (Excel 25) | SIN RECARGA cerrar 13:25:35 form 13:25:35 buscar 13:25:38 resultado 13:25:40 (2.0s) | detalle 13:25:42 (2.5s) | Ejecutivo de DESPOSEIMIENTO Etapa 6 Impugnación de Sentencia, 6 cuadernos (0 Medida prejudicial / 0.0 Gestión preparatoria / 1.0 Principal / 2.0 Apremio de desposeimiento / 3.0 Tercería de Dominio / 4.0 Incidente Nulidad) | apremio 13:25:44 (2.0s) 113 filas | 1 mandamiento | pdf 13:25:49 folio 1 Mandamiento 27/05/2020 | $576.841.400 por capital (local comercial) | captcha no
T2C4 fin 13:26:23
T2C5 22° 10441-2018 (Excel 25) | SIN RECARGA cerrar 13:26:24 form 13:26:24 buscar 13:26:27 resultado 13:26:30 (3.0s) | detalle 13:26:32 (2.5s) | ORDINARIO MAYOR CUANTÍA (primero, n=1) Etapa 10 Terminada, cuadernos Principal / Medida precautoria / Cumplimiento incidental / Incidente Nulidad, 117 filas | sin documento por regla 11, celda vacía | ojo cuaderno Cumplimiento incidental podría traer liquidación, no se abrió | fin ~13:26:45 | captcha no
T2C5 fin 13:26:58
T2C6 6° 6743-2024 (Excel 27) | SIN RECARGA cerrar 13:26:58 form 13:26:58 buscar 13:27:01 resultado 13:27:04 (3.5s) | detalle 13:27:06 (2.0s) | Ejecutivo OD Etapa 2 Excepciones, cuadernos Principal/Apremio/Incidente General | apremio 13:27:08 (2.0s) 43 filas | 1 mandamiento | pdf 13:27:13 folio 1 Mandamiento 13/05/2024 | 2.632,9715 UF = $97.609.651 al 28/03/2024 | captcha no
T2C6 fin 13:27:47
T2C7 20° 8207-2023 (Excel 27) | SIN RECARGA cerrar 13:27:48 form 13:27:48 buscar 13:27:51 resultado 13:27:53 (2.5s) | detalle 13:27:55 (2.0s) | Ejecutivo OD Etapa 2 Excepciones | apremio 13:27:57 (2.0s) 58 filas | 1 mandamiento | pdf 13:28:03 folio 1 Mandamiento 02/06/2023 (nomenclatura Ordena despachar mandamiento) | 2.700,5334 UF = $97.185.851 al 18/05/2023 | captcha no
T2C7 fin 13:28:39
T2C8 1° Civil Puente Alto 15530-2018 (Excel 25, Corte San Miguel) | SIN RECARGA, CAMBIO DE CORTE cerrar 13:28:40 form 13:28:40 corte 91 tribunal value 364 buscar 13:28:46 resultado 13:28:49 (3.5s) | detalle 13:28:51 (2.0s) | Ejecutivo OD Etapa 8 Terminada | apremio 13:28:53 (2.0s) 43 filas | 1 mandamiento | pdf 13:28:58 folio 1 Mandamiento 19/10/2018 | $6.214.320 | captcha no
T2C8 fin 13:29:38
T2C9 2° Letras Buin 1176-2019 (Excel 26, Corte San Miguel) | SIN RECARGA cerrar 13:29:39 form 13:29:39 tribunal value 378 buscar 13:29:41 resultado 13:29:45 (3.5s) | detalle 13:29:47 (2.5s) | Ejecutivo OD Etapa 8 Terminada | apremio 13:29:49 (2.0s) 126 filas | 1 mandamiento | pdf 13:29:54 folio 1 Mandamiento 04/07/2019 | $7.496.279 | captcha no
T2C9 fin 13:30:29
T2C10 2° Letras San Bernardo 4260-2024 (Excel 27, Corte San Miguel) | SIN RECARGA cerrar 13:30:29 form 13:30:29 tribunal value 401 buscar 13:30:32 resultado 13:30:35 (3.5s) | detalle 13:30:38 (2.5s) | Ejecutivo OD Etapa 8 Terminada | apremio 13:30:40 (2.0s) 41 filas | 1 mandamiento | pdf 13:30:44 folio 1 Mandamiento fechado 03/01/2025, firmado 29/01/2025 | $94.387.274 = 2.527,1924 UF al 16/05/2024 | fin 13:30:58 | captcha no
```

## 16. Decisiones de Diego después de V1 y la tanda 2 (27 de Noviembre, 13.46)

1. Regla de recarga, fija. Corrige la regla 2 de la sección 11 (que se conserva arriba). La portada se carga solo al inicio. Se vuelve a ella solo si pasaron 30 minutos, si un PDF abre en blanco o si el formulario no responde. Base, tanda 2 (n=10 sin recarga, 0 CAPTCHA).
2. Regla del mandamiento, fija. Corrige la fila de Ejecutivo Obligación de Dar y Desposeimiento de la sección 11 (que se conserva arriba). Se usa el mandamiento más reciente del cuaderno de Apremio. Puede ser un folio "Mandamiento" posterior o la resolución "Rectifica mandamiento" cuando trae el texto completo. Si hay rectificación, se abre también el folio 1 y se deja en la observación. Base, 4 rectificaciones en 20 causas y 1 con monto distinto.
3. Flujo de producción. GitHub Actions corre el robot y todo termina en el informe por correo, que ya trae los datos de inciti (van por API). El PJUD entra en acción sobre ese Excel cuando el abogado prende su PC. Para entonces el Excel ya está cargado en la tarea programada de Claude, que lo saca de Gmail con el conector. Por eso el robot no necesita columnas de Deuda. Las agrega Claude después.
4. Orden del merge. Primero inciti, porque va antes que el PJUD en la cadena. Cuando inciti funcione bien en main, se agrega el PJUD, que queda listo en esta bifurcación y solo hay que acoplarlo a la cadena de producción.

## 17. Entregable del PJUD, pasos 1 a 3 (27 de Noviembre, 14.15)

Diego pidió armar de corrido hasta la prueba en frío el documento que seguirá la tarea programada sin esta conversación. Las rutas del PC del abogado quedan como espacios {{...}} hasta que Diego entregue sus datos al instalar. Archivos en Exploracion_PJUD/instrucciones.

1. INSTRUCCIONES_PJUD.md. El procedimiento completo en formato de skill (Gmail, lista de causas, PJUD sin recarga, documento según el procedimiento, lectura del monto, observación, Excel, entrega, mensajes al abogado, reglas que nunca se rompen y datos útiles del PJUD).
2. pjud_pagina.js. El script de la página de la tanda 2, ahora busca la Corte y el tribunal por su nombre (iguala ° y º), aplica la regla nueva del mandamiento (el más reciente, o la rectificación si tiene fecha posterior, y devuelve el más antiguo para comparar), detecta CAPTCHA y bloqueo en cada espera y devuelve un JSON con estado. Sintaxis comprobada. Todavía no se ejecutó en el PJUD en esta versión (eso es la prueba en frío).
3. excel_deuda.py. Agrega Deuda UF, Deuda CLP y Observación deuda a una copia, buscando las columnas por su nombre. Pruebas hechas el 27 de Noviembre. Con el Excel real del 26 y los resultados de V1 da 0 diferencias contra la copia hecha a mano. Con 3 columnas de inciti simuladas, las de Deuda quedan al final y no hay diferencias. Un resultado que no calza se avisa y termina con error. Se niega a escribir sobre el archivo de entrada. Corre igual en el PC de Diego.
4. ejemplo_resultados_26nov.json. Los resultados de V1 más C-1176-2019 en el formato que usa excel_deuda.py.

Siguiente. Prueba en frío, otra instancia de Claude sin esta conversación sigue solo el documento sobre 3 causas nuevas.

## 18. Prueba en frío del entregable (27 de Noviembre, 14.18 a 14.28)

Diego eligió 3 causas con respuesta conocida (C-1132-2026 Ley de Bancos, C-14570-2023 con rectificación y C-10441-2018 ordinario) más las 2 de Antofagasta. Otra instancia de Claude, sin esta conversación, siguió solo INSTRUCCIONES_PJUD.md versión 1 en el Chrome de Diego.

Resultado contra lo conocido (verificado en sus resultados_26.json y resultados_25.json). Las 3 conocidas dieron exactamente lo mismo que V1 y la tanda 2. C-1132-2026 894,5450 UF y $36.625.123. C-14570-2023 1.471,3168 UF y $53.070.220, con el folio 1 comparado. C-10441-2018 sin monto por ordinario. Las 2 de Antofagasta quedaron sin revisar porque el script no encontró el tribunal por nombre. 0 CAPTCHA. Unos 4 minutos y medio de trabajo efectivo para 5 causas, más una pausa de 4 min 38 s sin causa clara entre la primera y la segunda.

### Evaluación de los 16 hallazgos de la instancia (no se aceptan a ciegas)

| # | Hallazgo | Peso | Decisión |
|---|---|---|---|
| 1 | Tribunales de Antofagasta no calzan por nombre ("1° Juzgado de Letras de Antofagasta" contra "1º Juzgado de Letras Civil de Antofagasta") | Alto, se perdieron 2 de 5 | Aceptado. pjudCausa ahora busca por número del juzgado y ciudad cuando no hay calce exacto, solo si hay un único candidato, y lo marca tribunal_aproximado. Probado en el navegador |
| 2 | Contradicción entre 4a y 5 sobre qué va en resultados.json | Medio | Aceptado. Toda causa buscada va al JSON, "No revisada." solo para las no buscadas. Observación con indicación para el abogado |
| 3 | Salida truncada ("[TRUNCATED]") | Medio | Aceptado. Lo esencial (estado, tipo, objetivo, comparar) va primero y desc se acortó a 40 caracteres. Se agregó qué hacer |
| 4 | Coordenadas de comparar quedan viejas tras el scroll del objetivo | Medio, falla silenciosa posible | Aceptado. Nueva función pjudClic que calcula el clic de un folio justo antes de abrirlo. Probada en 3 folios |
| 5 | tabs_context_mcp sin createIfEmpty falla al inicio | Bajo | Aceptado, paso 3.1 corregido |
| 6 | tabs_context dentro del mismo browser_batch no recupera el grupo | Bajo, también me pasó a mí | Aceptado, paso 4c dice que va en llamada sola |
| 7 | Pegar el script entero en cada causa | Medio, lento y riesgoso | Aceptado. El script se carga una vez y deja window.pjudCausa y window.pjudClic |
| 8 | El techo del control de UF (41.000) ya está al borde | Medio | Aceptado. Se compara contra el valor de UF que cite el documento y si no, rango de 30.000 a 45.000 revisado cada año |
| 9 | Ordinario con cuaderno de cumplimiento incidental | Decisión de Diego | Queda marcado como pendiente en las instrucciones |
| 10 | No dice de dónde sacar la hora de cada PDF | Bajo | Aceptado, se saca de la página con new Date() |
| 11 | excel_deuda.py ajusta también las tablas secundarias y quedan filas altas | Cosmético | Rechazado. Diego pidió el 27 de Noviembre que el texto largo de toda la hoja quede ajustado |
| 12 | Cita una bitácora que la tarea no tendrá | Bajo | Aceptado, ahora dice que si algo no calza se detiene y avisa |
| 13 | No dice qué hacer con "Aprueba bases" | Bajo | Aceptado como aclaración, no se abre |
| 14 | La prueba no fue del todo fría (2 causas son los modelos 2 y 3) | Válido | Se acepta como límite. La próxima prueba usa causas nuevas del correo |
| 15 | Pausa de 4 min 38 s sin causa | Desconocido | Pregunta para Diego, si vio algo en pantalla a las 14.20 |
| 16 | Datos nuevos (C.A. de Antofagasta value 15, values 267, 273 y 280) | Dato | Agregado a datos útiles |

### Verificación después de corregir (27 de Noviembre, 14.34 a 14.36, en el Chrome de Diego, hecha por Claude)

1. El primer clic a Consulta causas no entró otra vez (2 de 3 sesiones) y el script se cargó en la portada, donde se pierde. Se agregó al paso 3 comprobar /indexN.php antes de cargar el script.
2. C-4292-2020. Tribunal aproximado "1º Juzgado de Letras Civil de Antofagasta", Ejecutivo Obligación de Dar, etapa 8 Terminada, mandamiento folio 1 del 10/11/2020, $7.383.110 (también en palabras). pjudClic dio [123,654], calzó con la fila.
3. C-1962-2026. Tribunal aproximado "2º Juzgado de Letras Civil de Antofagasta", Ejecutivo Obligación de Dar, etapa 8 Terminada, mandamiento folio 1 del 07/08/2026, $113.625.224.
4. C-20020-2023. El script eligió solo objetivo folio 3 (21/03/2024) y comparar folio 1 (18/03/2024), lo mismo que se decidió a mano en V1. pjudClic dio [118,654] para el folio 1 y [118,613] para el folio 3, las dos calzan con sus filas. No se reabrieron los PDF (montos ya conocidos).
5. 0 CAPTCHA. Acumulado 25 causas distintas sin CAPTCHA (las 2 de Antofagasta son nuevas).
6. El Excel "Reporte 26 de noviembre del 2026 (V1 con Deuda).xlsx" queda con 13 de 13.

## 18b. Reporte de la instancia de la prueba en frío (tal como lo entregó, no se corrige)

La instancia no pudo guardar su reporte como archivo, lo guarda Claude aquí. Sus archivos quedaron en la nube de Claude (resultados_26.json, resultados_25.json, registro_pjud_2026-11-27.md y dos Excel de salida).

Resumen de su tabla. C-1132-2026 Ley de Bancos, folio 24 Propone bases del 07/11/2026, página 2 de 7, 894,5450 UF y $36.625.123. C-14570-2023 Ejecutivo, folio 4 del 22/12/2023 con folio 1 del 18/12/2023 por $11.182.577 comparado, 1.471,3168 UF y $53.070.220. C-4292-2020 y C-1962-2026 TRIBUNAL_NO_ENCONTRADO. C-10441-2018 Ordinario Mayor Cuantía etapa 10 Terminada, sin documento.

Sus tiempos. Entrada al PJUD 14:18:40 a 14:19:06 (sin aviso semanal, Consulta causas al primer clic, ANCHO 1568). C-1132 de 14:19:31 a 14:20:09 (búsqueda 1,5 s, detalle 1,5 s). Pausa sin explicación de 14:20:09 a 14:24:47. C-14570 de 14:24:47 a 14:25:41 (búsqueda 2,5 s, detalle 2,0 s, apremio 2,0 s, salida del script truncada). C-4292 14:26:06, Corte Antofagasta value 15, TRIBUNAL_NO_ENCONTRADO. C-1962 14:26:36, TRIBUNAL_NO_ENCONTRADO. C-10441 de 14:27:01 a 14:27:19. Excel 14:27:31. Total de punta a punta cerca de 9 minutos, unos 4 min 30 s efectivos.

Salida de excel_deuda.py. Excel del 26, 13 causas, 4 llenas, 9 sin revisar, código 0. Excel del 25, 10 causas, 1 llena, 9 sin revisar, código 0. Sin ATENCIÓN. Columnas en K, L y M, entradas sin cambios (md5 igual).

Opciones de tribunal de la C.A. de Antofagasta que vio. Juzgado de Letras Tocopilla, Juzgado de Letras y Gar. de María Elena, 1º, 2º y 3º Juzgado de Letras de Calama, Juzgado de Letras y Gar. de Taltal, 1º, 2º y 3º Juzgado de Letras Civil de Antofagasta, 4 ° Juzgado de Letras Civil de Antofagasta, Juzgado de Letras y Garantía Mejillones.

Sus 16 problemas, en sus palabras resumidas. 1) Antofagasta se pierde por el nombre. 2) Las instrucciones se contradicen sobre las causas sin revisar. 3) Salida truncada en C-14570. 4) Coordenadas de comparar pueden quedar viejas. 5) tabs_context sin createIfEmpty falla. 6) Se pierde el grupo al cerrar el PDF dentro de browser_batch. 7) Hay que pegar el script entero por causa. 8) El techo del control de UF está al borde. 9) Ordinario con cuaderno de cumplimiento, duda de criterio. 10) No dice de dónde sacar la hora. 11) excel_deuda.py reajusta toda la hoja. 12) Cita una bitácora que la tarea no tiene. 13) No dice qué hacer con Aprueba bases. 14) La prueba no fue del todo fría. 15) Pausa de 4 min 38 s sin causa clara. 16) Datos nuevos, marco de captura cambió de 1568x783 a 1568x749, C.A. de Antofagasta value 15, values 267, 273 y 280.

Lo que puso sin confirmación. Incluyó en resultados.json las 2 de Antofagasta con montos null. Agregó al modelo 2 la fecha del folio 1. Horas de PDF aproximadas. Escribió registro_pjud_2026-11-27.md en la carpeta de salida.

## 18c. La pausa de 4 min 38 s de la prueba en frío (27 de Noviembre, 14.47)

Diego no vio nada en pantalla a las 14.20 porque no estaba mirando. En ese rato navegó en Chrome viendo otras páginas y fue a la cocina (dicho por Diego). Supuesto (confianza 60%). Si navegó en la misma ventana de Chrome, la pestaña del PJUD dejó de ser la visible y la extensión pudo quedar esperando, como cuando la ventana estaba minimizada el 25 de Noviembre (sección 6). Si esto es así, durante la revisión nadie debe usar esa ventana de Chrome. Queda por confirmar en V2.

## 19. V2a, primera tarea programada de verdad con el PC prendido (27 de Noviembre, 15.31 a 15.48, verificado)

Tarea de una sola vez creada a las 15.18 para las 15.31 (la primera, para las 15.01, no se creó porque la tarjeta de aprobación se aprobó después de esa hora). Atada al PC de Diego, con aprobación automática y aviso al celular. Diego imitó al abogado. No vio el aviso a las 15.31 (estaba en su pieza), abrió la tarea después, copió su mensaje a este chat y escribió "sigue" en la conversación de la tarea.

Lo verificado en su reporte (Exploracion_PJUD/v2a_27nov/REPORTE_V2A.md, resultados.json y salida_excel_deuda.txt).
1. Parte A sola, sin el PC. Partió a las 15:31:49 y a las 15:32:09 tenía el correo de las 5:06, el adjunto (md5 39bc45aade8796d8f5fd21df2145e168) y la lista de 3 causas, igual que el correo. Tenía Gmail, Claude in Chrome y las herramientas del PC (las de consola diferidas).
2. Parte B con el PC. "sigue" a las 15:43:45. Primer clic a Consulta causas entró a la primera. Las 3 causas de 15:45:06 a 15:46:52, unos 35 segundos por causa. 0 CAPTCHA. Acumulado 25 causas distintas sin CAPTCHA (estas 3 ya estaban revisadas en la tanda 2).
3. Montos iguales a la tanda 2 en las 3 causas (C-6743-2024 2.632,9715 UF y $97.609.651, C-8207-2023 2.700,5334 UF y $97.185.851, C-4260-2024 2.527,1924 UF y $94.387.274).
4. excel_deuda.py dijo "Tabla principal 3 causas. Llenas 3. Sin revisar 0." Salida "Reporte 27 de noviembre del 2026 (V2a con Deuda).xlsx" en INFORMES_REPORTES, sin pisar nada.
5. Pidió una vez acceso a D:\Mercurio, porque la tarea se creó sin carpetas conectadas. Diego lo aprobó.
6. Repitió dos veces su mensaje final (detalle menor de la tarea).

Decisiones de Diego (27 de Noviembre, 16.09). Si la fecha del texto del mandamiento difiere de la firma o del PJUD, va la del texto y la firma aparte. La etapa del PJUD no se menciona en la observación. La observación de C-4260-2024 en la copia V2a quedó con la regla anterior (fecha del PJUD y etapa Terminada), se deja como la produjo la tarea.

### Evaluación de los 10 puntos de la tarea

| # | Punto | Peso | Decisión |
|---|---|---|---|
| 1 | Qué fecha usar si el texto y el PJUD difieren | Medio | Resuelto por Diego, regla en 4e y modelo 7 |
| 2 | Etapa Terminada | Medio | Resuelto por Diego, no se menciona |
| 3 | Mensaje 5 en una prueba sin abogado | Ninguno | Sin cambio |
| 4 | No dice dónde corre excel_deuda.py ni cómo llega el adjunto al PC | Alto, en el PC del abogado pasaría igual | Aceptado. Paso 5.2 explica copiar adjunto y JSON al PC y correr en la consola. Disponible 3 exige crear la tarea con las carpetas conectadas |
| 5 | navigate usó la pestaña de tabs_context | Ninguno | Confirma la corrección de 3.1, sin cambio |
| 6 | El PDF seguía cargando al pedir tabs_context | Bajo | Aceptado, 4c.4 dice esperar y repetir |
| 7 | Falta la hora al cerrar cada PDF | Bajo | Aceptado, 4c.2 y 4c.7 anotan hora |
| 8 | Nombre del registro en la prueba | Ninguno | Propio de la prueba, sin cambio |
| 9 | Falta modelo para UF y pesos sin rectificación | Bajo | Aceptado, modelo 6 |
| 10 | La causa 4260 era un ejemplo de las instrucciones | Válido | Límite conocido, V2b usa causas nuevas |

Instrucciones en versión 3. Siguiente, V2b el sábado 28 de Noviembre a las 6.37 con el PC apagado, causas nuevas y la tarea creada con D:\Mercurio conectada.

## 20. V2b, la tarea con el PC apagado no corrió sola (28 de Noviembre)

Lo verificado en la lista de tareas programadas. La tarea "PJUD V2b PC apagado (28 nov)", atada al PC de Diego y con D:\Mercurio conectada, tenía hora 6.37 (09:37 UTC). Su única ejecución registrada es la de las 11:27:04 (14:27:04 UTC), cuando Diego prendió el PC y presionó "ejecutar tarea manualmente". A las 6.37 no quedó ningún intento ni error. V2a (27 de Noviembre, PC prendido) sí partió sola a su hora.
Supuesto (confianza 80%). Una tarea atada al PC no corre si el PC no está conectado a su hora, y no deja registro.

Parte A de V2b (dicho por la tarea). Empezó 11:27:12 y terminó 11:27:38 (26 segundos). Correo de las 5:06 con 7 causas, todas de la Corte de Santiago (4764-2026 9°, 5949-2025 10°, 17893-2025 13°, 7704-2022 14°, 15288-2025 20°, 1097-2024 23°, 35374-2019 29°). Usó el mensaje al abogado tal como estaba escrito y además lo mandó como aviso al celular. Las herramientas del PC aparecieron a los pocos segundos porque el PC ya estaba prendido.

Decisión de Diego (28 de Noviembre, 11.52). No hace falta que la tarea tome el informe antes. El abogado prende el PC, entra a la app de escritorio de Claude, va a tareas programadas y ejecuta la tarea a mano cada día. Leer el correo toma menos de medio minuto.

Decisión de Diego (28 de Noviembre). La tarea definitiva, ejecutada a mano por el abogado con el PC ya prendido, sigue de corrido sin la pausa del "sigue". Al partir avisa que no se use esa ventana de Chrome y hace todo hasta dejar el Excel con Deuda.

## 21. Retomada del 1 de Diciembre y tarea definitiva

Lo verificado al retomar (1 de Diciembre, 10.55). La parte B de V2b nunca se hizo. La carpeta v2b_28nov está vacía y no hay Excel "(V2b con Deuda)". Las 7 causas del 28 de Noviembre quedan sin revisar. main sigue en ac8ec25 y la bitácora, instrucciones, prueba_fria_27nov y v2a_27nov siguen sin commit.

Instrucciones en versión 4. Nueva sección "Cómo se usa cada día" con las decisiones del 28 de Noviembre (el abogado ejecuta la tarea a mano, sin horario, de corrido, con el mensaje 5 al empezar). En la etapa de prueba el registro del día lleva una sección "Dónde las instrucciones no alcanzaron".

Tarea definitiva creada el 1 de Diciembre a las 11.10, "Deuda del PJUD para el informe del día". Sin horario (solo se ejecuta a mano), atada al PC de Diego, con D:\Mercurio conectada desde el inicio, aprobación automática y aviso al celular. Lee INSTRUCCIONES_PJUD.md y lo sigue de corrido del paso 1 al 6. Copia "(con Deuda)" en INFORMES_REPORTES sin pisar nada, registro en Exploracion_PJUD, sin entrega ni correos. Su primera ejecución a mano con el correo del día es V2c, que reemplaza la parte B de V2b como segunda prueba en frío con causas nuevas.


## 22. V2c, primera corrida de la tarea definitiva (1 de Diciembre de 2026)

Diego ejecutó a mano "Deuda del PJUD para el informe del día" a las 11:15, con Chrome a la vista. Terminó a las 11:18, cerca de 2 minutos y medio.
- Correo del día con 1 causa, C-4438-2025 del 5° Juzgado Civil de Santiago, Ejecutivo Obligación de Dar. N calza con la tabla.
- Sin CAPTCHA ni bloqueo. Consulta causas funcionó al primer clic. Tribunal exacto.
- Mandamiento folio 1 del Apremio, 07/04/2025, 1 mandamiento y 0 rectificaciones.
- Resultado Deuda UF 1.007,2768, Deuda CLP vacía, observación que explica que la cifra en pesos viene incompleta en el documento.
- Excel en INFORMES_REPORTES "Reporte 1 de diciembre del 2026 (con Deuda).xlsx". Revisado por Claude con openpyxl, columnas y formatos correctos, alto de fila 70,5 con ajuste de texto.
- Copias de la corrida en Exploracion_PJUD\v3_01dic\ (el nombre lo puso la instancia, corresponde a V2c, no al piloto V3).
- Registro de la instancia en Exploracion_PJUD\registro_pjud_2026-12-01.md, con 6 puntos en "Dónde las instrucciones no alcanzaron".

Verificación de Claude en el PJUD el mismo día (11:22 a 11:25), a pedido de Diego.
- El mandamiento dice textualmente "la cantidad de 1.007,2768 U.F., en su equivalente en pesos al día 25 de marzo de 2025, a la suma de $39.146.87., más intereses y costas" (verificado con captura ampliada). La cifra en UF está bien escrita y la de pesos no.
- No hay corrección posterior (verificado). Apremio con 23 filas, folios 1 a 24, sin "Rectifica mandamiento" ni otra resolución que corrija el monto. Principal con 9 filas, de "Ingreso demanda" a "Notificación de demanda", tampoco.
- Dato al margen. El Apremio tiene "Presenta bases corregidas" (folios 18 y 23) aunque es un juicio ejecutivo. Hoy la regla del ejecutivo no mira bases.
- Queda pendiente que Diego fije la regla para cuando el error viene en el propio documento.

### 22b. Decisión de Diego y versión 5 de las instrucciones (1 de Diciembre de 2026, 11.30)

Diego confirmó la regla recomendada para una cifra mal escrita en el propio documento. Se anota la cifra que está bien escrita, la mala queda vacía y la observación la cita tal cual y pide revisar el documento. Nunca se completa ni se corrige. Antes se busca una resolución posterior que la corrija.

Peso de los 6 puntos del registro de la instancia.
1. Cifra mal escrita. Real, era una decisión de Diego. Entra como regla en 4d y modelo 8 en 4e.
2. Forma "la cantidad de X U.F., en su equivalente en pesos al día..., a la suma de $Y" ausente de la tabla 4d. Real y menor. Se agregó la fila.
3. Ubicación del botón del aviso y de Consulta causas. Menor, funcionó al primer clic. Se agregó una descripción sin coordenadas fijas.
4. Canal del mensaje 5. Real. Se fijó SendUserMessage en la conversación de la tarea, nunca por correo.
5. Carpeta de las copias de cada día. Real, la instancia inventó "v3_01dic" y el nombre confunde con el piloto V3. Se fijó {{CARPETA_REGISTROS}}/corridas/AAAA-MM-DD, con "_2" si hay una segunda corrida el mismo día. La carpeta v3_01dic queda como está.
6. Reloj de la hora de inicio. Menor. Se aclaró que inicio y fin de la tarea pueden salir del reloj de la sesión y el registro dice de cuál.

Instrucciones en versión 5. Cambios verificados con diff contra la versión 4 (12 líneas nuevas o cambiadas, nada más).

### 22c. Commit y decisión sobre los ordinarios (1 de Diciembre de 2026, 11.40)

Claude Code hizo 3 commits y el push a main (ac8ec25..ea58c5d), según su reporte REPORTE_COMMIT_PJUD_3_2026-12-01.md. a58fbe6 bitácora hasta 22b, 384537f instrucciones versión 5 (4 archivos), ea58c5d evidencia de prueba en frío, V2a y V2c (11 archivos). Sin claves (0 coincidencias en 16 archivos). Quedaron fuera prueba_nube, ESTADO_PROYECTO.md, INFORMES_REPORTES y los tres cambios_*.txt. Su nota sobre los .xlsx en un repositorio público se pesó contra los principios del proyecto. Los datos de los avisos son públicos porque salen en el diario, así que no se hace nada.

Decisión de Diego. En los juicios ordinarios no se abre el cuaderno "Cumplimiento incidental". Se salen de su interés, que son ejecutivos y Ley de Bancos. La Deuda queda vacía con la observación del procedimiento, como ya hacía la tarea. Base, 1 ordinario en 26 causas distintas (C-10441-2018). Las instrucciones quedaron sin el pendiente (tabla 4b).

## 23. Criterios de V3, fijados antes de empezar (1 de Diciembre de 2026, 11.45)

Diego encontró excesivo un piloto de 5 días. Quiere el merge de inciti con el PJUD ya listo y todo funcionando a más tardar el 6 de Diciembre. Eligió 2 días.

1. Cómo se corre. Miércoles 2 y jueves 3 de Diciembre, Diego ejecuta a mano la tarea "Deuda del PJUD para el informe del día" en la mañana, como lo hará el abogado. No toca nada más salvo un CAPTCHA.
2. Revisión de Claude cada día. Lee el registro y el Excel "(con Deuda)" y comprueba en el PJUD todas las causas del día contra su documento (no una muestra, para compensar los pocos días).
3. Se aprueba si en los 2 días pasa todo esto.
   - Ningún monto equivocado. Un solo monto mal leído detiene el piloto, se busca la causa raíz, se corrige y se repite el día.
   - Todas las causas del correo quedan buscadas. Ninguna "No revisada", salvo por CAPTCHA o bloqueo.
   - Diego no interviene fuera de ejecutar la tarea y resolver un CAPTCHA.
   - 90 segundos o menos por causa en promedio. Referencia, 52 s por causa en la tanda 2 (n=10), y cada PDF extra por rectificación suma unos 30 s.
4. Un CAPTCHA no reprueba, pero se anota. Con 2 o más en los 2 días se conversa antes de seguir.
5. Correcciones a las instrucciones solo entre un día y otro, una por noche, anotadas aquí.

Base acumulada al fijar los criterios. 26 causas distintas (25 hasta el 27 de Noviembre más C-4438-2025 de V2c), 0 CAPTCHA, 0 montos equivocados detectados.

Calendario que sigue (supuesto, depende del chat de inciti). Viernes 4, acoplar el PJUD al correo que ya traiga las columnas de inciti. A más tardar el 6, todo funcionando.

## 24. Entrega al abogado y V3 en pausa hasta inciti (1 de Diciembre de 2026, 12.40)

Decisiones de Diego.
1. La Deuda del PJUD no se sube a Supabase. Los tres caminos (correo como puente leído por GitHub, conector de Supabase en el Claude del abogado, script con clave en su PC) le parecieron engorrosos. El Excel final llega al correo y hasta ahí.
2. Entrega. La tarea guarda el Excel final en una carpeta del PC del abogado ({{CARPETA_SALIDA}}, ruta por definir al instalar) y lo manda por correo a dnr.fernando2026@gmail.com, el mismo buzón de donde sale el informe y que usan varios abogados.
3. Asunto del correo final "1 de diciembre del 2026 INCITI + PJUD" (con año, elegido por Diego).
4. El envío tiene que ser autónomo, sin pedir confirmación. Los abogados son mayores y mientras menos haya que escribir o apretar, mejor. Queda como instrucción explícita de Diego en la tarea, con destinatario y formato fijos.
5. El correo del robot pasará a llamarse "El Mercurio, martes 1 de diciembre del 2026 SIN PJUD (posee inciti)", para que se distinga del final. Es un cambio en el código del robot y se hace después de que el chat de inciti quede totalmente cerrado, porque hasta el merge el correo no trae inciti. Cuando cambie, se actualiza {{ASUNTO_CORREO}} de la tarea.
6. V3 queda en pausa hasta que inciti esté resuelto y el Excel del robot ya traiga sus columnas. Razón de Diego, el Excel todavía va a cambiar. V3 se hará directamente sobre el Excel final, así que sirve también como prueba del acople. Los criterios de la sección 23 siguen valiendo, cambian solo las fechas.

Supuesto de Claude, porque Diego no respondió esa pregunta. Días raros. Si el robot manda "Sin causas nuevas" (sin Excel), la tarea no manda correo final y se lo dice al abogado en pantalla. Si el Excel viene INCOMPLETO, completa la Deuda de lo que venga y manda el final con INCOMPLETO en el asunto.

Pendiente para cuando se reanude. Escribir el paso de envío en las instrucciones (versión 6), con el asunto nuevo del robot en la búsqueda de Gmail, el nombre del adjunto final y la exclusión del correo final en la búsqueda.

## 25. Pedido nuevo, otros créditos que se hacen valer (1 de Diciembre de 2026, 23.15)

Pedido de Diego. Además del mandamiento, buscar cualquier deuda adicional, por ejemplo un escrito "Hace valer créditos", e informarla en una columna con el monto. Si no se logra sacar el monto, al menos avisar que se detectó algo así en el nombre de un folio. Trajo de ejemplo el PDF HACE_VALER_CREDITOS.pdf.

El ejemplo (verificado leyendo el PDF). C-10209-2025 del 9° Juzgado Civil de Santiago, BancoEstado, cuaderno de apremio. "En lo principal hace valer créditos" el crédito de otro juicio entre las mismas partes, Rol C-11159-2025 del 8° Juzgado Civil de Santiago, pagaré por 168,345102 Unidades de Fomento más intereses y costas. Pide que se autorice al banco a adjudicarse el inmueble con cargo a todos los créditos.

Revisión de Claude en el PJUD (23.20 a 23.25, sin CAPTCHA).
- Ejecutivo Obligación de Dar, cuadernos Principal y Apremio. Apremio con folios 1 a 24, mandamiento en folio 1 del 22/07/2025.
- Hallazgo clave (verificado, n=1). En la lista de folios ese escrito figura como folio 20, Escrito, "Tenga presente", del 24/11/2026. Ninguna fila del apremio dice "valer" ni "crédito". Se confirmó abriendo el folio 20, que es el mismo documento del ejemplo. La descripción del PJUD es la categoría que elige quien presenta el escrito y no el título del escrito. El título de la pestaña del PDF tampoco sirve ("SOLICITA FALLO QUE INDICA", sale de las propiedades del archivo).
- Consecuencia. Buscar solo por el nombre del folio no habría detectado este caso. Para detectarlo hay que abrir escritos. Los escritos del apremio de esta causa después del mandamiento son 7 (folios 8, 10, 12, 14, 16, 19, 20, 23 menos el de bases). Cada PDF suma unos 20 a 30 segundos (supuesto, sale de los tiempos de V1 y V2c).
- Dato al margen. El mínimo para las posturas se fija en su propia resolución ("Fija mínimo Art. 488 C.P.C.", folios 11 y 15 de esta causa). El mandamiento dice cuánto se debe, y eso es lo que el banco puede usar para adjudicarse con cargo a su crédito, que es justo lo que amplía un "hace valer créditos" (supuesto de Claude, 80%, no es abogado).

Queda para decisión de Diego cómo se detecta y cómo se informa. Entra en la versión 6 de las instrucciones, cuando se retome el PJUD después de inciti.

### 25b. Decisiones de Diego sobre otros créditos (1 de Diciembre de 2026, 23.35)

1. Detección. Se abren los escritos "Tenga presente" del cuaderno de apremio y los folios cuyo nombre diga crédito, valer, tercería o acumulación. En V3 Claude abre además todos los escritos del apremio de cada causa para medir cuántos casos se escapan con esta regla.
2. Columna nueva "Otros créditos", de texto, después de Observación deuda. Ejemplo "168,345102 UF del Rol C-11159-2025, 8° Juzgado Civil de Santiago (folio 20, 24 de noviembre del 2026)". Si hay varios, uno tras otro. Nunca se suman ni se convierten, y la cifra va como viene en el documento. Si se detecta algo y no se puede leer el monto, "Hay un escrito que podría hacer valer créditos (folio N). Revisar." Si no hay nada, la celda queda vacía.
3. Alcance. Hace valer créditos, tercerías (otro acreedor que entra a cobrar) y acumulación de juicios. La liquidación del crédito no entra.

Se implementa en la versión 6 de las instrucciones, en pjud_pagina.js (lista de folios candidatos) y en excel_deuda.py (columna nueva), cuando se retome el PJUD después de inciti. Los criterios de V3 (sección 23) suman uno, ningún otro crédito leído mal.

## 26. Se retoma el PJUD después de inciti (2 de Diciembre de 2026, 22.10)

Comprobado al empezar. main en 283c54c igual a lo que dice ESTADO (git log). git status con BITACORA_PJUD.md e INSTRUCCIONES_PJUD.md modificados, así que el commit de cierre del 1 de Diciembre (texto REPORTE_COMMIT_PJUD_4) no se hizo y las secciones 22c a 25b siguen sin commit. Supabase con la última escritura a las 5:05 del 2 de Diciembre (enviados, informe, causas_ojv, tasaciones.csv de 381 bytes, captura) y sin busquedas_no_encontradas.csv, como corresponde antes de la corrida del 3. La corrida del 3 de Diciembre todavía no ocurre (se revisa en la mañana).

Excel nuevo del robot contra la tarea.
- INSTRUCCIONES_PJUD.md y pjud_pagina.js no nombran columnas que ya no existen (verificado con grep). El script de la página no lee el Excel. Las instrucciones nombran ROL, Año, Corte y Tribunal, que siguen.
- excel_deuda.py con el Excel real del 2 de Diciembre (14 columnas, 3 causas). Llenas 3, sin revisar 0, ninguna celda original cambia.
- excel_deuda.py con el Excel del ensayo del 26 de Noviembre (13 causas, 5 enlaces "Ver informe"). Valores y los 5 enlaces intactos. Hallazgo, ajustar_hoja deja todas las celdas con alineación vertical arriba (403 celdas cambian de centro a arriba) y eso deshace el centrado vertical de Valor UF y Valor CLP pedido por Diego el 1 de Diciembre. Arreglo para la versión 6, respetar la alineación vertical que ya trae la celda y poner arriba solo las que no tienen ninguna.

Asunto del correo del robot (verificado en el código). Solo cambia servidor/diario.py línea 175, el correo con Excel ("Remates El Mercurio, {fecha}" más ". Puede estar incompleto"). Los de Sin causas nuevas, Todavía no hay informe y Hoy no hay informe no llevan Excel y no los toma la tarea. Es código del robot, y el último cambio de código (49d7697) recién tiene su primera corrida real el 3 de Diciembre a las 5:03, así que por la regla de un cambio por noche no se puede publicar antes de revisar esa corrida.

## 27. Asunto nuevo del robot y versión 6, en copia y sin publicar (2 de Diciembre de 2026, 22.45)

Diego pidió hacer de corrido el paso 1 del plan, escribir y probar en copia el asunto nuevo y la versión 6, sin publicar nada.

Asunto del correo del robot. Copia en INFORMES_REPORTES/dic_asunto_pjud (diario.py, test_asunto_correo.py, CAMBIOS_ASUNTO.diff y LEEME_ASUNTO.md con hashes y cifras esperadas). Una línea de servidor/diario.py. "Remates El Mercurio, <fecha>" pasa a "El Mercurio, <fecha> SIN PJUD (posee inciti)". Las 18 pruebas TODO OK en el PC con Python 3.13 en un entorno aparte (las 17 de siempre más la nueva, que falla con el código de 49d7697). Para correrlas hubo que copiar banco_pruebas e ia_respuestas, sin ellas test_direccion y test_edicion fallan igual con el código actual. Se publica la noche del 3 si la corrida del 3 sale bien.

Versión 6 en Exploracion_PJUD/instrucciones_v6 (la carpeta instrucciones sigue en la versión 5 hasta el día 1 de V3).
- INSTRUCCIONES_PJUD.md. Correo final sin preguntar a dnr.fernando2026@gmail.com (regla 7 nueva y paso 6), asunto "<día> de <mes> del <año> INCITI + PJUD" con "PRUEBA " al comienzo mientras duren las pruebas, Excel final "Reporte <fecha> INCITI + PJUD.xlsx", búsqueda de Gmail con el asunto viejo y el nuevo, sin ensayos y sin el correo final, días sin causas sin correo final, incompleto en el asunto, sección 4g de Otros créditos y mensajes 6, 7 y 8.
- pjud_pagina.js versión 3. pjudCausa devuelve otros (escritos "Tenga presente" y folios con crédito, valer, tercería o acumulación, sin liquidación, solo filas con folio en número) y otros_cuadernos. Sintaxis comprobada con node.
- excel_deuda.py. Columna Otros créditos y respeto de la alineación vertical. Con el Excel del ensayo del 26 de Noviembre, valores y 5 enlaces intactos, Valor UF y Valor CLP siguen centrados (13 de 13), y solo cambian a arriba las 233 celdas que no tenían alineación vertical. Con el JSON de ejemplo del 26 da los mismos valores que la copia V1, salvo las 2 de Antofagasta que ese JSON no trae (como antes).
- PROMPT_TAREA_V6.md con el texto nuevo de la tarea programada, para aplicarlo antes del día 1 de V3.

Pruebas en el PJUD (22.25 a 22.35, sin CAPTCHA). pjudCausa versión 3 en 4 causas.
- C-10209-2025 (9° Civil, ejecutivo), otros = folio 20 Tenga presente, que es el hace valer créditos (verificado el 1 de Diciembre).
- C-4438-2025 (5° Civil, ejecutivo), otros = folio 3 Tenga presente. Abierto, era "señala bien para la traba del embargo". No es otro crédito.
- C-765-2026 (8° Civil, ejecutivo), otros = folio 14 Tenga presente. Abierto, era "modifica bases de remate (sin caución y adjudicación con cargo al crédito)". No es otro crédito.
- C-1132-2026 (9° Civil, Ley de Bancos), otros = folio 22 Tenga presente. No se abrió.
- Lectura. Las 4 causas traen un "Tenga presente" (n=4) y de los 3 abiertos 1 era otro crédito (n=3). La regla cuesta un PDF más por causa en promedio. El objetivo del monto no cambió en ninguna de las 4.

Búsqueda de Gmail de la versión 6 probada con el conector. Del 1 al 3 de Diciembre trae solo los 2 correos reales del robot y deja fuera los 2 de ENSAYO del 1 de Diciembre y del 26 de Noviembre, que la búsqueda de la versión 5 habría tomado como informe si la tarea se ejecutaba después de un ensayo.

## 28. V3 día 1 (3 de Diciembre de 2026, 11.14 a 11.20)

Antes de correrla. Versión 6 copiada a instrucciones (la 5 queda en instrucciones_v5_respaldo, verificado con cmp) y texto nuevo de la tarea aplicado con update_trigger, re-firmado por el PC de Diego. Se agregó a "Cómo se usa cada día" la decisión de Diego del 3 de Diciembre. La tarea no se usa todos los días, el abogado la ejecuta solo cuando le sirve (por ejemplo con 10 o 15 causas).

Resultado (registro de la instancia en registro_pjud_2026-12-03.md, copias en corridas/2026-12-03).
- 2 causas, las 2 con monto. C-10806-2025 (29° Civil, desposeimiento) 3.672,7249 UF y $143.930.930, control de la UF 39.189. C-3810-2023 (3° Letras de La Serena, ejecutivo) $1.290.859 solo en pesos, con una tercería de la Tesorería en Otros créditos.
- Sin CAPTCHA ni bloqueo. Correo final "PRUEBA 3 de diciembre del 2026 INCITI + PJUD" recibido en el buzón del robot (verificado en Gmail, id 1a23c46f935b2a24). Excel final con las 4 columnas nuevas, 0 celdas originales cambiadas y el sha256 que dice el registro (verificado por Claude).
- Duración 6 minutos y medio (11:14:07 a 11:20:30). La parte del PJUD 4 min 14 s (11:15:22 a 11:19:36), unos 127 s por causa. No cumple el criterio de 90 s por causa de la sección 23.
- De dónde sale el tiempo. Lo de siempre (formulario, búsqueda, detalle, apremio y mandamiento) unos 20 s más el PDF por causa. Otros créditos abrió 9 folios más 1 reapertura, a 15 o 20 s cada uno, unos 2 min 45 s del total. Sin Otros créditos el día habría tomado unos 3 minutos y medio.
- Otros créditos acumulado. "Tenga presente" abiertos 10 (3 el 2 de Diciembre y 7 hoy), 1 era otro crédito (C-10209-2025) y 9 no (n=10). La tercería de hoy se encontró por el nombre del folio ("Demanda Tercería", folio 41) y por el cuaderno "Tercería de Pago", no por un "Tenga presente". Las causas traen más "Tenga presente" que lo medido el 2 de Diciembre (5 y 3 hoy, contra 1 por causa en 4 causas). La regla actual es cara para lo que encuentra.
- Verificación de Claude en el PJUD pendiente. A las 11:25 la extensión no pudo sacar capturas de la pestaña (3 intentos, "renderer frozen"), así que no se pudieron comparar los montos con los documentos. Se hace al empezar el chat siguiente o junto con el día 2.

Puntos del registro de la instancia, con su peso.
1. El robot sigue con el asunto viejo. Correcto, todavía no se publica (es esta noche). La frase de las instrucciones "El robot cambia su asunto" se presta a confusión, se corrige a "desde el 4 de Diciembre de 2026".
2. "La tarea se disparó sola" en un día que el abogado no la ejecutaría. No fue así, la ejecutó Diego a mano para la prueba. Sin cambio.
3. Tercería, leer el escrito completo y no solo el comienzo. Razonable, porque los montos estaban en las páginas 2 y 3. Para decidir con Diego.
4. Escrito y resolución con cifras distintas ($55.806.008 contra $55.805.008). La instancia anotó las dos y pidió revisar, que es lo que pide la regla de no inventar. Sin cambio.
5. Tercería como folio y como cuaderno a la vez. Se anotaron las dos cosas. Sin cambio.
6. "Sin deuda 0" suena raro en el correo. Real y menor. El texto del correo omite la frase cuando el número es 0.
7. Primer clic en Consulta causas no entró (3 de 4 sesiones). Ya está en las instrucciones.
8. Comando del script con python3 y ruta completa. Menor, se aclara.

### 28b. Decisiones de Diego y versión 7 (3 de Diciembre de 2026, 11.45)

Diego preguntó por qué 2 causas tomaron 7 minutos. Respuesta con el registro, la regla de Otros créditos abrió 9 folios y 1 reapertura (unos 2 min 45 s). Decisiones.
1. Otros créditos abre solo los 2 "Tenga presente" más recientes de cada causa, además de todos los folios que digan crédito, valer, tercería o acumulación.
2. Si el folio sí es un hace valer créditos, una tercería o una acumulación, se lee entero.

Versión 7 aplicada en instrucciones (y en instrucciones_v6, que queda como copia de trabajo). pjud_pagina.js versión 4 con la función elegirOtros, probada con node sobre los casos de C-10806-2025 (da los folios 36 y 27 de 5), C-3810-2023 (da 47, 41, 37 y 6, sin la liquidación) y C-10209-2025 (da el 20). INSTRUCCIONES_PJUD.md versión 7 con esas dos reglas, la fecha del asunto nuevo del robot, el correo sin "Sin deuda 0" y el comando del script. Texto de la tarea programada cambiado a "versión 7" con update_trigger, re-firmado por el PC de Diego. excel_deuda.py no cambió.

Prompt maestro 5.3 escrito en D:\Mercurio (asunto SIN PJUD y descripción de la tarea de la Deuda), hash de git 858674b9, para publicarlo con el asunto nuevo.

### 28c. Publicado (3 de Diciembre de 2026, 14.38)

Claude Code hizo 3 commits y el push a main, 283c54c..a33c055 (reporte REPORTE_ASUNTO_PJUD_V7_2026-12-03.md). e01380a asunto SIN PJUD (servidor/diario.py y pruebas/test_asunto_correo.py), 442f2c7 prompt maestro 5.3, a33c055 PJUD (bitácora hasta 28b, instrucciones versión 7, pjud_pagina.js versión 4, excel_deuda.py, PROMPT_TAREA_V6.md, registro y corrida del 3 de Diciembre). 18 pruebas TODO OK. Verificado por Claude en el disco, HEAD igual a origin/main en a33c055 y los hash de git de diario.py (9f6d664f), test_asunto_correo.py (417cd721) y del prompt maestro (858674b9) son los medidos. La revisión de claves de Claude Code encontró solo nombres de secretos en la ayuda y hashes de archivos, sin valores. Su nota sobre el Excel en un repositorio público no cambia nada, los datos de los avisos son públicos. Primera corrida real con el asunto nuevo, 4 de Diciembre a las 5:03.

### 28d. Montos del día 1 comprobados en el PJUD (3 de Diciembre de 2026, 16.49 a 16.55, verificado)

Claude, en el Chrome de Diego, con pjud_pagina.js versión 4, sin CAPTCHA ni bloqueo. Se abrieron los 4 documentos que usó la tarea y se leyeron con zoom.
- C-10806-2025, 29° Civil. Mandamiento folio 1 del cuaderno 3 Apremio de desposeimiento, del 10 de marzo del 2026, "3.672,7249 Unidades de Fomento, equivalentes al día 29 de julio de 2025 a la suma de $ 143.930.930". Calza con la tarea (UF, pesos, fecha y observación). otros dio los folios 36 y 27, igual que en el día 1.
- C-3810-2023, 3° Letras de La Serena. Mandamiento folio 1 del cuaderno 2 Apremio, del 25 de octubre del 2023, "$ 1.290.859", más intereses y costas. Calza.
- Folio 41 (Demanda Tercería, 4 páginas, leído entero). Lo principal es una tercería de prelación por $12.919.371 liquidados a octubre del 2024 (expediente administrativo 10996-2021 de La Serena). El primer otrosí es una tercería de pago por $40.869.946 de otros impuestos sin preferencia (suma de dos formularios de $1.133.931 y $39.736.015), para pagarse con el remanente. Después, "en subsidio", si la prelación no se acoge, pide tercería de pago por el crédito de lo principal. El tercer otrosí pide retener "$55.806.008". Los tres montos calzan con la tarea.
- Folio 47 (resolución del 21 de octubre del 2024). Traslado de la tercería de prelación y de pago, y retención "hasta por la suma de $ 55.805.008". Calza.

Resultado. 0 montos equivocados en 6 cifras comprobadas (n=6). El día 1 cumple el criterio de los montos de la sección 23.

Hallazgo, no es un monto mal leído. El texto de Otros créditos dice "y en subsidio tercería de pago por $40.869.946 de otros impuestos". Según el escrito los $40.869.946 no van en subsidio, son una tercería de pago aparte (primer otrosí). Lo que va en subsidio es cobrar los mismos $12.919.371 como tercería de pago si no se acoge la prelación. Un abogado podría entender que los $40.869.946 solo cuentan si falla la prelación. Peso para decidir con Diego. Las cifras están bien y la celda ya pide revisar, pero la relación entre los dos créditos quedó al revés. Además $12.919.371 más $40.869.946 dan $53.789.317, y la retención pedida es $55.806.008. El escrito no explica la diferencia (supuesto, reajustes o costas), así que no se anota nada más.

Tropiezo de la herramienta. En C-10806-2025 pjudClic dio x=109 y el ícono estaba en x=117, el primer clic no abrió nada (segunda vez que pasa, n=2 en unas 30 aperturas). Se corrigió mirando una captura, como dice 4c.8. En las otras 3 aperturas dio 118 y abrió bien. El primer clic en Consulta causas tampoco entró (ya está en las instrucciones).

### 28e. Redacción de Otros créditos por partes del escrito (3 de Diciembre de 2026, 17.00)

Decisión de Diego después de 28d. Otros créditos anota cada monto con la parte del escrito donde aparece (lo principal, primer otrosí, tercer otrosí) y con la palabra que usa el escrito, sin interpretar cómo se relacionan los créditos ("en subsidio" y parecidos). Aplicado en INSTRUCCIONES_PJUD.md, sección 4g.3, con el ejemplo de C-3810-2023, en instrucciones y en instrucciones_v6 (quedan iguales). Sigue siendo la versión 7, con una nota en el encabezado. Es la corrección de esta noche (sección 23, punto 5). pjud_pagina.js, excel_deuda.py y el texto de la tarea programada no cambian, porque la tarea lee las instrucciones del disco. Se mide en el día 2 de V3 si aparece otro crédito.

## 29. V3 día 2 (4 de Diciembre de 2026)

Corrida del robot. Primer intento a las 5:03, correo con Excel a los 2 destinatarios con asunto "El Mercurio, viernes 4 de diciembre del 2026 SIN PJUD (posee inciti)" (verificado en Supabase y Gmail). Es el primer correo real con el asunto nuevo y la búsqueda de Gmail de la versión 7 lo encontró solo a él.

Tarea ejecutada por Diego a mano (registro en registro_pjud_2026-12-04.md, copias en corridas/2026-12-04). 1 causa, C-7072-2024 del 3° Civil de Santiago (Banco Bice, ejecutivo, Las Condes, sin tasación). Deuda CLP $275.000.000 del mandamiento folio 1 del 29 de abril del 2024. Otros créditos, el folio 90 (Tenga presente) es un hace valer créditos por $79.701.510 de capital de un pagaré FOGAPE. El folio 101 (Tenga presente) es rebaja del mínimo y modificación de bases, no va al Excel. Sin CAPTCHA. Correo final "PRUEBA 4 de diciembre del 2026 INCITI + PJUD" enviado. Trabajo en el PJUD de 12:16:59 a 12:19:31, unos 150 s para 1 causa (n=1, incluye la recuperación manual de abajo).

Comprobación de Claude en el PJUD (12:22 a 12:28, sin CAPTCHA, verificado con zoom).
- Mandamiento folio 1. "Santiago, veintinueve de Abril de dos mil veinticuatro", pague a Banco Bice "la suma de $ 275.000.000.-, más intereses y costas". Firma del mismo día (página 2). Calza.
- Folio 90. "EN LO PRINCIPAL. Hace valer créditos que señala". Pagaré N° 4331115 FOGAPE, "el total de la obligación insoluta la que asciende a $79.701.510.- por concepto de capital". Petitorio con "$$79.701.510.-" más intereses penales y costas. Segundo otrosí, tener a la vista documentos en la causa C-6956-2024 del 29° Civil. Calza con la celda Otros créditos, que siguió la redacción por partes del escrito (28e).
- Folio 101. Solicita reducción del mínimo (art. 499) y modifica bases a 8.312 UF. No es crédito. Calza.
- Excel final en INFORMES_REPORTES con sha256 938d701c... igual al del registro. Deuda CLP 275000000, Deuda UF vacía, observación y Otros créditos iguales a resultados.json.
- Resultado. 0 montos equivocados (2 cifras, n=2) y 0 otros créditos mal leídos (1 de 1).

Falla del script, causa raíz encontrada (verificado). pjudCausa devolvió SIN_MANDAMIENTO con filas 0 en la tarea y otras 2 veces en la comprobación de Claude (3 de 3 en esta causa). Medido en la página, al cambiar al cuaderno de apremio la tabla queda en 0 filas y recién se llena a los 4,77 s (288 filas). El script espera 1,5 s y después solo espera a que desaparezca la palabra "Cargando", que esta página no muestra, así que lee la tabla vacía a los 2 s. En el día 1 las causas tenían 39 y 259 filas y cargaron antes de los 2 s. La tarea lo salvó esperando y aplicando a mano la lógica del script, con el mismo resultado que obtuvo Claude. Arreglo propuesto para esta noche, que pjudCausa espere a que la tabla tenga filas (y que no cambie en 1 s), con un tope, y que devuelva un estado propio si sigue vacía.

Otros datos.
- La causa trae 11 "Tenga presente" en el apremio. Con la regla de los 2 más recientes se abrieron 101 y 90, y el 90 era el crédito. Los otros 9 no se abrieron (decisión de Diego del 3 de Diciembre). Acumulado, "Tenga presente" abiertos 12, 2 eran otro crédito (n=12).
- Corrección a la sección 28d, sin borrarla. Hoy pjudClic dio x=109 en los 3 folios y el ícono estaba en 109, porque el detalle quedó más a la izquierda. El x=109 del día 1 en C-10806-2025 pudo deberse a lo mismo y no a un error del cálculo (supuesto). Además Claude leyó mal un zoom y pensó que el ícono estaba en 118. Con la captura completa se ve bien.
- El escrito del folio 90 dice "autos de ley de bancos" y el PJUD muestra Ejecutivo Obligación de Dar. La tarea siguió al PJUD, correcto según 4b.
- Causa de Las Condes. La tasación no se hace en Las Condes por decisión del abogado, pero el PJUD sí la revisó, porque las instrucciones no excluyen comunas. Queda para decisión de Diego.

### 29b. Decisiones de Diego después del día 2 (5 de Diciembre de 2026, 14.19)

1. Las causas de Las Condes, Vitacura y Lo Barnechea no se tasan en inciti, pero sí se revisan en el PJUD. Las instrucciones ya no excluyen comunas, así que no cambia nada.
2. El criterio de 90 s por causa no se puede concluir con 1 o 2 causas por día (127 s el día 1 con la versión 6, unos 150 s el día 2 con n=1). Se vuelve a medir cuando llegue un día con más causas, también en el PC del abogado.
3. El arreglo de la espera de pjud_pagina.js (sección 29) quedó sin respuesta el 4 de Diciembre y no se hizo esa noche.

Corrida del robot del 5 de Diciembre (verificado en Supabase y Gmail). Primer intento a las 5:04, Excel a las 5:06 y correo "El Mercurio, sábado 5 de diciembre del 2026 SIN PJUD (posee inciti)" a los 2 destinatarios. estado/tasaciones.csv pasó de 381 a 744 bytes, hubo al menos una tasación nueva (eso es de la línea de inciti y aquí no se revisa).

### 29c. pjud_pagina.js versión 5, espera a que cargue la lista de folios (5 de Diciembre de 2026, 14.20 a 14.30)

Visto bueno de Diego a las 14.21. Es la corrección de esta noche.

Cambio. Función esperarFilas nueva. Antes de leer la tabla del cuaderno (ejecutivo, desposeimiento y Ley de Bancos), espera a que tenga filas y a que la cantidad no cambie durante 1 segundo (4 lecturas cada 250 ms), con un tope de 20 segundos. Si sigue vacía devuelve el estado nuevo TABLA_NO_CARGO, en vez de SIN_MANDAMIENTO. Corta si aparece CAPTCHA o bloqueo. pjudClic usa la misma función para leer la tabla. Lo demás no cambió (diff contra la versión 4 revisado, sintaxis comprobada con node --check).

Pruebas.
- En el PJUD, en el Chrome de Diego, sin CAPTCHA, 4 búsquedas seguidas sin volver a la portada. C-7072-2024 (288 filas, mandamiento folio 1, otros 101 y 90), C-10806-2025 (39 filas, folio 1, otros 36 y 27), C-3810-2023 (259 filas, folio 1, otros 47, 41, 37 y 6, cuaderno de tercería) y otra vez C-7072-2024. Las 4 iguales a lo comprobado en los días 1 y 2, ninguna leyó filas de la causa anterior. La espera nueva tomó 1,26 s en las 4. Hoy la página respondió rápido y la demora del 4 de Diciembre no se repitió, así que el caso lento no se vio en vivo (n=0).
- Simulación del caso lento con node, la misma función con una tabla falsa. Vacía hasta los 4,77 s como el 4 de Diciembre, devuelve 288 filas a los 4,0 s de espera. Tabla que llega por partes (0, 100 y 288), devuelve 288. Tabla ya cargada, devuelve a los 1,25 s. Tabla que nunca carga, devuelve 0 a los 20 s (TABLA_NO_CARGO).

INSTRUCCIONES_PJUD.md, tabla del paso 4a. Fila nueva TABLA_NO_CARGO (repetir una vez, después sin monto con su observación, nunca concluir que no hay mandamiento). SIN_MANDAMIENTO dice ahora que si la lista todavía carga se espera 5 s y se repite una vez. Nota en el encabezado. Copiado a instrucciones e instrucciones_v6 (iguales, comprobado con cmp). El texto de la tarea programada no cambia, porque lee las instrucciones del disco.

Costo en tiempo. Cada causa ejecutiva o Ley de Bancos suma como mínimo 1,25 s.

## 30. Instalación pospuesta y entrega nueva del Excel final (11 de Diciembre de 2026, 12.01)

Decisiones de Diego.
1. La instalación en el PC del abogado queda pospuesta sin fecha. La tarea sigue en el PC de Diego.
2. El Excel final se entrega ante todo como archivo para descargar dentro de la misma conversación de la tarea. Además, si no es difícil, la tarea lo manda por Gmail a Diego y al correo del abogado que está registrado (hasta hoy el correo final iba solo al buzón del robot).

Para aplicarlo se usan los mismos dos destinatarios del correo del robot (CORREO_DIEGO, que es la cuenta del robot, y CORREO_ABOGADO, verificado en el correo del 4 y del 5 de Diciembre). Las direcciones no se escriben en este archivo. Se aplica en el paso 6 de las instrucciones después de que Diego lo confirme y decida si el asunto deja de llevar "PRUEBA".

Aparte, el texto "Actualizando con El Mercurio... Se bajan y se cargan las ediciones nuevas que la nube ya leyó" es de Agendar_Remates (interfaz/agenda.html línea 465 e interfaz/nube.py, revisado en solo lectura). No es de este proyecto y desde aquí no se modifica.

### 30b. Entrega del Excel final en dos fases (11 de Diciembre de 2026, 12.20)

Decisión de Diego (12.09). Mientras duren las pruebas el correo final no le llega al abogado. Cuando la tarea esté lista, el Excel final se descarga en la conversación de la tarea y además se manda a Diego y al abogado. Lo de Agendar_Remates era de otro chat.

Aplicado en INSTRUCCIONES_PJUD.md (instrucciones e instrucciones_v6 iguales, comprobado con cmp).
- Tabla de datos con dos fases. La columna "Valor en el PC de Diego (pruebas)" no cambió de nombre, así que el texto de la tarea programada sigue igual. La otra columna pasa a "Valor en la fase definitiva", con las mismas carpetas de D:\Mercurio, porque la instalación en el PC del abogado quedó pospuesta. Fila "A quién se manda el correo final". En pruebas, solo el buzón del robot, que es también el correo de Diego. En la fase definitiva, todos los destinatarios del campo Para del correo del robot del día, que son Diego y el abogado. Así la dirección del abogado no queda escrita en el repositorio público.
- Paso 1.2 anota los destinatarios del correo del robot (en el registro, solo cuántos son).
- Paso 6.1 nuevo, el Excel final se envía con SendUserFile como archivo para descargar en la conversación de la tarea, antes del correo. Si no está disponible, el mensaje final dice dónde quedó en el PC (supuesto, no está probado que una tarea programada tenga SendUserFile).
- Paso 6.2, el correo final según la fase. Regla 7, mensaje 6 y el pie del correo ajustados ("Este correo lo envía Claude de forma automática").
- Para pasar a la fase definitiva hay que cambiar en el texto de la tarea programada la columna que usa. Eso queda para cuando Diego la dé por lista.

Tasación de inciti. El enlace al PDF ya se guarda desde el 2 de Diciembre en la columna pdf_url de estado/tasaciones.csv (verificado en el código, motor/tasacion.py líneas 83 y 569). No hace falta cambio. El PDF mismo no se guarda, y Diego pidió solo el enlace.

### 30c. Publicado (11 de Diciembre de 2026, 23.50)

Claude Code publicó 1d8d33a con la bitácora hasta 30b, INSTRUCCIONES_PJUD.md, pjud_pagina.js versión 5 y la corrida del 4 de Diciembre, junto con 43bcf5e (aviso por tribunal en Observaciones, que también cambia excel_deuda.py para abrir el Excel con rich_text=True y no perder el rojo) y 1a31c1a (prompt maestro 5.5). Push a33c055..1d8d33a, verificado por Claude en el disco. Sigue pendiente la prueba de la descarga del Excel en la conversación de la tarea.
