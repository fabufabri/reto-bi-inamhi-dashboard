# Validación del proyecto BI: ETL al dashboard decisional

**Proyecto:** `proyecto_etl_dashboard`

**Base de datos:** `etl_lluvias`

**Fecha de validación:** 1 de diciembre de 2026

**Entorno:** Docker Compose, PostgreSQL 16, FastAPI y React

## 1. Objetivo

Documentar las pruebas técnicas y funcionales realizadas para comprobar la disponibilidad de los servicios, la conexión del backend con PostgreSQL, la integridad de los datos, los KPI, la consistencia del ranking, los escenarios experimentales, los filtros y el simulador de umbrales.

## 2. Entorno de ejecución

Comando de inicio:

```powershell
docker compose -f docker-compose.standalone.yml up --build -d
```

| Servicio | Tecnología | Puerto local | Estado observado |
|---|---|---:|---|
| `bi_db` | PostgreSQL 16 | 5434 | Up (healthy) |
| `bi_backend` | FastAPI / Uvicorn | 8002 | Up |
| `bi_frontend` | React servido con Nginx | 8082 | Up |

- Dashboard: http://localhost:8082
- API: http://localhost:8002
- Documentación: http://localhost:8002/docs
- Health check: http://localhost:8002/api/health

La base configurada en Docker Compose es `etl_lluvias`.

## 3. Resultados de las validaciones

### 3.1. Estado de los servicios Docker

**Comando:**

```powershell
docker compose -f docker-compose.standalone.yml ps
```

**Resultado observado:**
- `bi_db`: `Up (healthy)`.
- `bi_backend`: `Up`.
- `bi_frontend`: `Up`.

**Conclusión:** aprobada. Los tres servicios estaban activos y PostgreSQL reportó estado saludable.

**Evidencia:** `docs/evidencias/01_docker_ps.png`, que muestra el estado de los contenedores Docker.

### 3.2. Conexión del backend con PostgreSQL

**Endpoint:** `GET http://localhost:8002/api/health`

**Comando:**

```powershell
Invoke-RestMethod -Uri "http://localhost:8002/api/health" -Method Get |
ConvertTo-Json -Depth 5
```

**Respuesta obtenida:**

```json
{
  "status": "ok",
  "database": "etl_lluvias",
  "server_time": "2026-12-01T05:04:33.705847+00:00"
}
```

**Conclusión:** aprobada. La API respondió con estado `ok` e identificó la base de datos `etl_lluvias`.

**Evidencia:** `docs/evidencias/02_health.png`, con la respuesta satisfactoria de la API y su conexión con PostgreSQL.

### 3.3. Integridad y granularidad

**Objetivo:** comprobar que exista una fila por localidad y escenario, sin duplicados en la granularidad de la tabla de hechos.

**Consulta ejecutada:**

```sql
SELECT
    escenario_id,
    COUNT(*) AS filas,
    COUNT(DISTINCT localidad_id) AS localidades_unicas,
    COUNT(*) - COUNT(DISTINCT localidad_id) AS duplicados_granularidad
FROM fact_prioridad_lluvias
GROUP BY escenario_id
ORDER BY escenario_id;
```

**Resultado observado en PostgreSQL:**

| Escenario | Filas | Localidades únicas | Duplicados de granularidad |
|---|---:|---:|---:|
| BASE | 12 | 12 | 0 |
| CAMBIO_LLUVIA | 12 | 12 | 0 |
| DUPLICADO_HTML | 12 | 12 | 0 |
| **Total** | **36** | **36** | **0** |

**Conclusión:** aprobada. Cada escenario contiene 12 localidades únicas y no presenta duplicados en la granularidad de `fact_prioridad_lluvias`.

**Evidencia:** `docs/evidencias/03_integridad_granularidad.png`.

### 3.4. Cálculo de KPI del escenario BASE: SQL vs. Dashboard

**Objetivo:** contrastar los indicadores agregados calculados directamente en PostgreSQL con los presentados en el Resumen ejecutivo del dashboard, usando el escenario `BASE` y todos los filtros en «Todas».

**Consulta SQL ejecutada:**

```sql
SELECT
    COUNT(*) AS localidades_evaluadas,
    COUNT(*) FILTER (WHERE clasificacion = 'ALTA') AS prioridad_alta,
    COUNT(*) FILTER (WHERE clasificacion IN ('ALTA','MEDIA')) AS prioridad_media_alta,
    ROUND(AVG(lluvia_24h_mm)::numeric, 2) AS lluvia_promedio_mm,
    ROUND(AVG(ipm)::numeric, 2) AS ipm_promedio,
    MAX(lluvia_24h_mm) AS lluvia_maxima_mm
FROM fact_prioridad_lluvias
WHERE escenario_id = 'BASE';
```

**Comparación observada:**

| Indicador | SQL | Dashboard | Comparación |
|---|---:|---:|---|
| Localidades evaluadas | 12 | 12 | Coincide |
| Prioridad ALTA | 7 | 7 | Coincide |
| Prioridad MEDIA o ALTA | 10 | 10 | Coincide |
| Lluvia promedio | 14.13 mm | 14.1 mm | Coincide por redondeo visual |
| IPM promedio | 4.33 | 4.33 | Coincide |
| Lluvia máxima | 33.00 mm | 33 mm | Coincide |

**Conclusión:** aprobada para los KPI contrastados en el Resumen ejecutivo. La lluvia promedio se muestra con un decimal en la interfaz (14.1 mm) y con dos decimales en SQL (14.13 mm). La lluvia máxima de 33.00 mm coincide con los 33 mm visibles en la tarjeta de la sección **Análisis de lluvias** (evidencia 10).

**Evidencias:** `docs/evidencias/04_kpi_dashboard_base.png` y `docs/evidencias/10_lluvia_maxima_analisis.png`. La captura SQL independiente de KPI no está incluida.

### 3.5. Consistencia del ranking

**Objetivo:** comprobar que la posición almacenada coincida con un ranking recalculado mediante `ROW_NUMBER()` para cada escenario.

**Criterio de ordenamiento:** IPM descendente, lluvia acumulada en 24 horas descendente e identificador de localidad ascendente.

**Consulta:**

```sql
WITH orden AS (
    SELECT
        escenario_id,
        localidad_id,
        posicion,
        ROW_NUMBER() OVER (
            PARTITION BY escenario_id
            ORDER BY ipm DESC, lluvia_24h_mm DESC, localidad_id ASC
        ) AS posicion_calculada
    FROM fact_prioridad_lluvias
)
SELECT *,
       (posicion = posicion_calculada) AS posicion_correcta
FROM orden
WHERE posicion <> posicion_calculada;
```

**Resultado obtenido:** `(0 rows)`.

**Conclusión:** aprobada. No se encontraron diferencias entre las posiciones almacenadas y las recalculadas.

**Evidencia:** `docs/evidencias/12_ranking_localidades_sql.png`. La captura de una consulta ROW_NUMBER() independiente no está incluida; el archivo respalda la comparación del ranking de localidades.

### 3.6. Resistencia a duplicados HTML

**Objetivo:** comprobar que `DUPLICADO_HTML` conserve IPM, clasificación y posición de `BASE`.

**Consulta:**

```sql
SELECT
    b.localidad,
    b.ipm AS ipm_base,
    d.ipm AS ipm_duplicado,
    b.clasificacion AS clase_base,
    d.clasificacion AS clase_duplicado,
    b.posicion AS posicion_base,
    d.posicion AS posicion_duplicado
FROM fact_prioridad_lluvias b
JOIN fact_prioridad_lluvias d USING (localidad_id)
WHERE b.escenario_id = 'BASE'
  AND d.escenario_id = 'DUPLICADO_HTML'
  AND (b.ipm, b.clasificacion, b.posicion)
      IS DISTINCT FROM
      (d.ipm, d.clasificacion, d.posicion);
```

**Resultado obtenido:** `(0 rows)`.

**Conclusión:** aprobada. No se encontraron diferencias en IPM, clasificación ni posición entre `BASE` y `DUPLICADO_HTML`.

**Evidencia:** `docs/evidencias/13_comparacion_duplicados_sql.png` y `docs/evidencias/15_comparacion_resultados_base_duplicado.png`.

### 3.7. Contraste de escenarios con las salidas documentadas del ETL

**Objetivo:** contrastar los resultados almacenados de los tres escenarios con los resultados documentados durante el proceso ETL, evitando presentar como validación independiente los valores calculados desde la misma fuente que alimenta la base de datos.

**Fuentes de referencia del proceso ETL:**

- `README.md`: documenta las 12 filas procesadas y el IPM máximo de los escenarios.
- `resultados_etl.md`: documenta para `BASE` 12 filas, IPM máximo 6 y distribución de 7 ALTA, 3 MEDIA y 2 BAJA.
- Notebook ETL: contiene la descripción de los escenarios `CAMBIO_LLUVIA` y `DUPLICADO_HTML`. Para demostrar de forma independiente la distribución ALTA/MEDIA/BAJA de las variantes, se debe adjuntar la salida del notebook correspondiente.

**Consulta ejecutada sobre PostgreSQL:**

```sql
SELECT
    escenario_id,
    COUNT(*) AS filas,
    MAX(ipm) AS ipm_max,
    COUNT(*) FILTER (WHERE clasificacion = 'ALTA') AS alta,
    COUNT(*) FILTER (WHERE clasificacion = 'MEDIA') AS media,
    COUNT(*) FILTER (WHERE clasificacion = 'BAJA') AS baja
FROM fact_prioridad_lluvias
GROUP BY escenario_id
ORDER BY escenario_id;
```

**Valores de referencia documentados:**

| Escenario | Filas | IPM máximo | Distribución ALTA / MEDIA / BAJA |
|---|---:|---:|---|
| BASE | 12 | 6 | 7 / 3 / 2 (`resultados_etl.md`) |
| CAMBIO_LLUVIA | 12 | 7 | La distribución 7 / 3 / 2 debe contrastarse con la salida del notebook ETL |
| DUPLICADO_HTML | 12 | 6 | La distribución 7 / 3 / 2 debe contrastarse con la salida del notebook ETL |

**Alcance de la comprobación:** los valores de filas e IPM máximo se contrastan con los resultados documentados del ETL. La distribución de `BASE` también está documentada en `resultados_etl.md`. Para las distribuciones de `CAMBIO_LLUVIA` y `DUPLICADO_HTML`, no se debe afirmar que existe una comparación independiente con el ETL hasta incorporar la salida correspondiente del notebook. Si se usan únicamente los valores de esta consulta SQL, deben describirse como resultados calculados desde los registros almacenados, no como una referencia ETL independiente.

**Estado:** parcialmente documentada. Falta adjuntar la salida real de esta consulta y, para cerrar la comparación independiente de las distribuciones de las variantes, la salida del notebook ETL.

**Evidencias:** `docs/evidencias/11_comparacion_escenarios_sql.png` y `docs/evidencias/14_validacion_deduplicacion_etl.png`. La distribución 7/3/2 se presenta como agregación de PostgreSQL para cada escenario; la prueba del notebook respalda la deduplicación, no una comparación independiente de todos los conteos de clase.

### 3.8. Escenario experimental de cambio de lluvia

**Objetivo:** comprobar que el cambio experimental de precipitación se refleje en el IPM y en el ranking.

**Consulta ejecutada:**

```sql
SELECT
    b.localidad,
    b.lluvia_24h_mm AS lluvia_base,
    c.lluvia_24h_mm AS lluvia_cambio,
    b.ipm AS ipm_base,
    c.ipm AS ipm_cambio,
    b.posicion AS posicion_base,
    c.posicion AS posicion_cambio
FROM fact_prioridad_lluvias b
JOIN fact_prioridad_lluvias c USING (localidad_id)
WHERE b.escenario_id = 'BASE'
  AND c.escenario_id = 'CAMBIO_LLUVIA'
  AND (b.lluvia_24h_mm, b.ipm, b.posicion)
      IS DISTINCT FROM
      (c.lluvia_24h_mm, c.ipm, c.posicion)
ORDER BY c.posicion;
```

**Resultados obtenidos:**

| Localidad | Lluvia BASE | Lluvia cambio | IPM BASE | IPM cambio | Posición BASE | Posición cambio |
|---|---:|---:|---:|---:|---:|---:|
| Manta | 32.30 mm | 75.00 mm | 6 | 7 | 2 | 1 |
| Durán | 33.00 mm | 33.00 mm | 6 | 6 | 1 | 2 |

**Interpretación:** Manta aumenta su precipitación experimental de 32.30 mm a 75.00 mm. Su IPM sube de 6 a 7 y pasa de la segunda a la primera posición. Durán mantiene 33.00 mm e IPM 6, pero pasa de la primera a la segunda posición.

El cambio es localizado: se intercambian las posiciones de Manta y Durán. La composición de las siete localidades clasificadas como ALTA y la pertenencia del Top 5 se mantienen; cambia el orden relativo de Manta y Durán dentro del ranking.

**Conclusión:** aprobada. El escenario experimental modifica los resultados de Manta y recalcula el ranking, sin alterar la composición del Top 5 ni la cantidad de localidades ALTA.

**Evidencias:** `docs/evidencias/11_comparacion_escenarios_sql.png` y `docs/evidencias/12_ranking_localidades_sql.png`.

### 3.9. Filtros del dashboard: casos con y sin coincidencias

**Objetivo:** comprobar el comportamiento del filtro por localidad y provincia, tanto cuando existen registros como cuando la combinación seleccionada no devuelve resultados.

#### Caso A. Filtro sin coincidencias

En el dashboard se seleccionó:

- Escenario: `BASE`.
- Provincia: todas.
- Clasificación: `ALTA`.
- Localidad: `Esmeraldas`.

Esmeraldas aparece clasificada como `MEDIA` en `BASE`; por tanto, la combinación no devuelve localidades. La interfaz mostró cero localidades, indicadores numéricos en cero, promedios sin datos y gráficos vacíos, sin presentar un error visible.

La prueba se observó en la vista **Resumen ejecutivo**. La tabla de detalle no formó parte de esa captura. En el código del frontend, el componente `DataTable` muestra el mensaje «No hay localidades para los filtros seleccionados» cuando la consulta no devuelve filas. La captura de esta prueba corresponde a la vista **Resumen ejecutivo**, donde se observaron los KPI y gráficos vacíos; no se registró una captura independiente de la tabla de detalle en estado vacío.

#### Caso B. Filtro con coincidencias: provincia Guayas

En el dashboard se seleccionó:

- Escenario: `BASE`.
- Provincia: `Guayas`.
- Clasificación: todas.
- Localidad: todas.

**Consulta SQL de indicadores:**

```sql
SELECT
    COUNT(*) AS localidades_evaluadas,
    COUNT(*) FILTER (WHERE clasificacion = 'ALTA') AS prioridad_alta,
    COUNT(*) FILTER (WHERE clasificacion IN ('ALTA','MEDIA')) AS prioridad_media_alta,
    ROUND(AVG(lluvia_24h_mm)::numeric, 2) AS lluvia_promedio_mm,
    ROUND(AVG(ipm)::numeric, 2) AS ipm_promedio
FROM fact_prioridad_lluvias
WHERE escenario_id = 'BASE'
  AND provincia = 'Guayas';
```

**Resultado SQL vs. Dashboard:**

| Indicador | SQL | Dashboard |
|---|---:|---:|
| Localidades evaluadas | 2 | 2 |
| Prioridad ALTA | 2 | 2 |
| Prioridad MEDIA o ALTA | 2 | 2 |
| Lluvia promedio | 25.05 mm | 25.1 mm |
| IPM promedio | 5.50 | 5.5 |

La diferencia de precisión en la lluvia promedio corresponde al redondeo visual del dashboard.

**Consulta SQL del detalle:**

```sql
SELECT
    localidad,
    provincia,
    lluvia_24h_mm,
    ipm,
    clasificacion,
    posicion
FROM fact_prioridad_lluvias
WHERE escenario_id = 'BASE'
  AND provincia = 'Guayas'
ORDER BY posicion;
```

**Resultado obtenido:**

| Localidad | Provincia | Lluvia 24 h | IPM | Clasificación | Posición |
|---|---|---:|---:|---|---:|
| Durán | Guayas | 33.00 mm | 6 | ALTA | 1 |
| Guayaquil | Guayas | 17.10 mm | 5 | ALTA | 5 |

Los indicadores y los registros individuales coinciden con la vista **Resumen ejecutivo**, en la que se visualizó el gráfico y la tabla de prioridad por localidad.

**Conclusión:** aprobada. Se comprobó un caso sin coincidencias y otro con resultados. Para Guayas, tanto los KPI como las localidades, sus posiciones y sus valores coinciden con PostgreSQL.

**Evidencias:** `docs/evidencias/05_filtro_guayas_dashboard.png`, `docs/evidencias/06_filtro_guayas_dashboard_detalle.png` (detalle de localidades filtradas) y `docs/evidencias/07_filtro_guayas_sql.png`. La captura del filtro sin coincidencias no está incluida.

### 3.10. Simulador de umbrales: validación funcional de la API y la interfaz

**Objetivo:** comprobar que el simulador valide los parámetros recibidos, recalcule el IPM y la clasificación, actualice el ranking e identifique las localidades que entran o salen del Top 5, sin modificar los registros almacenados.

La validación se realizó mediante solicitudes `POST` al endpoint `http://localhost:8002/api/simulate`, usando el escenario `BASE` y las 12 localidades. La respuesta incluye `rows` con los resultados por localidad y `summary` con los conteos agregados.

#### Prueba previa. Recalculo del ranking y resumen

Se ejecutó un escenario de prueba con `corte_1 = 1`, `corte_2 = 10`, `corte_3 = 100`, `ipm_media = 2`, `ipm_alta = 4` y `alerta_extrema_puntos = 1`.

**Resultados obtenidos en la API:**

| Indicador | Resultado |
|---|---:|
| Localidades evaluadas | 12 |
| Top 5 original | 5 |
| Top 5 simulado | 5 |
| Localidades que entran al Top 5 | 1 |
| Localidades que salen del Top 5 | 1 |
| Localidades con cambio | 12 |
| Clasificación original ALTA / MEDIA / BAJA | 7 / 3 / 2 |
| Clasificación simulada ALTA / MEDIA / BAJA | 1 / 11 / 0 |

Puerto Baquerizo Moreno pasó de la posición 10 a la 1 y entró al Top 5. Guayaquil pasó de la posición 5 a la 6 y salió del Top 5. El resumen identificó correctamente ambas localidades.

La interfaz del simulador también se comprobó con este escenario: las tarjetas de entradas, salidas y localidades con cambio, la distribución de clases y la tabla mostraron los valores correspondientes.

#### Caso 1. Umbral IPM alto = 6

**Parámetros enviados:**

| Parámetro | Valor |
|---|---:|
| Escenario | `BASE` |
| Corte de lluvia 1 | 10 mm |
| Corte de lluvia 2 | 30 mm |
| Corte de lluvia 3 | 60 mm |
| Umbral IPM medio | 3 |
| Umbral IPM alto | 6 |
| Puntos para alerta extrema | 4 |

**Respuesta de `summary` obtenida en la API:**

| Indicador | Resultado esperado | Resultado obtenido |
|---|---:|---:|
| ALTA simulada | 2 | 2 |
| MEDIA simulada | 8 | 8 |
| BAJA simulada | 2 | 2 |
| Entran al Top 5 | 0 | 0 |
| Salen del Top 5 | 0 | 0 |
| Localidades con cambio | 5 | 5 |

Distribución original: ALTA = 7, MEDIA = 3, BAJA = 2. Distribución simulada: ALTA = 2, MEDIA = 8, BAJA = 2.

**Resultado:** coincide con los valores de referencia de la validación.

#### Caso 2. Primer corte de lluvia = 5 mm

**Parámetros enviados:**

| Parámetro | Valor |
|---|---:|
| Escenario | `BASE` |
| Corte de lluvia 1 | 5 mm |
| Corte de lluvia 2 | 30 mm |
| Corte de lluvia 3 | 60 mm |
| Umbral IPM medio | 3 |
| Umbral IPM alto | 5 |
| Puntos para alerta extrema | 4 |

**Respuesta de `summary` obtenida en la API:**

| Indicador | Resultado esperado | Resultado obtenido |
|---|---:|---:|
| ALTA simulada | 8 | 8 |
| MEDIA simulada | 2 | 2 |
| BAJA simulada | 2 | 2 |
| Entran al Top 5 | 0 | 0 |
| Salen del Top 5 | 0 | 0 |
| Localidades con cambio | 3 | 3 |

Distribución original: ALTA = 7, MEDIA = 3, BAJA = 2. Distribución simulada: ALTA = 8, MEDIA = 2, BAJA = 2.

**Resultado:** coincide con los valores de referencia de la validación.

#### Validación de entrada

Se envió `alerta_extrema_puntos = 0`. La API rechazó la solicitud con una respuesta de validación que indica que el valor debe ser mayor o igual a 1. Esto confirma que el endpoint aplica validación de parámetros mediante el modelo Pydantic.

#### Persistencia de los datos

Las consultas de control ejecutadas sobre `fact_prioridad_lluvias` conservaron los valores originales del escenario `BASE`: 12 registros, 12 localidades únicas, 7 localidades `ALTA` e IPM promedio 4.33. La implementación de `/api/simulate` obtiene los registros mediante consulta y calcula los resultados simulados en memoria, sin persistirlos en PostgreSQL.

#### Evidencias del simulador

| Archivo | Tipo de evidencia | Contenido |
|---|---|---|
| `08_simulador_caso1_dashboard.png` | Consola SQL | Consulta equivalente del caso 1: ALTA = 2, MEDIA = 8, BAJA = 2. |
| `09_simulador_caso2_dashboard.png` | Interfaz | Tabla «Resultado de la simulación» del caso 2 (8 ALTA, 2 MEDIA, 2 BAJA), en la versión del dashboard anterior a las tarjetas de resumen. |
| `16_simulador_ipm_alta_6_validado.png` | Consola (API) | Respuesta `summary` de `/api/simulate` para el caso 1. |
| `17_simulador_corte_1_5_validado.png` | Consola (API) | Respuesta `summary` de `/api/simulate` para el caso 2. |

**Limitación de la evidencia:** las capturas 16 y 17 documentan la respuesta de la API. No se incluye una captura de la interfaz con las tarjetas de resumen actuales (entran y salen del Top 5, distribución original frente a simulada).

**Conclusión:** aprobada. Los dos casos de referencia coinciden con los conteos esperados, y la prueba adicional muestra que el ranking puede cambiar y que el resumen identifica correctamente las entradas y salidas del Top 5. El endpoint rechaza parámetros fuera de rango y no modifica los registros almacenados.

## 4. Matriz consolidada

| N.º | Prueba | Evidencia | Estado |
|---:|---|---|---|
| 1 | Servicios Docker | Tres servicios activos; PostgreSQL healthy; evidencia `01_docker_ps.png` | Aprobada |
| 2 | Conexión API–BD | `/api/health`: `status=ok`, base `etl_lluvias`; evidencia `02_health.png` | Aprobada |
| 3 | Integridad y granularidad | 12 filas y 12 localidades únicas por escenario; 0 duplicados | Aprobada |
| 4 | KPI de BASE | Cinco KPI del resumen y lluvia máxima de 33 mm contrastada con Análisis de lluvias | Aprobada |
| 5 | Consistencia del ranking | `ROW_NUMBER()`; 0 filas discrepantes | Aprobada |
| 6 | Resistencia a duplicados | BASE vs. DUPLICADO_HTML; 0 filas discrepantes | Aprobada |
| 7 | Comparación de escenarios | Agregados SQL y evidencia de deduplicación del notebook; no equivale a contraste independiente de todas las distribuciones | Parcial |
| 8 | Cambio de lluvia | Manta pasa a 75 mm, IPM 7 y posición 1; Durán pasa a posición 2 | Aprobada |
| 9 | Filtros con y sin coincidencias | Esmeraldas sin coincidencias; Guayas devuelve Durán y Guayaquil, coincidente con SQL | Aprobada |
| 10 | Simulador y persistencia | API: dos casos de referencia y una prueba adicional; validación Pydantic. Evidencias: 16 y 17 (API), 08 (SQL) y 09 (interfaz, versión previa) | Aprobada |

## 5. Conclusión general

Las pruebas ejecutadas comprobaron que la solución se levanta en Docker Compose, que el backend se conecta con PostgreSQL y que la tabla de hechos mantiene la granularidad esperada: 12 localidades únicas en cada escenario, sin duplicados. Los KPI del escenario `BASE` y los resultados del filtro por provincia `Guayas` coinciden entre PostgreSQL y el dashboard, considerando el redondeo visual.

El ranking almacenado coincide con el recálculo mediante `ROW_NUMBER()`. La variante `DUPLICADO_HTML` no presenta diferencias en IPM, clasificación ni posición respecto de `BASE`. El escenario `CAMBIO_LLUVIA` aumenta la precipitación de Manta a 75 mm, eleva su IPM de 6 a 7 y la ubica en la primera posición, intercambiando su posición con Durán.

El simulador actualizado devuelve conteos calculados desde las filas simuladas, identifica cambios en el Top 5 y valida los parámetros mediante Pydantic. Las pruebas realizadas en Docker confirmaron los resultados esperados en los dos casos de referencia y en una prueba adicional de cambio de ranking.

**Limitaciones de la evidencia:** no se incluye una captura independiente de la consulta `ROW_NUMBER()` (la comprobación se documenta con su resultado `(0 rows)`), ni de la interfaz del simulador con las tarjetas de resumen actuales. Las evidencias de Docker y `/api/health` corresponden a los archivos 01 y 02.

### Organización de evidencias

Las capturas se encuentran en `docs/evidencias/` y se describen en [evidencias/README.md](evidencias/README.md). Para listarlas desde PowerShell:

```powershell
Get-ChildItem .\docs\evidencias\*.png
```

> **Nota académica:** el IPM es un indicador de priorización desarrollado para este proyecto. No debe presentarse como una alerta oficial emitida por INAMHI.


## 6. Funcionalidades incorporadas tras la primera versión

- El endpoint `POST /api/simulate` recibe un modelo Pydantic `SimulationRequest`, limita los escenarios permitidos y valida rangos y orden de los umbrales.
- La respuesta de simulación calcula, desde las filas simuladas, la distribución ALTA/MEDIA/BAJA, las localidades que entran y salen del Top 5 y la cantidad de localidades con cambios en IPM, clase o posición. La interfaz muestra estos valores en lugar de conteos manuales.
- La sección de escenarios incorpora un gráfico comparativo de IPM entre BASE y CAMBIO_LLUVIA.
- El gráfico de barras horizontales del ranking permite seleccionar una localidad y abrir su detalle con el filtro aplicado. Los gráficos de lluvia, dispersión y comparación de escenarios incluyen la misma interacción; su prueba no se documenta aquí.
- El pie del dashboard muestra la `fecha_evaluacion` obtenida de PostgreSQL, y no la hora actual del navegador.
- Se retiraron las directivas `\restrict` y `\unrestrict` de los scripts SQL para que puedan ejecutarse con clientes PostgreSQL habituales.

**Estado de prueba:** los cambios se reconstruyeron y probaron en el entorno Docker del equipo. El simulador se validó mediante pruebas de API (sección 3.10). El drill-down se comprobó en el gráfico de barras horizontales del ranking.
