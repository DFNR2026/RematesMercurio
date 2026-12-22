# Ciclo 3, tanda 10. Medición en copia (21 de Diciembre de 2026)

Se publica la misma noche que la tanda 9, por decisión de Diego del 21 de Diciembre a las 22:01, porque en Diciembre bajó el flujo de avisos (entre 16 y 51 leídos por día) y esperar una corrida serviría de poco. Es una excepción a la regla de un cambio de código por noche. Se aplica encima de la tanda 9 con python -I Mejora_continua/ciclo3_tanda10/aplicar_tanda10.py RAIZ. Medida sobre las 20 capturas de Diciembre, la del 1 y 12 ediciones viejas (33 ediciones, 1.810 avisos, 786 textos distintos). Reemplaza a la primera versión de este archivo, que solo traía la tasación.

## DR1. Remates de derechos a Descartadas (motor/filtros.py)

Decisión de Diego del 21 de Diciembre de 2026, los remates de derechos quedan totalmente descartados. Van a Descartadas con el motivo "Remate de derechos (6,25%)", no se tasan y no se anotan en la memoria. Solo cuenta si los derechos son lo que se remata. El aviso que nombra los derechos en los bienes comunes no se toca, ni el que remata la totalidad o el 100%. Un aviso pegado a otro o con varios remates sigue el camino de siempre.

En 786 textos distintos encuentra 13 causas, revisadas una por una, las 13 son remates de derechos. Cero tomadas por error. 26166-2018, 10-2025, 23175-2019, 34036-2019, 5852-2021 y 12090-2024 salen de la principal. 12450-2024, 3778-2020 y 16897-2023 pasan de Excluidas, y 9505-2024 y 11259-2023 cambian de motivo. 117-2024 y 17645-2024, que desaparecían como terrenos sin calle, ahora quedan a la vista en Descartadas.

## CR1. Avisos pegados (motor/cortador.py)

El corte no reconocía un aviso que empieza después de "Secretaría.-" (con guion), ni los que empiezan con "EN QUINTO LLAMADO" o "EXTRACTO PARA PUBLICACIÓN". Dos daños reales.
1. El 14 y 15 de Diciembre el 14497-2024 iba pegado al 3923-2025, ya informado, y quedó escondido sin alarma. Salió solo el 16 y tiene dominio de 2024, así que no se perdió nada.
2. "VIGÉSIMO SÉPTIMO" quedaba al final del aviso anterior y la causa llegaba como "Juzgado Civil de Santiago" sin número. 12684-2025 es del 27° Civil y 21126-2024 del 23° Civil.

Ninguna dirección, carátula ni color se pierde. Los avisos con texto nuevo se midieron con la lectura guardada del mismo aviso, comprobada contra el texto nuevo. En la corrida real Haiku los lee de nuevo. test_cortador.py pasa de 110 a 111 avisos el 6 de Octubre, porque un extracto de posesión efectiva queda separado del 12153-2025.

## TAS. Tasación (motor/tasacion.py)

| Cambio | Caso real |
|---|---|
| La torre del aviso se exige en la propiedad del SII | 2225-2021 (rol 5200-208) y 21097-2023 (rol 60-883) |
| "DPB 1803" es la torre B. "DPA" ya no se toma por defecto | 9348-2025 (rol 1940-401) |
| Dos números de calle | 15187-2025 (rol 1537-50) y 2087-2024 (el 717 es un sitio eriazo) |
| El sitio y la manzana del aviso ("CS D 1") | 9860-2024 (rol 6536-41, 121 m² útiles y 1.916 de terreno) |
| La búsqueda sigue hasta que la regla elige | |

De las 11 con Tasación no encontrada quedan 5. Se encuentran 4, 2087-2024 pasa a "No es casa ni departamento" y 10-2025 va a Descartadas. Las 160 búsquedas de Noviembre y las 18 propiedades de Diciembre halladas por dirección dan lo mismo. Las 5 que quedan. 6757-2025, 14187-2024 y 2285-2020, inciti no trae la propiedad (probadas 12, 10 y 12 formas). 12684-2025, nueve iguales sin el edificio. 12700-2025, dos iguales, fuera de interés según Diego.

Costo. UF 0,0348 más IVA por cada propiedad que ahora se encuentre, dentro del plan del mes.

## Pruebas y hashes

23 pruebas del proyecto terminan bien, con test_tanda10.py nueva.

| Archivo | Hash |
|---|---|
| motor/tasacion.py | b5fa804c4613bda31bf079e71524213d32f1d0e0 |
| motor/filtros.py | 324d913fd6745a5baba7c18677c3342f0830e8fe |
| motor/cortador.py | 7c86707c6a1cd9c4f12b63fd751fe548818e599c |
| pruebas/test_cortador.py | 2ccbc2cc9f4b6aa80328b83ddbb046ea9f190649 |
| pruebas/test_tanda10.py | 931849744ebb59cd2de000d689566b6eda0add07 |

## Cifras esperadas de la corrida del 22 de Diciembre (tandas 9 y 10 juntas)

1. Código 0 y correo como siempre, con el mismo formato del Excel.
2. Rojos de Haiku en el log entre 0 y 2.
3. Si se republican 1297-2023 y 9860-2024, van a "Ya informadas" con dirección.
4. Si se republican 26166-2018, 10-2025, 12450-2024 o 117-2024, van a Descartadas con "Remate de derechos".
5. Si se republica 12684-2025, llega como 27° Juzgado Civil. Puede entrar como nueva, porque la memoria la tiene con el tribunal sin número.
6. Ninguna causa en Descartadas como "Remate de derechos" que remate la propiedad completa. Cada una se revisa contra su aviso.
7. Los avisos que cambian de corte se consultan otra vez a Haiku, así que puede haber algunas consultas más que lo normal.

Cómo saber de cuál tanda viene un problema. Una dirección mal leída en un aviso con el mismo corte de antes es de la tanda 9. Un aviso partido, un tribunal cambiado o un conteo raro de avisos es de CR1. Una causa que falta en la principal y está en Descartadas con "Remate de derechos" es de DR1. Una propiedad mal elegida o una tasación rara es de TAS. Cada arreglo va en su propio commit y se puede deshacer solo.
