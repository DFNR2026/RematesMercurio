# Medición de la tanda 14 (28 de Diciembre de 2026)

En copias, sin internet, sin Haiku, sin inciti y sin cobro. Los scripts están en ronda_romper/scripts y los del revisor en ronda_romper/scripts/revisor, con las rutas de esa zona de pruebas.

## 75 ediciones reales, código publicado (728300b) contra tanda 14

| Causa | Días | Antes | Ahora |
|---|---|---|---|
| 574-2025 (Colina) | 27, 29 y 30 de Noviembre | Eliminada con un partidor | Se lee sola, terreno sin calle |
| 10-2025 (Peñaflor) | 2, 4 y 5 de Noviembre | Eliminada con un partidor | Descartadas, derechos del 5% |
| 10-2025 (Peñaflor) | 3 de Noviembre | Principal con una dirección ajena | Descartadas, derechos del 5% |
| 548-2025 y 3459-2020 | 11 y 12 de Noviembre | Pegadas en una fila | Separadas. 548 en la principal, 3459 (Curicó) terreno sin calle |
| 15893-2024 y 18510-2019 | 27 de Octubre | Pegadas en una fila | Separadas. Excluida por dominio 2022 y fuera de la RM |
| 118-2026 | 14 de Noviembre | Excluida con dominio 2026, ajeno | Excluida con dominio 2024, el suyo |
| 8703-2020 | 26 de Noviembre | Dominio 2004, ajeno | Dominio 2013, el suyo |
| 11540-2023 | 22 de Octubre | Dominio ajeno y sin carátula | Con su carátula y su dominio |

Con la memoria simulada día a día, la principal pasa de 463 a 466 filas. 5 son avisos pegados que se repiten (11500-2024 y 4611-2023) y no se tasan. 5 avisos cambian de texto y Haiku los leería de nuevo, menos de un centavo de dólar en total.
Cortar las 75 ediciones toma 3,8 segundos antes y 4,0 ahora.

## Daños a propósito, pérdidas calladas de la principal

| Daño | Casos | Antes | Ahora |
|---|---|---|---|
| Pegado a un partidor que termina en correo | 1.547 | 290 | 6 |
| Lo mismo, conservando la palabra REMATE si la trae | 1.547 | 36 | 0 |
| Partidor pegado detrás | 1.547 | 23 | 2 |
| REMATE en minúscula o partido | 2.402 | 20 | 5 |
| Sin REMATE, sin punto final, o ambas | 3.930 | 14 | 7 |
| Rol mal impreso, 9 formas | 13.154 | 89 | 11 |
| Tribunal dañado, 4 formas | 5.911 | 79 | 68 |
| Falta un renglón, u ocho | 3.094 | 43 | 41 |
| Falta la segunda mitad del aviso | 1.547 | 78 | 8 |
| Falta la primera mitad del aviso | 1.547 | 105 | 81 |
| Media columna cruzada con el aviso siguiente | 1.540 | 71 | 55 |

Causa buena pegada detrás de otro aviso sin su cierre, 150 casos por fila.

| El primero es | Antes | Ahora |
|---|---|---|
| Partidor | 115 | 0 |
| Policía Local | 108 | 0 |
| Ya informada | 72 | 0 |
| Voluntaria | 70 | 13 |
| Cobranza, Familia o Trabajo | 59 | 0 |
| Oficina o sitio | 53 | 0 |
| Terreno sin calle | 51 | 0 |
| Derechos | 22 | 0 |
| Principal, dominio, Banco Estado o fuera de la RM | 2 a 5 | 0 a 1 |

## Revisor independiente, dos vueltas

Unas 10.490 causas reales pegadas de a pares sin el cierre. Falta callada de 133 a 3, tribunal distinto de 599 a 30 e inscripción ajena de 162 a 22. Ninguna empeora contra el código publicado. Estas cifras son de la segunda vuelta. Después se ajustaron detalles que él mismo anotó, con 0 diferencias en las 75 ediciones, y esos ajustes ya no los revisó él.

La prueba test_tanda14 detecta 16 de 19 cambios equivocados puestos a propósito. No ve tres (el tope de 36 letras subido a 60, la distancia de 45 letras bajada a 5 y la palabra CAUSA ROL quitada).

## Lo que queda sin cubrir, sin casos reales

- Una voluntaria sin su cierre, pegada a un aviso sin la palabra REMATE.
- Un partidor sin "mínimo", pegado a un aviso civil sin mayúsculas.
- "28 JUZGADO" sin el ° después de un correo sale sin número, con su Observación.
- Lo que PLAN.md de la ronda dejó anotado como no arreglar.
