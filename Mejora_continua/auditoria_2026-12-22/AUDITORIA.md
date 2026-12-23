# Auditoría integral del Mercurio, 22 y 23 de Diciembre de 2026

Pedida por Diego sin alcance fijado. Claude definió las dimensiones, seis auditores que no conocían el proyecto lo revisaron por separado sobre una copia, y Claude comprobó y pesó lo que reportaron. Base, commit e83d6f6.

Dimensiones. Continuidad, Exactitud, Memoria, Plata y claves, Documentos, Traspaso y recuperación.

Fuera por ahora. Las librerías de .venv, Agendar_Remates y Regiones (solo lectura), y el PJUD, inciti y El Mercurio en vivo (cobran o pueden bloquear). Los datos guardados se usaron solo para probar.

Origen de la prueba. (C) Claude lo comprobó por su cuenta. (A) lo comprobó un auditor ejecutándolo o citándolo, y Claude no lo repitió.

## Actualización del 23 de Diciembre de 2026, tarde

Los 22 puntos de la sección 1 se publicaron (ed7e5ed, 05d8a32 y 5c2f34d). Diego respondió las seis preguntas y pidió hacer de corrido lo de la sección 2. Los puntos 23 a 38, 40 y 41 quedaron escritos, probados y puestos en el disco, sin publicar. El 39 también, y ESTADO entra a git en vez de ir a Google Drive (Diego trabaja solo con GitHub).

- 36. Un informe incompleto se reintenta y solo se manda en el último intento.
- 37. Sin comuna legible, a la principal con Observación.
- 38. La edición que falta a las 7 se sigue a las 8, 9 y 10.
- 40. En vez de un commit al mes, el robot le avisa a Diego desde los 45 días sin commits.
- 41. Aplicado en pjud_pagina.js versión 6. Falta probarlo en el PJUD.

## 1. Corregido

| N° | Categoría | Dimensión | Dónde | Escenario o impacto | Severidad |
|---|---|---|---|---|---|
| 1 | Fallo técnico | Continuidad y Memoria | servidor/diario.py, bajar_historial y main | Si Supabase fallaba un segundo después de guardar el historial, el intento siguiente veía las causas de hoy como ya informadas y le mandaba al abogado "Sin causas nuevas". (C) reproducido con main.py de verdad. No se vio que haya pasado | Crítica |
| 2 | Fallo técnico | Continuidad | servidor/diario.py, orden de las marcas | Si Gmail fallaba a las 7:05, el abogado recibía "Hoy no hay informe" y el Excel ya hecho nunca se mandaba, aunque el prompt maestro promete reenviarlo. (C) | Alta |
| 3 | Fallo técnico | Continuidad | servidor/estado.py | Ningún pedido a Supabase se repetía. Ahora hasta 2 veces más. (C) | Media |
| 4 | Punto ciego | Traspaso | pruebas/ | Ninguna prueba cubría guardar la memoria y mandar el Excel. test_continuidad.py nuevo, 31 revisiones. (C) | Media |
| 5 | Fallo técnico | Exactitud | Exploracion_PJUD/instrucciones/excel_deuda.py | Deshacía las columnas angostas del 12 de Diciembre y dejaba filas de 84 puntos de alto. Además guardaba el Excel con el nombre bueno aunque dijera ATENCIÓN. (C) con pruebas nuevas | Alta |
| 6 | Incongruencia | Exactitud | INSTRUCCIONES_PJUD.md, control de la UF | El rango 30.000 a 45.000 rechazaba montos correctos de 2018 a 2021. El propio ejemplo del documento (28.716) no lo pasaba. (C) con los valores del SII | Alta |
| 7 | Laguna | Exactitud | INSTRUCCIONES_PJUD.md, regla 2 | No decía qué entregar tras un bloqueo, ni que un bloqueo puede venir como SIN_FORMULARIO, que manda reintentar. (A) | Media |
| 8 | Fallo técnico | Exactitud | GUIA_INVESTIGAR_CAUSAS.md, código | Con la tabla sin cargar respondía que no faltaba ningún folio. Es el tipo de error de la lección 3. (C) con una página de mentira, falta en el PJUD | Media |
| 9 | Laguna | Exactitud | GUIA_INVESTIGAR_CAUSAS.md y GUIA_VALE_VISTA.md | La lista de control no miraba tercerías, incidentes ni concurso. El vale vista pedía calcular sobre un mínimo que nadie le trae. (A) | Media |
| 10 | Incongruencia | Documentos | TRIAGE.md y ESTADO | Si el resumen estaba viejo, TRIAGE mandaba a leer unas líneas atrasadas con una regla ya derogada. El resumen vigente estaba en la línea 189 y había tres resúmenes que decían ser "el único vigente". (C) | Alta |
| 11 | Incongruencia | Documentos | Prompt maestro, ESTADO, diario.yml | Decían que el robot no hace nada fuera de 5:00 a 7:10. Es hasta las 10:10. (C) | Alta |
| 12 | Incongruencia | Documentos | Prompt maestro | "Con modo real y una fecha, rehace un día" es falso, un día ya enviado no se rehace. (C) en el código | Alta |
| 13 | Incongruencia | Documentos | DISENO y TASACION_VALOR_COMERCIAL.md | Se presentaban como borrador sin publicar, con precio viejo, y decían que el código copia la regla "tal cual". Alguien podía deshacer la tanda 10 para que calzara. (C) | Alta |
| 14 | Laguna | Traspaso | Prompt maestro | No decía cómo correr las pruebas, cómo volver atrás un cambio ni cómo reponer el historial. Dos secciones nuevas. (A), los revert probados en una copia | Media |
| 15 | Laguna | Memoria | ESTADO, tabla de cifras | Sin las corridas del 3 al 22 de Diciembre. Agregadas desde las capturas. (C) | Media |
| 16 | Incongruencia | Documentos | ESTADO, Pendientes y Carpetas | Cuatro puntos cerrados figuraban abiertos, y un chat del 14 de Diciembre los tomó por abiertos. Seis datos falsos en Carpetas. (C) | Media |
| 17 | Incongruencia | Documentos | GUIA_MEJORA_LECTURA.md e HISTORIAL_TANDAS.md | Faltaba la tanda 10, la tanda 8 seguía "pendiente" y ocho fallos arreglados decían "Sin arreglo" o "Pendiente". (C) | Media |
| 18 | Incongruencia | Documentos | Prompt maestro e INSTRUCCIONES_PJUD.md | Contaban la tarea de la Deuda como si ya corriera en el PC del abogado. (C) | Media |
| 19 | Acoplamiento frágil | Traspaso | PROMPT_TAREA_V6.md | Mandaba copiar instrucciones_v6 sobre la buena, que borra el aviso rojo de los tribunales lentos. (C) | Media |
| 20 | Laguna | Plata y claves | Prompt maestro | No decía que estado/tasaciones.csv se puede leer desde fuera (permiso para Agendar_Remates). (C) | Media |
| 21 | Poda | Documentos | Prompt maestro | Fuera las versiones 3.1 a 5.7 (5 KB, quedan en git). Los tres párrafos de 3 KB pasaron a viñetas sin cambiar palabras. (C) | Baja |
| 22 | Poda | Documentos | INSTRUCCIONES_PJUD.md | El párrafo de versiones, que está en la bitácora. Las rutas {{...}} ahora están definidas en la tabla. (C) | Baja |

## 2. Pendiente, con arreglo claro y sin decisión de por medio

Son cambios de código del robot. Van en otra noche, porque hay un cambio por noche y la lectura se mide por tandas.

| N° | Categoría | Dimensión | Dónde | Escenario o impacto | Severidad |
|---|---|---|---|---|---|
| 23 | Fallo técnico | Continuidad | motor/tasacion.py (TIEMPO_MAX), servidor/diario.py (subprocess sin límite), motor/ia_comun.py | Si inciti o Haiku se cuelgan un día con muchas causas, GitHub mata la corrida a los 40 minutos y el aviso de falla no sale. Con 10 causas simuladas, 43 minutos. (A) | Alta |
| 24 | Fallo técnico | Exactitud | motor/direccion.py y tasacion.py | Dos departamentos rematados juntos salen como uno y se tasa uno. 9083-2024, comprobado con el aviso y la tasación guardada. (C) | Alta |
| 25 | Punto ciego | Exactitud | lector_mercurio.py, modulo1_mercurio.py | Si un cuerpo no se puede listar, o una flecha apunta a una página que no existe, el informe sale como completo y la nota dice "no requiere acción". (A) 0 casos en Diciembre | Alta |
| 26 | Punto ciego | Exactitud | motor/cortador.py (recorte de la página) | Una página con la cornisa en otro formato se pierde entera y el cuadre de roles no lo ve. (A) 0 casos en 33 ediciones | Media |
| 27 | Fallo técnico | Exactitud | motor/extraccion.py | El año de un embargo se lee como dominio (1315-2025), "Año2021" pegado no se lee (5 avisos de unos 785), y el tribunal sale sin número o con la ciudad cortada sin Observación. (A) | Media |
| 28 | Fallo técnico | Exactitud | motor/filtros.py | "Los derechos respecto del departamento" no se reconoce como remate de derechos (19807-2024). (A) | Media |
| 29 | Fallo técnico | Continuidad | modulo1_mercurio.py | Si el diario bloquea al robot, el abogado lee que El Mercurio "todavía no publica la edición". (A) | Media |
| 30 | Fallo técnico | Plata y claves | motor/tasacion.py | Una key de inciti vencida se ve igual que una falla pasajera, todos los días. (A) | Media |
| 31 | Fallo técnico | Plata y claves | servidor/diario.py | Los ensayos no comparten la memoria de tasaciones con la corrida real. Las 5 del 1 de Diciembre (UF 0,174) se pagarían otra vez si esos remates vuelven. (A) | Baja |
| 32 | Fallo técnico | Continuidad | servidor/diario.py | Con Supabase caído toda la mañana, "Hoy no hay informe" le llega varias veces al abogado. (C) | Baja |
| 33 | Incongruencia | Exactitud | modulo1_mercurio.py | El Excel le dice al abogado "Vuelva a ejecutar el programa" y más abajo que no tiene que ejecutar nada. (C) | Baja |
| 34 | Vencimiento | Exactitud | motor/filtros.py y filtro_cbr.py | _CBR_ANIO_MAX es 2027. Desde 2028 un dominio nuevo pasaría a la principal. (C) | Baja |
| 35 | Redundancia | Documentos | filtro_cbr.py, config, comentarios de main.py y modulo5_reporte.py | Funciones y constantes que nadie usa, y comentarios que hablan de ejecutar_mercurio.bat. (A) | Baja |

Las 24 a 28 van a la tanda 11. Las 23, 29, 30 y 32, a la segunda parte de continuidad.

## 3. Pendiente de aclaración

| N° | Categoría | Dimensión | Pregunta | Recomendación | Severidad |
|---|---|---|---|---|---|
| 36 | Laguna | Continuidad | Un informe incompleto antes de las 7, ¿se manda de inmediato o se reintenta y se manda lo que haya a las 7:05? Hoy se manda de inmediato y se pierden los intentos que quedan | Reintentar | Alta |
| 37 | Contradicción de reglas | Exactitud | Si no se pudo leer la comuna y el juzgado es de otra región, hoy se descarta como "Solo RM". Choca con "un dato que no se pudo leer nunca excluye". Con la IA caída se perdían 3 causas buenas de 2 días simulados | A la principal con Observación | Alta |
| 38 | Laguna | Continuidad | Si a las 7 no está publicada la edición entera, el robot se rinde. Si falta solo la sección 1616, sigue a las 8, 9 y 10 | Seguir igual en los dos casos | Media |
| 39 | Punto ciego | Traspaso | TRIAGE, Vale_vista, Investigacion_causas y ESTADO existen solo en este PC | Los tres primeros a git, y ESTADO con una copia en Google Drive | Alta |
| 40 | Incongruencia | Continuidad | El 21 de Octubre se descartó el límite de 60 días sin actividad de GitHub. La documentación de GitHub dice que sí existe para repositorios públicos, y que un flujo desactivado no se puede disparar. Sin commits desde hoy, el robot podría apagarse a fines de Febrero de 2027 | Un commit de documentos al mes | Alta |
| 41 | Fallo técnico | Exactitud | Tres arreglos de pjud_pagina.js, listos en propuestas/ y sin aplicar porque el PJUD no se toca sin decisión de Diego. Un bloqueo se informa como bloqueo, un detalle a medio cargar no pasa por "sin mandamiento", y una Corte vacía no elige la primera de la lista | Aplicarlos y probarlos al retomar el PJUD | Media |

Para cuando se abra la tanda 11. Dominio con dos años distintos (10806-2025). Lotes de población de la RM que se borran sin rastro (12275-2022). Reutilizar una tasación si la causa trae otra propiedad. Nuda propiedad y usufructo. Colina figura con la Corte de San Miguel y podría ser la de Santiago, sin confirmar. Para el PJUD, quién más abre el buzón del robot y filtrar el remitente del correo que toma la tarea.

## 4. Descartado

- La llave rls_auto_enable que marca Supabase, no se puede llamar desde fuera.
- El 20 de Diciembre no fue un caso del hallazgo 1, el historial no cambió.
- Claves en git, ninguna en el historial ni en las tres ramas.
- Dos corridas a la vez, GitHub las pone en fila.
- Precio de Haiku y de inciti, calzan.
- Vigilante, casas en condominio, "Oficina" como calle, "N 3 123" y derechos de agua, ya decididos por Diego.
- Separar ESTADO en dos archivos. Con el resumen arriba ya no hace falta.
- Que TRIAGE deje de "solo crecer", es regla de Diego y todavía pesa 7 KB.

## 5. Comprobación

- 24 de 24 pruebas con código 0, Python 3.14, sobre una copia de lo que quedó en el disco.
- La corrida completa simulada con diario.py y main.py de verdad y la captura del 22 de Diciembre. Un día normal da lo mismo que antes. Las tres fallas inyectadas terminan en el Excel con sus 7 causas y un historial de 525 filas sin repetidas (el historial de partida es el del 18 de Octubre, por eso 7 y no 2).
- Ninguna línea de registro de ESTADO se perdió, comparado línea por línea.
- Copia de todo lo anterior en INFORMES_REPORTES/auditoria_22dic_respaldo.
