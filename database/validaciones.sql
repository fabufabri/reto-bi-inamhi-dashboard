-- Ejecutar en la base etl_lluvias después de correr todas las celdas del notebook ETL.
-- 1. Integridad y granularidad: una fila por localidad y escenario.
SELECT escenario_id, COUNT(*) AS filas,
       COUNT(DISTINCT localidad_id) AS localidades_unicas,
       COUNT(*) - COUNT(DISTINCT localidad_id) AS duplicados_granularidad
FROM fact_prioridad_lluvias
GROUP BY escenario_id ORDER BY escenario_id;

-- 2. Cinco KPI para el escenario BASE.
SELECT COUNT(*) AS localidades_evaluadas,
       COUNT(*) FILTER (WHERE clasificacion = 'ALTA') AS prioridad_alta,
       COUNT(*) FILTER (WHERE clasificacion IN ('ALTA','MEDIA')) AS prioridad_media_alta,
       ROUND(AVG(lluvia_24h_mm)::numeric, 2) AS lluvia_promedio_mm,
       ROUND(AVG(ipm)::numeric, 2) AS ipm_promedio,
       MAX(lluvia_24h_mm) AS lluvia_maxima_mm
FROM fact_prioridad_lluvias WHERE escenario_id = 'BASE';

-- 3. Consistencia del ranking almacenado con el orden definido en el ETL.
WITH orden AS (
 SELECT escenario_id, localidad_id, posicion,
        ROW_NUMBER() OVER (PARTITION BY escenario_id
          ORDER BY ipm DESC, lluvia_24h_mm DESC, localidad_id ASC) AS posicion_calculada
 FROM fact_prioridad_lluvias
)
SELECT *, (posicion = posicion_calculada) AS posicion_correcta
FROM orden WHERE posicion <> posicion_calculada;

-- 4. La variante DUPLICADO_HTML debe conservar IPM, clase y posición de BASE.
SELECT b.localidad, b.ipm AS ipm_base, d.ipm AS ipm_duplicado,
       b.clasificacion AS clase_base, d.clasificacion AS clase_duplicado,
       b.posicion AS posicion_base, d.posicion AS posicion_duplicado
FROM fact_prioridad_lluvias b
JOIN fact_prioridad_lluvias d USING (localidad_id)
WHERE b.escenario_id='BASE' AND d.escenario_id='DUPLICADO_HTML'
  AND (b.ipm,b.clasificacion,b.posicion) IS DISTINCT FROM
      (d.ipm,d.clasificacion,d.posicion);

-- 5. Diferencias del escenario de lluvia frente a BASE.
SELECT b.localidad, b.lluvia_24h_mm AS lluvia_base,
       c.lluvia_24h_mm AS lluvia_cambio, b.ipm AS ipm_base,
       c.ipm AS ipm_cambio, b.posicion AS posicion_base,
       c.posicion AS posicion_cambio
FROM fact_prioridad_lluvias b
JOIN fact_prioridad_lluvias c USING (localidad_id)
WHERE b.escenario_id='BASE' AND c.escenario_id='CAMBIO_LLUVIA'
  AND (b.lluvia_24h_mm,b.ipm,b.posicion) IS DISTINCT FROM
      (c.lluvia_24h_mm,c.ipm,c.posicion)
ORDER BY c.posicion;
