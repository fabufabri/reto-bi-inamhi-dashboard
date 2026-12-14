# Ampliación INAMHI BI para actividad integradora

## Arquitectura

1. **Captura web:** `scraping/worker.py` usa Playwright Chromium para abrir páginas públicas de INAMHI, esperar contenido, desplazarse y guardar HTML con título, fecha y SHA-256. No automatiza autenticación, CAPTCHA ni acceso restringido.
2. **Histórico meteorológico:** el mismo worker consulta Open-Meteo Archive API por hora y localidad. La respuesta se carga en PostgreSQL con clave natural `(location_id, observed_at, source)` y `ON CONFLICT DO UPDATE`; por tanto, repetir la extracción actualiza y no duplica.
3. **Calidad:** `database/validaciones_historico.sql` calcula volumen, granularidad, duplicados, rangos, últimas ejecuciones y captura web.
4. **Aprendizaje automático:** `ml/train.py` construye ventanas temporales, define como objetivo la precipitación acumulada en las 24 horas posteriores, separa cronológicamente 80/20, entrena Random Forest y compara con baseline de persistencia. Se niega a entrenar si no existen 1.000 ventanas válidas.
5. **Servicio:** FastAPI incorpora `/api/data-quality`, `/api/model/metrics` y `/api/predict`. El modelo se monta como artefacto de solo lectura.
6. **Aplicación existente:** se conservan dashboard, escenarios IPM, filtros, simulador y comparaciones originales. Los escenarios experimentales no se mezclan con el histórico horario para entrenar.

## Granularidad y deduplicación

Una fila de `weather_observations` representa una observación horaria para una localidad, instante y fuente. La clave primaria compuesta impide duplicados de esa combinación. Una nueva ejecución puede actualizar atributos de la misma observación sin incrementar la cantidad de claves únicas.

## Variable objetivo y evaluación

`target_rain_next_24h` es la suma de precipitación de las 24 horas posteriores al instante de cada fila. Las características usan únicamente observaciones disponibles hasta el instante evaluado (lluvia acumulada 6/24h, medias meteorológicas 24h, hora, mes y código de localidad). La partición temporal evita entrenar con fechas posteriores a las del conjunto de prueba. Métricas: MAE, RMSE y R², comparadas con baseline de persistencia.

## Limitaciones

- Open-Meteo Archive proporciona datos históricos modelados/reanalizados; no equivale necesariamente a observaciones instrumentales de estaciones INAMHI.
- La captura Playwright demuestra navegación y renderizado de una página pública de INAMHI, pero el contenido visible puede no contener una tabla estructurada y la página puede cambiar. El worker archiva la respuesta para auditoría; no inventa registros meteorológicos a partir del HTML.
- El modelo es una herramienta académica experimental, no un pronóstico oficial ni una alerta de inundación.
- El entrenamiento solo puede declararse exitoso después de ejecutar la descarga, revisar cobertura y validar métricas reales.

## Matriz de trazabilidad

| Requisito | Implementación/evidencia | Validación requerida |
|---|---|---|
| Fuente web con navegador | `scraping/worker.py`, Playwright, scroll y HTML archivado | Verificar páginas capturadas y hashes en `source_pages` |
| Registros históricos >= 1.000 | `weather_observations` desde Open-Meteo Archive | `COUNT(*)` en `validaciones_historico.sql` |
| Limpieza/deduplicación | clave primaria + upsert | Ejecutar worker dos veces y comparar claves únicas |
| Registro de ejecuciones | `scraping_runs` | Consultar últimas dos ejecuciones |
| Dashboard y API | React existente + `/api/data-quality` | Verificar endpoint y dashboard |
| Modelo independiente | `ml/train.py` | Revisar `metrics.json`, artefacto y baseline |
| Evaluación | MAE/RMSE/R² + baseline | Comprobar que el test es posterior al train |
| Modelo en backend | `/api/predict` y `/api/model/metrics` | Probar con modelo montado |
| Reproducibilidad | Docker Compose y README | Ejecutar instrucciones en entorno limpio |

## Pendiente de evidencia real

La entrega no debe afirmar que hay 1.000 registros, que dos ejecuciones fueron satisfactorias ni que el modelo tiene una métrica determinada hasta ejecutar los comandos y conservar sus salidas. El código incorpora las comprobaciones para demostrarlo sin fabricar resultados.
