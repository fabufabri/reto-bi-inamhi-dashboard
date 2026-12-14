-- Volumen y granularidad real (no sumar escenarios del dashboard).
SELECT COUNT(*) AS observaciones,
       COUNT(DISTINCT (location_id, observed_at, source)) AS claves_unicas,
       COUNT(DISTINCT location_id) AS localidades,
       MIN(observed_at) AS desde, MAX(observed_at) AS hasta,
       MAX(retrieved_at) AS ultima_actualizacion
FROM weather_observations;

-- Duplicados según la clave natural.
SELECT location_id, observed_at, source, COUNT(*)
FROM weather_observations
GROUP BY location_id, observed_at, source HAVING COUNT(*) > 1;

-- Valores fuera de rango.
SELECT COUNT(*) FILTER (WHERE precipitation_mm < 0) AS lluvia_negativa,
       COUNT(*) FILTER (WHERE humidity_pct NOT BETWEEN 0 AND 100) AS humedad_fuera_rango,
       COUNT(*) FILTER (WHERE temperature_c NOT BETWEEN -90 AND 65) AS temperatura_sospechosa
FROM weather_observations;

-- Dos últimas ejecuciones y su efecto de actualización.
SELECT run_id, started_at, finished_at, status, observations_received,
       observations_upserted, pages_captured, message
FROM scraping_runs ORDER BY run_id DESC LIMIT 2;

-- Páginas web capturadas, hash y estado.
SELECT url, captured_at, http_title, content_sha256, status, message
FROM source_pages ORDER BY captured_at DESC;
