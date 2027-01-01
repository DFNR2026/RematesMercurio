# Guía. Trato del abogado con el demandado

Creada el 1 de Enero de 2027 por pedido de Diego. Es el módulo 4 de TRIAGE.md y se lee completa.

## Para qué sirve

El estudio Defensa de tus Bienes contacta a la persona cuya propiedad va a remate. Hay tres medios. La carta va siempre, porque el domicilio siempre existe. El correo y el WhatsApp van solo si el abogado consiguió esos datos y los entrega.

Hay dos caminos.
1. A mano. El informe diario trae la columna Carta con el Word a medio llenar. El abogado lo descarga, lo completa, lo imprime y lo lleva al correo postal. El correo lo copia él mismo desde la plantilla html.
2. Con Claude. El abogado pide algo como "de la causa C-1216-2024 del 20° Civil hazme la carta y envía el correo y el WhatsApp, los datos son estos". Claude hace todo lo de esa persona.

## La carta del informe diario (motor/carta.py)

- La crea el robot cada mañana para cada causa de la tabla principal. No usa IA ni cobra.
- El nombre sale del texto del aviso ("inscrito a nombre de don...") si trae el apellido de la carátula. Si no, va lo que diga la carátula. Los nombres de pila van primero.
- Si no hay nombre, la carta dice "A quien habite esta casa".
- La fecha del remate es siempre posterior al diario. Si no se puede leer, queda una línea para escribirla.
- Las empresas no llevan carta (decisión de Diego).
- La celda avisa qué falta, por ejemplo "Descargar carta (falta el nombre)".
- El enlace sirve 180 días.
- La plantilla es "Plantillas base/Carta - Plantilla ANTES del remate.docx". Si se edita en Word, los datos entre llaves no se tocan, y antes de publicar se corre pruebas/test_carta.py, que avisa si Word partió alguno.

Medido el 1 de Enero de 2027 con 22 ediciones de Diciembre. La fecha se lee en 229 de 230 avisos (el otro es un error del diario). De 199 personas, 85 salen con nombre completo, 105 con apellido y 9 sin nombre.

## Cuando lo pide el abogado

1. Datos que se necesitan. Tribunal, rol y año, nombre completo, y el correo o el teléfono según lo que pida. Si falta alguno se le pregunta, todo junto en un mensaje. Nunca se inventa.
2. Ver si el remate es antes o después de hoy. Según eso se usa la plantilla ANTES o la POSTERIOR.
3. Carta. Se llena la plantilla con {{fecha_carta}}, {{nombre_completo}}, {{direccion}}, {{comuna}} y {{remate_fijado}} o {{fecha_remate}}. Se entrega en Word.
4. Correo. Se llena la plantilla html ({{saludo}}, {{comuna}} y la fecha). El saludo es "Estimado(a) Sr(a). Nombre Apellido:". Asunto "Información sobre el remate de su propiedad". Se envía con el conector de Gmail cuando el abogado dio la dirección de correo y pidió enviarlo. La cuenta de salida todavía no está decidida. Mientras no lo esté, se deja como borrador.
5. WhatsApp. No hay conector. Se abre https://wa.me/56XXXXXXXXX con el mensaje escrito, en el Chrome del abogado con su sesión de WhatsApp Web. Falta probarlo y falta el texto aprobado por Diego o el abogado.
6. Mandato. Solo si lo pide. Hay dos plantillas, "1 causa" y "tradicional". Ver abajo.

Al terminar se dice qué se envió, a quién y qué quedó pendiente.

## Reglas

- De a una persona por vez, cuando el abogado la pide con sus datos. No se hacen envíos masivos ni se arman listas de correos o teléfonos.
- El correo promete que quien responda BAJA no recibe más mensajes. Antes de enviar se busca en Gmail si esa dirección respondió BAJA. Si lo hizo, no se le escribe por ningún medio y se le avisa al abogado.
- No se consulta inciti pagado para sacar nombre, teléfono ni correo (decisión de Diego del 1 de Enero de 2027). La búsqueda gratis de inciti no trae al dueño.
- Las empresas se omiten.
- Los correos y teléfonos no se guardan en esta guía, en git ni en la memoria.

## Mandatos
- Las plantillas de mandato y los ejemplos traen datos personales. Se guardan en GitHub en el repositorio privado DFNR2026/RematesMercurio-privado, nunca en el público (decisión de Diego del 1 de Enero de 2027, que no se pierda nada).

- Se llenan los espacios entre corchetes y no se cambia ni se agrega ninguna frase (decisión de Diego).
- La fecha queda siempre sin completar. Se pone el día en que se juntan en la notaría.
- El domicilio es el de la oficina y queda fijo, igual que los datos del abogado, que ya vienen escritos en las plantillas.
- RUT, estado civil, profesión y nacionalidad los da el abogado. Si faltan, el corchete queda a la vista.
- La plantilla de 1 causa dice fijo "Juzgado Civil de Santiago". Si la causa es de otro tribunal, por ejemplo San Bernardo, no sirve tal cual. Se le avisa al abogado y él decide el texto.

## Pendiente

- Cuenta de Gmail desde la que se envía.
- Texto del WhatsApp.
- Instalar este módulo en la cuenta de Claude del abogado, porque desde ahí no se ve D:\Mercurio.
- Que el abogado revise la parte legal. La Ley 21.719 de datos personales se aplazó al 15 de Octubre de 2027 (Ley 21.855).
