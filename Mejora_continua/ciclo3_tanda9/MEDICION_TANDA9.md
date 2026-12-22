# Ciclo 3, tanda 9. Medición en copia (21 de Diciembre de 2026)

Mini kaizen pedido por Diego. Meta, que ninguna causa llegue al Excel con la dirección sin comprobar cuando el aviso la trae.

Medido en la terminal del PC de Diego, en una copia fuera de D:\Mercurio (Python 3.13, RapidFuzz 4.0.1), sobre main en 9e49d2f. Las 20 capturas del 2 al 21 de Diciembre rehechas con las respuestas de Haiku de cada captura y la memoria tomada de los Excel reales. Con el código publicado, las 20 ediciones dieron las mismas cifras que el servidor en las siete tablas. Además, las 12 ediciones viejas del disco y la del 1 de Diciembre. Total 33 ediciones y 1.810 avisos, 1.327 con lectura de Haiku guardada (los otros 483 son de ediciones viejas sin respuestas).

| Arreglo | Archivo | Qué hace | Avisos que pasan de rojo a verde | Causas |
|---|---|---|---|---|
| D13 | motor/direccion.py y motor/tasacion.py | "Taller" cuenta como tipo de unidad. Un taller o un local no se busca en inciti, para no pagar la tasación del departamento del mismo número | 4 | 17442-2023 |
| D14 | motor/direccion.py | Si la frase de la unidad dice "Unidad A13" y la IA dio "casa A13", vale solo si "casa A13" está impreso en el aviso | 5 | 22524-2024, 15214-2024 |
| D15 | motor/direccion.py | Punto o coma de miles en el número de la calle ("N° 19.761", "número 1,302") | 3 | 9860-2024 |
| D16 | motor/numeros_texto.py | "B-cuatrocientos cinco" es "B-405" | 1 | 1379-2025 |
| D17 | motor/direccion.py | Pasaje cuyo nombre es un número y no tiene numeración. Se completa el nombre desde la frase, el "número" del lote ya no se toma como el número de la calle, y el lote y la manzana van en la dirección. Solo "Pasaje" sin nombre nunca queda en verde | 4 | 26166-2018 |
| M2 | motor/extraccion.py | Dos remates numerados "1.-" y "2.-" con el mismo mínimo se cuentan como dos | 3 | 1297-2023 |

Juntos, del 2 al 21 de Diciembre los rojos bajan de 26 a 6 (de 641 avisos leídos, 4,1% a 0,9%). Cero avisos de verde a rojo, cero direcciones en verde que cambien de texto, cero carátulas o inscripciones cambiadas y cero filas que cambien de tabla, en las 33 ediciones. Las 4 causas con "Dirección no comprobada" del Excel quedan con su dirección.

Con las 1.910 respuestas de Haiku guardadas desde Octubre (sin el texto del aviso, comprobadas contra sus propias frases, así que es una medida aproximada), 13 pasan de rojo a verde y ninguna al revés.

Simulado. Con M2 el aviso 1297-2023 cambia de 1 a 2 remates, y la huella de la respuesta guardada incluye esa cantidad. En la medición se usó la lectura guardada, que ya traía las 2 direcciones. En la corrida real Haiku lo lee de nuevo una vez (menos de un centavo de dólar).

Los 6 rojos que quedan son 3 causas, y ninguna llegó a la tabla principal. 8218-2025 (una lectura dice terreno sin calle y la otra sin dato, tipo D4c, que no se toca por decisión de Diego), 13253-2025 (condominio de Chicureo sin calle en el aviso) y 13255-2025 (la IA copió "lote" y el aviso dice "Lote", tipo D3).

Pruebas. test_tanda9.py nueva con los avisos reales en pruebas/datos_tanda9. Las 22 pruebas del proyecto terminan bien. Sin los arreglos, test_tanda9 falla.

Se aplica con python -I Mejora_continua/ciclo3_tanda9/aplicar_tanda9.py RAIZ, que exige el texto original exacto y copia las pruebas. Hash de git esperados.

| Archivo | Hash |
|---|---|
| motor/direccion.py | 0a047b0dbf6c7a33bf4e941b0bfa2aa2ab979042 |
| motor/extraccion.py | afb00a58551efbed907d1a6a310b64964b2aa8aa |
| motor/numeros_texto.py | 8c042b771bdeff85e374e1948da2976a3a39bbcd |
| motor/tasacion.py | da143501157745d4c514032dfb3a5980346f318b |
| pruebas/test_tanda9.py | fcb76a915548402b0790c4555f2a4c3a955d2129 |
| pruebas/datos_tanda9/avisos_diciembre.json | 534293fc84c584dcf7f994b07fb397d855067ea5 |

## Cifras esperadas de la primera corrida real (22 de Diciembre si se publica esta noche)

1. Código 0 y correo como siempre. El mismo formato del Excel.
2. Rojos de Haiku en el log entre 0 y 2. Entre el 2 y el 21 de Diciembre fueron 26 en 20 días y con la tanda habrían sido 6.
3. Si se republican 1297-2023 y 9860-2024 (salieron el 19, 20 y 21), van a "Ya informadas" y ahora con dirección, "Quinta Avenida 1437" y "Los Peumos 19761".
4. Ninguna causa cambia de tabla por esta tanda.
5. Si aparece "Dirección no comprobada" en la principal, es un tipo nuevo y se revisa con la captura del día.
