# Triage de sesiones del proyecto Mercurio

Creado el 21 de Diciembre de 2026 por pedido de Diego. Es el índice que se lee al empezar cada chat del proyecto. Dice qué módulos hay, qué se lee en cada uno y qué no. Reemplaza la regla vieja de leer todo el proyecto al comenzar.

## Cómo se usa

1. Si Diego escribe solo un saludo ("Hola"), Claude lee este archivo y responde con el menú de abajo, sin leer nada más.
2. Si Diego elige una opción o entra directo pidiendo algo, Claude reconoce el módulo y lee solo lo de ese módulo.
3. Si el pedido toca dos módulos se leen los dos. Si no calza con ninguno, Claude pregunta en una línea.
4. Si algo no calza, manda el código, después los documentos y al final la memoria.
5. Las reglas generales (instrucciones del proyecto y preferencias de Diego) valen en todos los módulos.
6. Si el chat lo abre la tarea programada "Deuda del PJUD", manda el texto de esa tarea. No se muestra el menú y solo se lee INSTRUCCIONES_PJUD.md.
7. El acceso a D:\Mercurio se pide al empezar, porque en cada chat nuevo hay que volver a conectar la carpeta.

## Menú

Texto que Claude muestra tal cual.

> Hola Diego. ¿En qué trabajamos hoy?
> 1. Desarrollo y sistema. Robot, Excel, Supabase, filtros, tasación, PJUD, mini kaizen.
> 2. Vale vista. Revisar las bases de una causa y el vale vista para un remate.
> 3. Auditoría de causas. Buscar errores en una causa para detener o posponer su remate.
> 4. Trato con el demandado. Carta, correo, WhatsApp y mandato de una causa.

## Módulo 1. Desarrollo y sistema

Lectura base, siempre.
- PROMPT_MAESTRO_MERCURIO.md completo.
- ESTADO_PROYECTO.md solo desde el comienzo hasta la línea "## En qué estamos", que es el encabezado y el Resumen vigente. No se lee entero, pesa más de 200 KB y lo demás es registro. Si el resumen es más antiguo que el último commit, se leen también las últimas líneas con fecha de "En qué estamos", que terminan justo antes del primer "### Resumen al". (Corregido el 23 de Diciembre de 2026, antes mandaba a unas líneas atrasadas.)
- git log -10 y git status en D:\Mercurio, y en Supabase (proyecto mercurio-robot) los archivos de los últimos días.

Lectura según el tema.

| Tema | Leer además |
|---|---|
| Lectura de avisos, direcciones, carátulas, fojas, kaizen de lectura | Mejora_continua/GUIA_MEJORA_LECTURA.md y Mejora_continua/HISTORIAL_TANDAS.md |
| Tasación con inciti, Tasación no encontrada | Exploracion_tasacion/DISENO_VALOR_COMERCIAL.md, Exploracion_tasacion/TASACION_VALOR_COMERCIAL.md y motor/tasacion.py |
| Deuda del PJUD y su tarea programada | Exploracion_PJUD/instrucciones/INSTRUCCIONES_PJUD.md y las últimas secciones de Exploracion_PJUD/BITACORA_PJUD.md |
| Revisar una corrida diaria | El log que Diego deje en INFORMES_REPORTES, Supabase y el correo del robot en Gmail |
| Formato del Excel | modulo5_reporte.py y la sección Excel del prompt maestro |

No se lee en este módulo. Vale_vista, Investigacion_causas ni Trato Abogado - Demandado, salvo para cambiar la columna Carta del Excel.

Al cerrar. Lo que cambie se anota en ESTADO_PROYECTO.md, y en el prompt maestro si cambia cómo funciona el programa. El "Resumen vigente" se pone al día al cerrar cada hito.

## Módulo 2. Vale vista

Se lee Vale_vista/GUIA_VALE_VISTA.md completa. Nada del robot, ni ESTADO, ni git, ni Supabase.

Diego trae las bases propuestas, la resolución que las aprueba o modifica y a veces su borrador del vale vista.

No se guarda información de la causa revisada. Solo se suma a la guía una lección general cuando aparece algo nuevo.

## Módulo 3. Auditoría de causas

Lectura definitiva, fijada el 21 de Diciembre de 2026 al cerrar el módulo (antes decía solo que se leía la guía).

Para qué sirve. Diego pasa tribunal y rol. Claude lee la causa completa en el PJUD con el Chrome real de Diego, desde el folio 1 en orden, y entrega un top donde el 1 es el incumplimiento más grave del demandado, el banco, el tribunal o los receptores, pensando en pedir que se posponga el remate. Claude no es abogado y lo dice.

Se lee completo, antes de abrir el PJUD.
- Investigacion_causas/GUIA_INVESTIGAR_CAUSAS.md. Trae el orden de trabajo, la lista de control, las lecciones, el peso de cada causal, las normas y el código para leer la página.
- Exploracion_PJUD/instrucciones/INSTRUCCIONES_PJUD.md. Corrección del 21 de Diciembre de 2026 por decisión de Diego. Primero se había dejado leer solo cuatro secciones, pero se lee entero porque así se trabajó en las causas de prueba y el flujo en el PJUD funcionó bien. Lo que funciona no se simplifica.

Se lee solo una parte.
- Una ficha de Investigacion_causas/casos solo si la causa nueva es la misma, comparte partes o aparece citada en ella. Lo general de las fichas ya está en la guía.

No se lee en este módulo. PROMPT_MAESTRO_MERCURIO.md, ESTADO_PROYECTO.md, git, Supabase, el código del robot, Vale_vista, Mejora_continua y BITACORA_PJUD.md. Tampoco se toca nada de eso, salvo lo que dice el cierre.

Primer minuto en el PJUD. Buscar la fecha del remate en la última resolución que la fija y avisarle a Diego de inmediato si quedan pocos días (lección 9 de la guía).

Se entrega. El top en el chat y el informe en Word "Analisis causa C-ROL-AÑO.docx", sin dos puntos ni punto y coma en la prosa, con lo que juega en contra de cada punto, los plazos, la opción de pagar antes del remate, lo que está bien y lo que no se pudo comprobar.
El Word queda solo en el chat por ahora (decisión de Diego del 21 de Diciembre de 2026). Más adelante puede decidir guardarlo en su PC o en el del abogado.

Se guarda al cerrar cada causa.
- Una ficha en Investigacion_causas/casos/AAAA-MM-DD_C-ROL-AÑO_tribunal.md con el resultado, lo que está bien y lo que no se comprobó. Sin RUT, domicilios, teléfonos, correos ni nombres de demandados o terceros.
- En la guía, sin borrar nada, las lecciones nuevas con su n, los ajustes a la lista de control, a la tabla de pesos y a las normas, y la fila de la causa en "Causas investigadas".
- Si Diego corrige un error de Claude, la corrección va como lección en la guía y en la ficha de esa causa.
- No se escribe en ESTADO_PROYECTO.md por cada causa (confirmado por Diego el 21 de Diciembre de 2026). ESTADO es el documento vivo del programa, su código, Supabase y su arquitectura, y dura mientras dure el proyecto. Cada causa tiene principio y fin, así que va en su ficha. En ESTADO solo se anota un cambio del método o del módulo.

## Módulo 4. Trato con el demandado

Agregado el 1 de Enero de 2027 por pedido de Diego.

Se lee "Trato Abogado - Demandado/GUIA_TRATO_DEMANDADO.md" completa y la plantilla que se vaya a llenar. Nada del robot, ni ESTADO, ni git, ni Supabase.

El abogado o Diego da tribunal, rol, año y los datos de la persona, y pide la carta, el correo, el WhatsApp o el mandato. Si falta un dato se pregunta. Nunca se inventa.

No se guardan correos, teléfonos ni RUT. Solo se suma a la guía una lección general cuando aparece algo nuevo.

## Cómo agregar o cambiar un módulo

- Cada módulo tiene su carpeta en D:\Mercurio con una guía propia que se lee completa.
- Se agrega su línea al menú y su sección aquí, con qué leer, qué no leer y qué se guarda al cerrar.
- Si cambia el menú, se actualiza también la línea del triage en las preferencias del proyecto en la memoria de Claude.
- Este archivo solo crece. Un cambio se anota con su fecha.
