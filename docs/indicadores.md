# Diccionario de KPI – INAMHI BI

La granularidad de `fact_prioridad_lluvias` es una fila por localidad y escenario. Los KPI se calculan sobre el escenario y los filtros activos.

| KPI | Fórmula | Unidad | Interpretación / acción |
|---|---|---|---|
| Localidades evaluadas | COUNT(*) | localidades | Cobertura del catálogo integrado. Verificar localidades excluidas por datos horarios insuficientes. |
| Prioridad alta | COUNT(clasificacion = ALTA) | localidades | Volumen de localidades con IPM igual o superior al umbral alto. Revisar primero el detalle de estas localidades. |
| Prioridad media o alta | COUNT(clasificacion IN MEDIA, ALTA) | localidades | Grupo que requiere revisión/seguimiento según la regla académica. |
| Lluvia promedio 24 h | AVG(lluvia_24h_mm) | mm | Contextualiza la precipitación acumulada pronosticada del grupo filtrado. |
| IPM promedio | AVG(ipm) | puntos (0–7 en la regla original) | Resume la prioridad calculada, sin sustituir la inspección individual. |
| Lluvia máxima 24 h | MAX(lluvia_24h_mm) | mm | Identifica el mayor acumulado pronosticado en el conjunto filtrado. |

**Filtros:** escenario, provincia, clasificación y localidad. **Referencia:** BASE cuando se comparan escenarios. **Dirección:** para prioridad operativa, valores mayores de IPM, lluvia y clase requieren mayor atención analítica; no son umbrales oficiales de riesgo.

**Responsable sugerido:** equipo académico/analista de monitoreo. **Limitación:** el IPM es un indicador didáctico, el pronóstico proviene de un modelo y la alerta INAMHI se asigna a localidades por cobertura regional según el ETL.
