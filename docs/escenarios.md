# Escenarios de análisis – INAMHI BI

## Objetivo

Evaluar cómo las modificaciones controladas en las fuentes de información afectan la priorización de localidades para el monitoreo de lluvias en Ecuador, utilizando los datos integrados de INAMHI y Open-Meteo.

## Escenario 1: BASE

Representa los datos originales obtenidos de las fuentes y procesados mediante el flujo ETL.

- Contiene las 12 localidades evaluadas.
- Utiliza los registros originales de INAMHI y Open-Meteo.
- Aplica la regla de decisión y los umbrales iniciales del Índice de Prioridad de Monitoreo (IPM).
- Sirve como referencia para comparar los escenarios alternativos.

## Escenario 2: CAMBIO_LLUVIA

Evalúa el efecto de una modificación controlada en el pronóstico de precipitación de una localidad.

- Se modifica un registro horario de precipitación para que el acumulado de 24 horas de Manta alcance 75 mm.
- Se recalculan los puntos correspondientes a lluvia.
- Se vuelve a calcular el IPM, la clasificación y la posición de cada localidad.
- Permite observar si la modificación cambia la priorización respecto al escenario BASE.

Este escenario es experimental: el valor modificado no debe interpretarse como una observación meteorológica real.

## Escenario 3: DUPLICADO_HTML

Comprueba que el proceso de limpieza evita que un registro HTML duplicado altere los resultados analíticos.

- Se incorpora una tarjeta HTML duplicada en los datos de prueba.
- El proceso ETL aplica la deduplicación antes de calcular los resultados.
- Se espera que las alertas únicas y los resultados de priorización se conserven.
- La comparación con BASE permite verificar si el duplicado fue neutralizado por la limpieza.

## Resultados registrados en PostgreSQL

Los resultados de los tres escenarios se almacenan en la tabla `fact_prioridad_lluvias`.

La granularidad de esta tabla es una fila por localidad y escenario. Por tanto, los escenarios se consultan y comparan de forma independiente; no deben sumarse como si fueran una sola población.

Resultados comprobados en la ejecución registrada del proyecto:

| Escenario | Localidades | IPM máximo |
|---|---:|---:|
| BASE | 12 | 6 |
| CAMBIO_LLUVIA | 12 | 7 |
| DUPLICADO_HTML | 12 | 6 |
| **Total de filas** | **36** | — |

## Criterios de comparación

Para analizar las diferencias entre escenarios se consideran:

- Lluvia acumulada en 24 horas (`lluvia_24h_mm`).
- Puntos asignados por lluvia (`pts_lluvia`).
- Puntos asignados por alertas (`pts_alerta`).
- Índice de Prioridad de Monitoreo (`ipm`).
- Clasificación (`clasificacion`).
- Posición en el ranking (`posicion`).

La comparación debe identificar las localidades cuyo IPM, clasificación o posición cambió en CAMBIO_LLUVIA respecto a BASE. Para DUPLICADO_HTML, debe comprobar que los resultados de priorización se mantienen respecto a BASE.

## Limitaciones e interpretación

- Los escenarios son variantes experimentales de los datos, no períodos temporales.
- CAMBIO_LLUVIA representa una modificación deliberada de un dato de entrada y no un pronóstico oficial.
- DUPLICADO_HTML evalúa el tratamiento de duplicados en el flujo de limpieza.
- El IPM es una regla académica de priorización para este proyecto; no sustituye los avisos ni las alertas oficiales de INAMHI.
- Las conclusiones deben limitarse a las localidades, fuentes y registros disponibles en el conjunto de datos utilizado.
