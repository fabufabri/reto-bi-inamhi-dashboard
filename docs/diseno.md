# Diseño analítico y arquitectura

## Audiencia y decisión
- **Audiencia:** analista o equipo de monitoreo que consulta la priorización de localidades.
- **Decisión:** ordenar y revisar localidades para monitoreo preventivo de lluvia en las próximas 24 horas.
- **Alcance:** táctico/operativo.
- **Frecuencia:** cada vez que se actualicen los insumos ETL; esta aplicación consulta la última carga disponible en PostgreSQL.

## Preguntas de negocio
1. ¿Qué localidades presentan el IPM más alto en el escenario seleccionado?
2. ¿Cómo cambia el ranking cuando se modifica el dato de precipitación?
3. ¿La duplicación de una tarjeta HTML altera la decisión después de deduplicar?
4. ¿Cómo cambia la clasificación al ajustar los parámetros de la regla?

## Gráficos
- Barras ordenadas: compara IPM por localidad y apoya el ranking.
- Dona: muestra la composición BAJA/MEDIA/ALTA.
- Dispersión lluvia vs. IPM: permite inspeccionar la relación entre las variables que componen la regla.
- Barras por provincia: agrega el análisis a un nivel geográfico superior.

No se usa una línea temporal porque los escenarios son variantes independientes y no períodos cronológicos.

## OLAP
- **Slice:** seleccionar un escenario.
- **Dice:** combinar provincia, clasificación y localidad.
- **Drill-down:** pasar del resumen de provincia/clase al registro individual de localidad.
- **Roll-up:** resumir localidades por provincia y clasificación.

## Arquitectura
React + Recharts (presentación) → FastAPI (API y reglas analíticas) → SQLAlchemy/psycopg → PostgreSQL (`fact_prioridad_lluvias`). El navegador nunca recibe credenciales de la base.
