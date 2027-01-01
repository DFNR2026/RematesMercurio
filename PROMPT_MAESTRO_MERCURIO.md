# Prompt Maestro. Extractor El Mercurio Digital (RM)
# Versión 5.23 (1 de Enero de 2027). Versión 4.0 aprobada por Diego el 21 de Octubre de 2026

> Uno de los dos documentos base del proyecto. Este dice cómo funciona el programa y sus reglas, y cambia poco. ESTADO_PROYECTO.md (en git desde el 23 de Diciembre de 2026) dice en qué estamos, las decisiones y los pendientes. Reemplaza a PROMPT_MAESTRO_MERCURIO_v3_1.md (de Julio, borrado el 6 de Noviembre de 2026 con el resto de documentos/historia, queda en el historial de git). La experiencia para mejorar la lectura de dirección y carátula está en Mejora_continua/GUIA_MEJORA_LECTURA.md. Todo proceso de mejora continua (Kaizen) se anota tanda por tanda en Mejora_continua/HISTORIAL_TANDAS.md, al publicar y al revisar su corrida real. Ante cualquier diferencia con el código, el árbitro es el código.

## Qué es

Programa que lee los avisos de remates judiciales de propiedades de El Mercurio Digital (Clasificados, sección 1616) y entrega un Excel al abogado. Lee el texto del visor PDF del diario (textLayer en modo HD), sin imágenes. La IA es Claude Haiku y solo lee la dirección y la comuna, con la frase exacta comprobada por código. DeepSeek salió del programa el 17 de Octubre.

Desde el 19 de Octubre corre solo en un servidor de GitHub Actions todos los días y le manda el Excel por correo al abogado. Su PC (E:\Mercurio) ya no corre el programa.

## Dónde vive cada cosa

| Pieza | Dónde | Notas |
|---|---|---|
| Código | GitHub DFNR2026/RematesMercurio (público), rama main | Copia de trabajo en D:\Mercurio |
| Servidor | GitHub Actions, flujo .github/workflows/diario.yml | ubuntu-24.04, Python 3.14 |
| Historial causas_ojv.xlsx | Supabase, proyecto mercurio-robot, bucket privado mercurio, estado/causas_ojv.xlsx | La copia viva. La de D: quedó como respaldo del 18 de Octubre y no se debe correr el programa en el PC |
| Respuestas guardadas de Haiku | Supabase, estado/ia_respuestas.zip | Caché por huella. Si se pierde, solo cuesta un poco más. Si llega dañado, la corrida lo guarda en respaldos/ia_respuestas_danado_FECHA.zip y sigue sin él (desde el 13 de Noviembre) |
| Respaldos diarios del historial | Supabase, respaldos/causas_ojv_antes_FECHA.xlsx | Uno por día con Excel |
| Excel de cada día | Supabase, informes/ | Copia por si se pierde un correo |
| Captura de cada día | Supabase, capturas/FECHA.zip | Texto de las páginas de remates que leyó el lector, su navegacion.json y la salida de main.py. Permite rehacer cualquier día en el PC sin el diario (desde el 1 de Noviembre de 2026). Desde el 13 de Noviembre trae también las respuestas de Haiku de los avisos de ese día, así el día se rehace solo con este archivo |
| Marcas del día | Supabase, enviados/, intentos/, avisos/ | Evitan correos repetidos y llevan el número de intentos |
| Registro de búsquedas sin tasación | Supabase, estado/busquedas_no_encontradas.csv | Desde el 3 de Diciembre de 2026. Solo agrega filas. Cada causa que termina en Tasación no encontrada o No es casa ni departamento, con lo que se buscó, el motivo y lo que devolvió inciti (rol, dirección del SII, destino y m²). Sirve para mejorar la regla con datos reales |
| Memoria de tasaciones | Supabase, estado/tasaciones.csv, con respaldos/tasaciones_antes_FECHA_HHMM.csv | Desde el 2 de Diciembre de 2026. Solo agrega filas. Evita pagar dos veces una tasación de inciti. Una fila por tasación con fecha, hora, causa, rol de avalúo, comuna, dirección del SII, coordenadas, tipo, m² útiles y totales, valor UF, valor CLP, UF usada, enlace al PDF del informe de inciti (pdf_url), cómo se encontró, resultado y si se cobró (CAMPOS en motor/tasacion.py). El PDF mismo no se guarda, solo su enlace, que también va al Excel como "Ver informe" (Diego, 11 de Diciembre de 2026, basta con el enlace). Nunca trae datos de propietarios |
| Cartas del día | Supabase, cartas/FECHA/ | Desde el 2 de Enero de 2027. Un Word por causa de la tabla principal. El Excel trae un enlace firmado que sirve 180 días y abre solo ese archivo. En ensayo van a pruebas/ensayo/cartas/ |
| Lectura desde Agendar_Remates | Supabase, política agenda_lee_solo_tasaciones | El bucket es privado salvo estado/tasaciones.csv, que se puede leer con la clave publicable del proyecto (aprobado por Diego el 11 de Diciembre de 2026 para Agendar_Remates). No cambiarle el nombre ni las columnas sin revisar ese proyecto |
| Claves | Secretos de GitHub (10) | MERCURIO_USER, MERCURIO_PASS, ANTHROPIC_API_KEY, SUPABASE_URL, SUPABASE_KEY, GMAIL_USER, GMAIL_APP_PASSWORD, CORREO_ABOGADO, CORREO_DIEGO, INCITI_API_KEY |
| Correo | Gmail personal nueva del robot, con contraseña de aplicación | CORREO_DIEGO es la misma cuenta del robot (decisión de Diego) |

config.py sigue fuera de git. En el servidor se arma en cada corrida desde config_template.py, con líneas que leen las claves de los secretos.

## Corrida diaria (servidor/diario.py)

Intenta cada 20 minutos de 5:03 a 7:05 de Chile, 7 intentos. Desde el 17 de Diciembre de 2026 hay además intentos a las 8, 9 y 10, que solo trabajan si a las 7 no aparecía la sección 1616 (código 5) o si el día no terminó (por ejemplo, si el de las 7:05 no corrió). Los días normales ven la marca de enviado o de sin informe y no hacen nada. El despertador principal es cron-job.org, que llama a la API de GitHub (workflow_dispatch) con modo=real y origen=automatico, con la zona America/Santiago. El horario propio de GitHub queda de respaldo, porque desde Agosto de 2026 GitHub atrasa o no dispara los horarios (comprobado el 19 de Octubre). La llave de GitHub vive solo en cron-job.org. GitHub programa en hora universal, por eso el flujo tiene horarios que cubren las dos horas de Chile y su primer paso salta lo que cae fuera de 5:00 a 10:10.

Último intento. Las corridas de cron-job.org y del horario de GitHub dejan INTENTO_FINAL vacío y diario.py decide por la hora (es el último intento desde las 7:00, salvo el día en que no aparece la sección 1616, que sigue hasta las 10). Las corridas a mano con el botón son último intento forzado. Hasta el 21 de Octubre las de cron-job.org quedaban como último intento por un error de la expresión de GitHub (a && '' || '1' da '1'), arreglado en 145cd2d.

1. Si hoy ya se envió, no hace nada. Si el Excel quedó guardado pero el correo no salió, lo reenvía, también a las 8, 9 y 10. Si el correo falla a las 7:05, solo se le avisa a Diego y al abogado no se le dice que no hay informe.
2. Baja de Supabase el historial y las respuestas de Haiku. Si un intento anterior de hoy guardó el historial y se cayó antes de mandar el correo, parte del respaldo de antes de hoy. Sin eso las causas de hoy saldrían como ya informadas y al abogado le llegaría "Sin causas nuevas". Cada pedido a Supabase se repite hasta 2 veces si falla por un momento.
3. Corre main.py --fecha HOY, el mismo programa que corría en el PC.
4. Según el código de salida de main.py.

| Código | Qué pasó | Qué hace el robot |
|---|---|---|
| 0 con Excel | Bien | Respalda el historial viejo, sube el nuevo, las respuestas y el Excel. Correo con el Excel al abogado y a Diego, con asunto "El Mercurio, jueves 3 de diciembre del 2026 SIN PJUD (posee inciti)" desde el 4 de Diciembre de 2026 (antes "Remates El Mercurio, ...") |
| 4 con Excel | Le faltó leer algo | Reintenta, sin tocar el historial ni mandar el Excel, que queda guardado en incompletos/ de Supabase. En el último intento manda lo que haya, con el asunto "Puede estar incompleto". Si ese último intento falla del todo, manda el incompleto guardado (Diego, 23 de Diciembre de 2026, antes se mandaba al primer intento) |
| 0 sin Excel | No hubo causas nuevas (puede haber ya informadas) | Sube las respuestas, y el historial si cambió. Correo "Sin causas nuevas" |
| 2 | El diario todavía no muestra la edición | Reintenta. En el intento de las 7 hace lo mismo que el código 5, avisa y sigue a las 8, 9 y 10 (Diego, 23 de Diciembre de 2026) |
| 3 | No pudo leer el diario | Reintenta. No sube el historial |
| 5 | Leyó el diario completo y ninguna página trae la sección 1616 (desde el 17 de Diciembre de 2026) | Reintenta. En el intento de las 7 no se rinde. Avisa al abogado y a Diego "No se ha encontrado la sección 1616 en ninguna parte de El Mercurio... Se presume que todavía no se ha publicado... Se seguirá intentando a las 8, a las 9 y el último intento será a las 10" (asunto "Todavía no aparecen los remates") y deja avisos/FECHA_sin_1616.txt. Con esa marca los intentos de las 8 y las 9 no mandan correos si fallan y el de las 10 es el último, que avisa "entre las 5 y las 10". Si alguna página o algún cuerpo no se pudo leer, sigue siendo código 3 |
| 1 | Error inesperado | Reintenta. No sube el historial |
| 4 sin Excel | Sin causas nuevas pero faltó leer algo | Reintenta. En el último intento avisa al abogado que puede faltar algo y a Diego con detalle |

Tasación (desde el 2 de Diciembre de 2026). Antes de main.py baja estado/tasaciones.csv. Si no la puede bajar, ese intento no tasa, para no pagar dos veces. Después de cualquier intento en que cambió, la sube con respaldo. Lo mismo con estado/busquedas_no_encontradas.csv, sin respaldo, y si no se pudo bajar ese intento no la sube. Desde el 15 de Diciembre de 2026 ya no hay correo aparte de tasaciones (Diego, 14 de Diciembre). El correo con Excel lleva una línea con el conteo del día y del mes, sin costos, porque también la recibe el abogado (servidor/diario.linea_tasaciones y motor/tasacion.linea_conteo). El costo se ve en el panel de inciti. Antes, con Excel, iba a Diego (solo a Diego) un correo aparte con las tasaciones del día y su costo en negrita. En modo ensayo el historial se toma de respaldos/causas_ojv_antes_FECHA.xlsx, el que tenía la corrida real de esa fecha antes de anotar sus causas, así el ensayo ve las mismas causas nuevas y las tasa (tope de 5 tasaciones pagadas en ensayo, 40 en real).

Asunto SIN PJUD (decisión de Diego del 1 de Diciembre de 2026). El correo con Excel dice que no trae la deuda del PJUD, para distinguirlo del correo final "<fecha> INCITI + PJUD" que manda la tarea de la Deuda. Los correos sin Excel (Sin causas nuevas, Todavía no hay informe, Hoy no hay informe) siguen con "Remates El Mercurio, ...".

Deuda del PJUD (fuera del robot, desde Diciembre de 2026). Estado al 23 de Diciembre, en pausa. Se probó en el PC de Diego hasta el 4 de Diciembre, el correo final va solo al buzón del robot y la instalación en el PC del abogado quedó pospuesta sin fecha. Lo que sigue es el diseño. El PJUD bloquea a los servidores, así que la deuda no la saca el robot. La saca una tarea programada de Claude que el abogado ejecuta a mano en su PC, solo los días que le sirve. Toma el Excel del correo SIN PJUD, busca cada causa de la tabla principal en la Oficina Judicial Virtual con el Chrome real, agrega Deuda UF, Deuda CLP, Observación deuda y Otros créditos, guarda el Excel final y lo manda al buzón del robot con asunto "<fecha> INCITI + PJUD". Instrucciones y scripts en Exploracion_PJUD/instrucciones, historia en Exploracion_PJUD/BITACORA_PJUD.md.

Límites de tiempo (23 de Diciembre de 2026). main.py se corta a los 30 minutos y cuenta como código 1, porque GitHub mata la corrida a los 40 y ahí no sale ningún aviso. Haiku tiene 60 segundos por llamada. Con inciti se deja de insistir tras 6 pedidos seguidos sin respuesta, o al primero si rechaza la cuenta (401, 402 o 403), y en ese caso le llega un correo solo a Diego.

Aviso de commits (pedido de Diego, 23 de Diciembre de 2026). GitHub apaga los horarios de un repositorio público a los 60 días sin actividad. Desde los 45 días sin commits el robot le escribe a Diego cada 5 días, y todos los días desde el 57.

Desde las 6:00, una sola vez, avisa al abogado y a Diego que todavía no hay informe y que el último intento es a las 7:05. A las 7:05 avisa cuántos intentos se hicieron y que no se intenta más. A Diego le llega además el detalle con las últimas líneas del programa y el enlace a la corrida.

A mano (Run workflow) corre por defecto en modo ensayo. El correo va solo a CORREO_DIEGO y todo se guarda en pruebas/ensayo/, sin tocar estado/. Con modo real y una fecha hace un día que no alcanzó a enviarse. Si ese día ya se envió no hace nada. Una edición que falló no se recupera sola al día siguiente, hay que correrla a mano. Para volver a mandar un informe que ya salió no hay un camino armado, se decide con Diego (ver "Si algo sale mal").

## Lectura (modulo1_mercurio.py y motor/)

Motor traído de Agendar_Remates el 17 de Octubre (etapas A a F del traspaso).

1. motor/lector_mercurio.py. Entra al diario con la cuenta del Mercurio, activa el modo HD (canvas de más de 1800 de ancho) con la primera página del cuerpo A, lista todos los cuerpos del día y lee el texto de cada página. No lee los cuerpos A, E, R y T (decisión de Diego del 18 de Octubre, 0 remates en 11 ediciones guardadas). Los remates han salido en B (días hábiles), C, D (sábados), F (domingos) y G (viernes).
2. motor/navegacion_logica.py. Elige las páginas con la cornisa "1616 Remates de propiedades", las encadena y sigue las flechas "MÁS AVISOS... EN PÁG.". Una flecha hacia un cuerpo que no se lee levanta una alarma clara. "Viene de página" cuenta solo en una página de clasificados, porque las noticias también lo dicen (27 de Diciembre). Desde la tanda 13, si al bloque le falta el comienzo, el final o una hoja del medio, el informe cuenta como incompleto (motor/edicion.py, seccion_cortada), y dos páginas con el mismo número se leen las dos. Desde la tanda 15 una página que trae solo otras secciones (1611 Judiciales) no se lee aunque una flecha lleve a ella, y no marca el informe como incompleto (otra_seccion). Si trae cualquier huella de un remate de propiedades, se lee entera y se avisa.
3. motor/edicion.py, cortador.py, orden_columnas.py, extraccion.py, partidor.py, direccion.py. Une las páginas en un solo rollo, ordena las columnas por posición, corta por aviso con código, elimina los remates de partidor, extrae tribunal, inscripción y carátula por código, y pide a Haiku solo la dirección y la comuna, con dos lecturas y cita exacta verificada.
   - La cita perdona solo espacios y la diferencia entre comillas rectas y curvas.
   - Cuando las dos lecturas difieren solo en un número de acceso de más o en una unidad que una no trae, el código se queda con la parte común comprobada (ciclo 2 de mejora, 8 de Noviembre, detalle en Mejora_continua/GUIA_MEJORA_LECTURA.md).
   - Desde la tanda 3 del ciclo 2 (10 de Noviembre) la inscripción se lee también cuando el aviso escribe "Fs.", "fs", "fjs" o "f." en vez de fojas, "números" en plural o la letra F junto a las fojas, y la carátula se lee en más formas (después de "expediente", con barra antes del rol, con la comilla sin cerrar y con tres errores de tipeo del diario).
   - Desde la tanda 4 del ciclo 2 (11 de Noviembre), cuando la dirección queda en rojo se conserva la comuna si las dos lecturas dan la misma y cada una se comprueba en el aviso, sin dar nunca la dirección. Así el filtro de la RM puede descartar un inmueble de otra región que antes entraba a la principal por la comuna vacía. También queda la calle común cuando una lectura agrega la esquina y la otra no, y un número en palabras pegado a una coma o un punto se lee completo.
   - Desde la tanda 5 (12 de Noviembre), cuando el diario imprime el ° como un 3 suelto, "2 3 JUZGADO" se lee como el 2° Juzgado (si justo antes del 3 hay un número de una o dos cifras) y la inscripción "N 3 22232" se lee como el número 22232 (solo si después del 3 viene otro número).
   - Desde la tanda 6 (14 de Noviembre), si el comienzo del aviso no trae tribunal, se lee el que va justo después del rol ("causa C-6458-2022 seguida ante el 13° Juzgado Civil de Santiago"), solo si todas esas frases nombran el mismo. La inscripción se lee también con un punto entre el número de fojas y "Número".
   - Cuando la sección de remates sigue en otro cuerpo sin la flecha y un aviso queda cortado entre los dos, los dos bloques se leen como uno, y un aviso que un tercer bloque reimprime ya no se carga dos veces.
   - La causa voluntaria (rol con letra V) se elimina antes de la IA, como el partidor.
   - Desde la tanda 7 (15 de Noviembre) también se elimina antes de la IA el remate de un Juzgado de Policía Local (decisión de Diego), se leen los tribunales "JUZGADO DE CIVIL" y, al comienzo del aviso, "DÉCIMO SÉPTIMO CIVIL" sin la palabra Juzgado, la inscripción escrita toda en palabras cuando no hay ninguna en cifras, y los mínimos de lotes marcados "I.-" y "II.-".
   - El tipo que da Haiku (calle o sin calle) y la frase comprobada llegan hasta el filtro.
   - Desde la tanda 9 (21 de Diciembre) se acepta el taller como unidad, la unidad que el aviso imprime en otra parte ("casa A13"), el punto o la coma de miles en el número de la calle ("19.761"), "B-cuatrocientos cinco" como B-405 y el pasaje cuyo nombre es un número y no tiene numeración (sale con su lote y manzana).
   - Los remates numerados "1.-" y "2.-" con el mismo mínimo se cuentan por separado.
   - Desde la tanda 10 (21 de Diciembre) el corte reconoce también el aviso que empieza después de "Secretaría.-", con "EN QUINTO LLAMADO" (del primero al sexto) y con "EXTRACTO PARA PUBLICACIÓN", que antes quedaba pegado al anterior.
   - Desde la tanda 11 (23 de Diciembre) no se toma como dominio la inscripción de un embargo, se lee "Año2021" pegado y "CBR Talagante 2020", y un juzgado civil de Santiago sin número lleva Observación. Una página elegida sin la cornisa en su formato exacto se lee igual, antes se perdía entera. Un cuerpo que no se pudo pedir, o una flecha a una página que no está, cuentan como informe incompleto.
   - Desde la tanda 14 (Diciembre) el corte reconoce también el comienzo de un aviso por sus primeras letras en mayúsculas ("JUZGADO LETRAS PEÑAflor"), aunque el anterior termine en un correo electrónico y sin punto. Un teléfono o un rol al final del anterior se quedan en el anterior. Un aviso que se elimina (partidor, voluntaria, Policía Local, Cobranza, Familia o Trabajo) y trae pegado otro remate de un juzgado civil ya no se elimina con él. Un rol con el año a medias ("C-11901-24") no se lee como otro rol y cuenta para saber si hay dos avisos pegados.
4. motor/conjunto.py. Si la dirección quedó comprobada, el aviso trae un remate y dice condominio o edificio, arma la celda Dirección con el tipo y nombre del condominio o edificio, la dirección, la calle interior, los estacionamientos y bodegas, y la entrada si es otra calle. Solo código, sin IA (desde el 9 de Noviembre). Desde la tanda 4 (11 de Noviembre) un nombre de edificio de 3 o 4 letras (ONIX, Fam, Novo) ya no se toma como subdivisión, que queda para una o dos letras o un código con número (B, AB, B2, A-1), y el nombre puede empezar con "de", "del" o "la" (Edificio de La Recoleta Urbano).
5. motor/filtros.py. Reglas de negocio y tablas del Excel.
6. motor/tasacion.py (desde el 2 de Diciembre de 2026). Tasación comercial con la API de inciti, solo para la tabla principal y solo si existe la key INCITI_API_KEY. Por causa con una sola casa o departamento de dirección comprobada en la RM busca la propiedad en inciti (búsqueda gratis, por el rol de avalúo impreso en el aviso o por dirección, con la regla fijada el 24 de Noviembre de 2026, versión 2) y la tasa (/get_appraisal, se cobra cada respuesta 200, UF 0,0348 con el plan de Diciembre, COSTO_UF y BASE_PLAN en el archivo). Las Condes, Vitacura y Lo Barnechea no se tasan (decisión del abogado). Un taller o un local no se busca y dice "No es casa ni departamento" (desde la tanda 9). Desde la tanda 10 la regla usa la torre que nombra el aviso ("DPB 1803" es el 1803 de la torre B), el segundo número cuando la calle trae dos y el sitio con su manzana ("CS D 1"), y sigue buscando hasta que elige una propiedad. Una tasación guardada de la misma causa o del mismo rol de avalúo no se vuelve a pagar, y con más de 6 meses se muestra en amarillo con su antigüedad y no se vuelve a tasar. Tope de 40 tasaciones pagadas por corrida y 25 minutos (desde el 1 de Diciembre de 2026, antes 20 y 15, para que no se alcance en las corridas diarias). Nunca detiene la corrida, el Excel sale igual. Sin la key el Excel queda exactamente como antes. Detalle del diseño en Exploracion_tasacion/DISENO_VALOR_COMERCIAL.md.
7. motor/carta.py (desde el 2 de Enero de 2027). Carta ANTES del remate para el demandado, pedida por Diego. Por cada causa de la principal saca del aviso la fecha del remate y el nombre del demandado, llena la plantilla Word de "Trato Abogado - Demandado/Plantillas base" y la guarda en Supabase. Solo código, sin IA y sin costo. Lo que no está en el aviso queda con una línea y la celda lo dice. Las empresas y los avisos pegados no llevan carta. Nunca detiene la corrida, y sin SUPABASE_URL y SUPABASE_KEY no hace nada. El trato con el demandado (correo, WhatsApp y mandato) no lo hace el robot, es el módulo 4 de TRIAGE.md.

## Reglas de negocio vigentes

- Solo RM por comuna de la propiedad. Desde la tanda 6 (14 de Noviembre) la comuna de la propiedad manda sobre la Corte del tribunal. Un remate de un juzgado de otra región entra si alguna propiedad trae una comuna de la RM, con la Observación de otra región, y la Corte decide solo cuando no hay comuna. Los juzgados 2° y 3° de Antofagasta encuentran su Corte.
- Si el juzgado es de otra región y la comuna falta porque la lectura no se pudo comprobar, la causa va a la principal con su Observación (Diego, 23 de Diciembre). Si el aviso se leyó bien y no trae comuna, decide la Corte.
- Dos o más departamentos o casas rematados juntos con un solo mínimo llevan una Observación que los nombra y no se tasan (tanda 11, caso 9083-2024).
- No BancoEstado (mira la carátula entera, y si la carátula no se pudo leer, busca el nombre del banco en el aviso fuera de las frases de pago, desde el 10 de Noviembre).
- No Estación Central.
- Año del rol desde 2018.
- Dominio CBR anterior a 2019, con el año de la inscripción que lee el código. Si la propiedad trae un año anterior y otro posterior pasa, y la Observación muestra los años (tanda 12). El corte era 2020 hasta el 11 de Noviembre de 2026 y pasó a 2019 por pedido de los abogados que usan el Excel, porque con dominio inscrito en 2019 la deuda queda muy cerca del valor comercial (filtro_cbr.py, _CBR_ANIO_CORTE). Los títulos del Excel y la Observación del año dicen 2019. Con el año vacío la causa queda en la tabla principal con su Observación.
- Un rol con más de 5 propiedades no pasa por el filtro CBR y entra si al menos una está en la RM. Con 5 o menos, cada propiedad se filtra y el rol se descarta solo si todas fallan.
- Una fila por rol.
- Los avisos sin rol y de año ilegible van en su propia tabla.
- Un trozo con dos roles que el cortador no pudo separar (aviso pegado) va a la principal sin filtros para no perder el segundo aviso, salvo desde la tanda 8 cuando todas sus propiedades traen una comuna comprobada fuera de la RM, que va a Descartadas. Desde la tanda 14 esta regla va primero, antes de los derechos, los terrenos, la tabla aparte y las ya informadas, así que un aviso pegado puede repetirse unos días en la principal. Si va pegado a un aviso que se elimina, no se descarta por la comuna, porque puede ser la del otro.
- Los partidores no aparecen en ninguna tabla. Tampoco nada que se remate ante un árbitro o un tribunal arbitral, lo diga donde lo diga el aviso (decisión de Diego del 31 de Diciembre, tanda 16), salvo que el aviso nombre además un juzgado que no sea el que designó al árbitro, porque puede ser una causa civil con otro aviso pegado. Desde la tanda 6 tampoco las causas voluntarias (rol con letra V), desde la tanda 7 los remates de Juzgados de Policía Local, y desde la tanda 8 los de Cobranza Laboral, Familia y Letras del Trabajo (decisión de Diego del 16 de Noviembre, "Juzgado de Letras" a secas y "de Letras y Garantía" siguen porque tienen competencia civil), ni las causas cuyas propiedades en verde son todas terrenos sin calle (decisión de Diego del 13 de Noviembre, y desde la tanda 12 el sitio de una población de la RM no se elimina, va a la tabla aparte. El lote sí se elimina, aunque sea de una población, confirmado por Diego el 28 de Diciembre), salvo que la frase del terreno diga casa o vivienda. No se anotan en la memoria.
- Está prohibido presentar como remate algo que no lo es. Desde la tanda 15 (29 de Diciembre) una notificación u otra publicación del tribunal que no llama a un remate va a Descartadas con el motivo "No es un remate", aunque el diario la imprima en la sección 1616.
- Desde la tanda 10 (decisión de Diego del 21 de Diciembre) la causa que remata solo derechos sobre la propiedad ("el 6,25% de los derechos") va a Descartadas con el motivo "Remate de derechos", no se tasa y no se anota en la memoria. No cuentan los derechos en los bienes comunes ni la totalidad, y un aviso pegado a otro o con varios remates sigue el camino de siempre.
- Las causas cuyas propiedades en verde son todas oficinas, sitios sin casa o terrenos con calle van a una tabla aparte al final del Excel, solo por si acaso, sin pasar por los demás filtros ni anotarse en la memoria.
- "Lote" no se usa para filtrar. Una causa que trae además una casa o un departamento sigue con esa propiedad y una Observación.
- Se juzga por causa (rol, año y tribunal), así que dos causas de un mismo aviso van cada una por su lado.

Regla de los 4 días (decisión de Diego del 20 de Octubre). Un remate que no se hace y se vuelve a pedir tarda como mínimo 2 meses en reaparecer en el diario. Una causa que salió en alguno de los 4 días anteriores a la edición (el día anterior y 3 más atrás, como un trencito) es el mismo aviso republicado y va a la tabla "Ya informadas en los últimos 4 días", con la frase "Este aviso ha salido en El Mercurio los días ...". Si salió hace más de 4 días entra como nueva y pasa por los filtros, porque es un nuevo intento de remate. Un día con solo causas repetidas no genera Excel y manda el correo "Sin causas nuevas".

Memoria (hoja CAUSAS). Se anota una fila por causa y por edición en que salió, con la fecha de la edición, tanto para las de la tabla principal como para las ya informadas. Las causas con observaciones (para revisar) también se anotan, porque existen y salieron en el diario (decisión de Diego del 20 de Octubre, reemplaza la regla del 17 de Octubre que no las anotaba). Las excluidas, las descartadas y los avisos sin rol no se anotan. Una fila sin fecha se trata como informada hace más de 4 días, así la causa nunca queda escondida.

## Excel (modulo5_reporte.py)

- Nombre "Reporte 19 de octubre del 2026.xlsx", con " INCOMPLETO" si faltó algo.
- Primera hoja, llamada "Remates", con la tabla principal (ROL, Año, Corte, Tribunal, Demandante, Demandado, Dirección, Tipo Inmu, Comuna, Observaciones), luego sin rol, ya informadas en los últimos 4 días (Tribunal, ROL, Año, Dirección, Tipo Inmu, Publicado en El Mercurio), excluidas por dominio y descartadas, y al final, solo si hay alguna, la tabla "Oficinas, sitios y terrenos (aparte, solo por si acaso)" con tribunal, rol, año, dirección, Tipo Inmu, comuna y motivo (desde la tanda 6).
- Formato del 1 de Diciembre de 2026 (Diego). La columna Fs. ya no se muestra (la inscripción se sigue leyendo para el año de dominio).
- La Dirección se muestra limpia, con el nombre de la calle siempre completo, y lo demás va en Tipo Inmu (edificio o condominio con su nombre, DPTO o casa, estacionamientos y bodegas, y Calle, Avenida o Camino cuando no hay otro dato. Pasaje sale siempre de la Dirección y va a Tipo Inmu, también con DPTO o casa, y si el pasaje tiene un número va con él en cifras, como Pasaje 9 o Pasaje 6), con modulo5_reporte.dividir_direccion, solo al escribir el Excel. Lo que no es una dirección con número queda tal cual.
- Corte y Tribunal se muestran completos porque la tarea de la Deuda del PJUD los lee por su nombre.
- Con la tasación de inciti, la tabla principal lleva cuatro columnas más entre Comuna y Observaciones, Rol avalúo (el rol del SII de la propiedad que encontró inciti), Valor UF, Valor CLP (centrados en horizontal y vertical) e Informe (enlace "Ver informe" al PDF de inciti). Cuando no hay valor, un texto corto va en la celda del valor (Tasación no encontrada, No se tasa en esta comuna, No es casa ni departamento, Más de 1 propiedad en la causa valorizar manualmente, Sin ventas parecidas para tasar, Sin tasación hoy falla del servicio, Sin tasación hoy se alcanzó el tope del día, Dirección no comprobada).
- Columna Carta, justo antes de Observaciones (Diego, 1 de Enero de 2027). "Descargar carta" con su enlace, con lo que falta entre paréntesis, o "Empresa, sin carta", "Aviso pegado a otro, sin carta" o "No se pudo crear la carta". Si no se creó ninguna, la columna no aparece.
- Corte y Tribunal angostos (Diego, 12 de Diciembre de 2026, porque en el PC del abogado Observaciones quedaba muy a la derecha). Solo cambia cómo se ven y nunca su texto, que la tarea de la Deuda del PJUD lee por su nombre. Corte de ancho 6 en letra 6. Tribunal de ancho 7 con el número en negrita tamaño 11 y el resto en letra 6, que se corta (modulo5_reporte.tribunal_compacto), también en la columna A de las tablas de abajo. Las tablas de abajo se corren a la derecha para no usar las columnas angostas (avisos sin rol 3 columnas desde la B, las demás 1 desde la D).
- Avisos por tribunal en Observaciones de la tabla principal (Diego, 11 de Diciembre de 2026, modulo5_reporte.observacion_con_aviso). Las causas del 21°, 23° y 27° Juzgado Civil de Santiago empiezan con "TRIBUNAL EXTREMADAMENTE LENTO PRECAUCIÓN!" en negrita y rojo, y las del 8° Juzgado Civil de Santiago con "Abogado: conoce la coordinadora" en letra normal. La tarea de la Deuda del PJUD abre el Excel con rich_text=True para no perder el rojo.
- Hoja Resumen al final, con recuadro rojo si está incompleto y un "QUÉ HACER" para el abogado (PASOS_SI_FALLA) que le dice que no tiene que ejecutar nada y que puede revisar El Mercurio, Clasificados, sección 1616.
- Fechas con el mes en palabras.

## Reglas inamovibles

- No reintroducir el acceso automatizado al PJUD u OJV sin decisión explícita de Diego (WAF F5/Shape).
- No se tasa leyendo portales por scraping (Portal Inmobiliario dio muchos problemas). Corregido el 14 de Noviembre de 2026 por decisión de Diego. La regla anterior decía "No hay tasación automatizada" y quedó demasiado amplia. Una tasación comercial por una API contratada, como la de inciti, se puede agregar como un paso nuevo para las causas que ya quedaron en el Excel, con su propia decisión de Diego antes de publicarla. La de inciti se publicó el 1 de Diciembre de 2026 (paso 6 de la lectura). De inciti no se guardan datos de propietarios, porque la consulta que los trae se cobra y Diego no la quiere (1 de Enero de 2027). El nombre del demandado que imprime el aviso sí se usa, en la carta. La key de inciti vive solo en el secreto INCITI_API_KEY.
- Claves solo en config.py o en los secretos de GitHub. Nunca en git ni en el chat. Nunca imprimir una clave.
- Canvas HD obligatorio. RapidFuzz con umbral 80. region_rm siempre True.
- Un dato que no se pudo leer queda en la tabla principal con su Observación y nunca excluye una causa en silencio. Esa causa sí se anota en la memoria.
- La memoria solo agrega filas. Nunca se borran ni se cambian filas de la hoja CAUSAS.
- Llave de dedup siempre rol-año más tribunal con _clave_causa() (motor/clave.py). Prohibido volver a rol-año a secas.
- No borrar ni renombrar causas_ojv.xlsx ni modificar su hoja REFERENCIA.
- El repositorio de GitHub queda con permiso de solo lectura para los flujos. La memoria se escribe en Supabase, no en git.

## Git y GitHub

- El código lo escribe Claude directo en D:\Mercurio con el PC de Diego vinculado, primero en una copia de prueba. Cline no se usa.
- Todo lo que toque GitHub (commit, push, revisar corridas) lo hace Claude Code en el PC de Diego, con un texto que Claude prepara y que termina en un reporte .md en D:\Mercurio\Reportes_Claude_Code. Nunca desde el chat ni desde PowerShell.
- Un cambio nuevo por noche. No se publica otro cambio de código hasta que el anterior pasó su primera corrida real de las 5:03. Desde el 8 de Noviembre, por decisión de Diego, los arreglos de la lectura pueden ir en tandas. Cada arreglo se mide por separado en una copia contra todas las capturas guardadas, la tanda se publica junta y no se publica otra hasta que la anterior pasó su primera corrida real.
- git status --short antes de cada commit. Agregar archivo por archivo. Prohibido git add ., git add -A, git commit -am, git reset --hard, git clean y git pull fuera del guion.
- Push solo con el "apruebo push" de Diego. Pegar el texto en Claude Code cuenta como aprobación.
- Un commit es una sola historia. Las cifras esperadas se fijan antes de correr.
- INFORMES_REPORTES es una carpeta de paso, fuera de git (desde el 13 de Noviembre). Para revisar un día, Diego baja ahí su log de GitHub, su Excel y su captura de Supabase, en una carpeta con la fecha, y después lo puede borrar.

## Pruebas manuales en GitHub

| Flujo | Qué hace |
|---|---|
| prueba_entrada.yml | Lectura en modo de prueba, sin Haiku ni historial |
| prueba_supabase.yml | Baja y revisa estado/, sube una copia a pruebas/ |
| prueba_correo.yml | Manda pruebas/Reporte 18 de octubre del 2026.xlsx solo a CORREO_DIEGO |
| prueba_clave_ia.yml | Prueba la clave de Haiku del secreto, sin imprimirla. Se corre al cambiar la clave |
| diario.yml (a mano) | Corrida completa en modo ensayo o real |

## Pruebas del código

Son 36 archivos pruebas/test_*.py. Se corren uno por uno desde la raíz de una copia, con Python 3.14 y las librerías de requirements.txt, con `python pruebas/test_X.py`. Cada uno termina con código 0. En una copia sin config.py hay que copiar antes config_template.py como config.py y el causas_ojv.xlsx de la raíz, que no están en git. No usan internet ni cobran. Ningún flujo de GitHub las corre solo, así que se corren todas antes de cada commit de código.

## Si algo sale mal

- Volver atrás un cambio. git revert de los commits de código, del más nuevo al más viejo, correr todas las pruebas y hacer push con Claude Code. Nunca git reset --hard. El 22 de Diciembre de 2026 se comprobó en una copia que las tandas 9 y 10 se pueden revertir así, sin conflictos.
- El historial llegó dañado o falta. Sin estado/causas_ojv.xlsx no sale ningún informe. Se repone desde el panel de Supabase con el respaldo más nuevo de respaldos/causas_ojv_antes_FECHA.xlsx, y se pierden solo las filas de ese día.
- Salió un informe equivocado. Se corrige y se corre en modo ensayo con esa fecha, que le llega solo a Diego (puede pagar hasta 5 tasaciones de inciti, UF 0,0348 cada una). Diego decide si se lo reenvía al abogado.

## Historial de versiones

| Versión | Fecha | Cambios |
|---|---|---|
| 5.23 | 1 de Enero de 2027 | Columna Carta (motor/carta.py, servidor/estado.py, main.py, modulo5_reporte.py y pruebas/test_carta.py). Tanda 18, el N° de la unidad impreso como "N 3" (motor/direccion.py y pruebas/test_tanda18.py). Módulo 4 del triage, trato con el demandado |
| 5.22 | 1 de Enero de 2027 | Ciclo 3, tanda 17. Dos lecturas con la misma calle, número, comuna y número de unidad valen aunque una diga "departamento" y la otra "N°" o "unidad". Si el aviso no imprime qué es, la dirección dice solo el número, "Leonor Cepeda 952, N° 1617" (motor/direccion.py y pruebas/test_tanda17.py) |
| 5.21 | 1 de Enero de 2027 | El lector oculta la ventana de cortesía del diario, que tapaba el botón para iniciar sesión. Si otra ventana tapa un botón, lo aprieta directo (motor/lector_mercurio.py y pruebas/test_ventana_tapa.py) |
| 5.20 | 1 de Enero de 2027 | El lector ya no espera que la página del diario cargue por completo, ni al iniciar sesión ni en cada página (motor/lector_mercurio.py y pruebas/test_carga_lenta.py) |
| 5.19 | 31 de Diciembre de 2026 | Ciclo 3, tanda 16. Nada ante un árbitro sale en el Excel (motor/partidor.py y pruebas/test_tanda16.py) |
| 5.18 | 31 de Diciembre de 2026 | Ciclo 3, tanda 14. Avisos pegados que se perdían sin aviso (motor/cortador.py, edicion.py, filtros.py y partidor.py, y pruebas/test_tanda14.py) |
| 5.17 | 29 de Diciembre de 2026 | Ciclo 3, tanda 15. Una página de Judiciales ya no se lee como remates y una notificación va a Descartadas (motor/navegacion_logica.py, cortador.py, edicion.py y filtros.py, y pruebas/test_tanda15.py) |
| 5.16 | 27 de Diciembre de 2026 | Ciclo 3, tanda 13. Página de remates vacía o con número repetido, y roles de los terrenos eliminados en el log (motor/edicion.py, motor/navegacion_logica.py, modulo1_mercurio.py) |
| 5.15 | 27 de Diciembre de 2026 | Una noticia con "Viene de página B 4" botaba el programa. Navegación, lector, captura y correo de falla (motor/navegacion_logica.py, motor/lector_mercurio.py, motor/edicion.py, modulo1_mercurio.py, servidor/diario.py) |
| 5.14 | 23 de Diciembre de 2026 | Ciclo 3, tanda 12. Dominio con dos años, sitios de una población a la tabla aparte y Corte de Colina (motor/filtros.py) |
| 5.13 | 23 de Diciembre de 2026 | La instalación en GitHub baja las librerías del sistema solo si el navegador no abre (diario.yml y prueba_entrada.yml) |
| 5.12 | 23 de Diciembre de 2026 | Ciclo 3, tanda 11, y segunda parte de continuidad. Informe incompleto se reintenta, la edición que falta a las 7 se sigue hasta las 10, límites de tiempo, aviso de commits y de la cuenta de inciti (servidor/diario.py, motor/tasacion.py, ia_comun.py, lector_mercurio.py y modulo1_mercurio.py), y los arreglos de lectura (motor/extraccion.py, filtros.py y cortador.py). Pruebas test_tanda11 y test_continuidad |
| 5.11 | 23 de Diciembre de 2026 | Auditoría integral. Un corte de Supabase o de Gmail a mitad de camino ya no deja al abogado sin sus causas (servidor/diario.py, servidor/estado.py y pruebas/test_continuidad.py). Documento corregido, con las reglas largas en viñetas y dos secciones nuevas, Pruebas del código y Si algo sale mal |
| 5.10 | 21 de Diciembre de 2026 | Ciclo 3, tanda 10. Remates de derechos a Descartadas (motor/filtros.py), avisos pegados después de "Secretaría.-" (motor/cortador.py) y tasación con la torre, el segundo número de la calle y el sitio con su manzana (motor/tasacion.py), y pruebas/test_tanda10.py |
| 5.9 | 21 de Diciembre de 2026 | Ciclo 3 de mejora de la lectura, tanda 9, dirección no comprobada. Taller, unidad impresa en otra parte, miles en el número de la calle, letra con guion y número en palabras, pasaje con nombre de número y remates numerados con el mismo mínimo (motor/direccion.py, numeros_texto.py, extraccion.py y tasacion.py, y pruebas/test_tanda9.py) |
| 5.8 | 17 de Diciembre de 2026 | Código 5 cuando la sección 1616 no aparece, aviso a las 7 y reintentos a las 8, 9 y 10. Ventana de GitHub hasta las 10:10, horario de respaldo a los :03 de las 8, 9 y 10, y tres trabajos nuevos en cron-job.org (servidor/diario.py, main.py, modulo1_mercurio.py, .github/workflows/diario.yml y pruebas/test_sin_1616.py). Causa, el 17 de Diciembre El Mercurio subió tarde las páginas de clasificados |

Las versiones anteriores (3.1 a 5.7) están en el historial de git de este archivo, hasta el commit e83d6f6.
