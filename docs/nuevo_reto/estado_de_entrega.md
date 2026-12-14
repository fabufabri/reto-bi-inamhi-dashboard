# Estado de entrega y evidencias pendientes

## Código incorporado

- Worker Playwright + descarga histórica Open-Meteo Archive.
- Tablas de observaciones, capturas de páginas y ejecuciones.
- Upsert idempotente y clave primaria natural.
- Consultas SQL para volumen, calidad, duplicados y ejecuciones.
- Preparación supervisada, regresión Random Forest y baseline de persistencia.
- Métricas MAE/RMSE/R², partición temporal y artefacto serializado.
- Endpoints FastAPI para calidad, métricas y predicción.
- Docker Compose con perfil opcional de scraping.

## No afirmar hasta ejecutar

- Total de observaciones válidas >= 1.000.
- Dos ejecuciones reales satisfactorias sin crecimiento de claves duplicadas.
- Página dinámica de INAMHI confirmada por el docente como fuente válida.
- Métricas finales del modelo y superioridad frente al baseline.
- Integración visual del nuevo modelo en el dashboard y evidencia de ejecución completa.

## Comandos mínimos de aceptación

1. Ejecutar worker dos veces con el mismo rango.
2. Consultar `database/validaciones_historico.sql`.
3. Confirmar que `COUNT(*) = COUNT(DISTINCT (location_id, observed_at, source))`.
4. Confirmar al menos 1.000 observaciones y al menos 1.000 ventanas supervisadas.
5. Ejecutar `python ml/train.py` y conservar la salida real y `data/modelos/metrics.json`.
6. Verificar `/api/data-quality`, `/api/model/metrics` y `/api/predict`.
7. Grabar video mostrando el flujo completo, no solo capturas estáticas.
