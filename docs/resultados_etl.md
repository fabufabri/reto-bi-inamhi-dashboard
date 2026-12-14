# Resultados de ejecución del ETL

Se ejecutó el notebook `Proyecto_ETL_INAMHI.ipynb` con `FORZAR_DESCARGA=False` y las copias locales incluidas en el proyecto. La ejecución completa finalizó correctamente y las aserciones de los dos escenarios de prueba pasaron. Esta ejecución del notebook se realizó sin `DATABASE_URL`, por lo que sus resultados validan la lógica ETL en memoria. Posteriormente, la integración de los datos con PostgreSQL y la API se comprobó en el entorno Docker independiente mediante consultas, pruebas de endpoints y revisión del dashboard.

## Controles de extracción e integración

| Control | Resultado |
|---|---:|
| Páginas INAMHI | 3 |
| Enlaces extraídos | 176 |
| Enlaces duplicados eliminados | 20 |
| Enlaces únicos | 156 |
| Tarjetas de alerta capturadas | 7 |
| Alertas duplicadas eliminadas en BASE | 4 |
| Alertas únicas | 3 |
| Filas horarias Open-Meteo | 576 |
| Duplicados horarios | 0 |
| Localidades del catálogo | 12 |
| Localidades integradas | 12 |
| Localidades excluidas por insuficiencia horaria | 0 |

## Resultado BASE

| Clasificación | Localidades |
|---|---:|
| ALTA | 7 |
| MEDIA | 3 |
| BAJA | 2 |

| Posición | Localidad | Lluvia 24 h (mm) | Puntos alerta | IPM |
|---:|---|---:|---:|---:|
| 1 | Durán | 33,0 | 4 | 6 |
| 2 | Manta | 32,3 | 4 | 6 |
| 3 | Cuenca | 23,2 | 4 | 5 |
| 4 | Santo Domingo | 20,3 | 4 | 5 |
| 5 | Guayaquil | 17,1 | 4 | 5 |

## Pruebas de escenarios

- **CAMBIO_LLUVIA:** Manta pasa de 32,3 a 75,0 mm; IPM 6→7; posición 2→1. Aserciones superadas.
- **DUPLICADO_HTML:** tarjetas duplicadas 4→5; alertas únicas 3→3; IPM, clasificación y posición idénticos a BASE. Aserciones superadas.
- **Sensibilidad de corte_2 30→40 mm:** 2 de 12 localidades cambian IPM, clase o posición; el Top 5 no cambia.
- **Sensibilidad de ipm_alta 5→6:** la cantidad clasificada ALTA baja de 7 a 2.

## Validación posterior de la integración

Después de la ejecución del notebook se comprobó la integración de los datos con PostgreSQL y la aplicación desplegada en Docker.

| Control | Resultado de validación |
|---|---|
| Servicios Docker | `bi_db`, `bi_backend` y `bi_frontend` activos; PostgreSQL healthy |
| API | `/api/health` respondió `status=ok` y base `etl_lluvias` |
| Integridad | 12 registros y 12 localidades únicas por escenario; sin duplicados |
| Dashboard BASE | KPI y ranking contrastados con PostgreSQL |
| Filtro provincial | Guayas devuelve Durán y Guayaquil, coincidente con la consulta SQL |
| Escenarios | Comparación de BASE, CAMBIO_LLUVIA y DUPLICADO_HTML comprobada en PostgreSQL |
| Simulador | Casos de referencia y prueba adicional validados mediante API e interfaz |

**Aclaración metodológica:** estas comprobaciones corresponden a etapas diferenciadas. La ejecución del notebook documenta la transformación ETL en memoria; las pruebas posteriores verifican los datos almacenados y su consumo por la API y el dashboard. No se afirma que la ejecución del notebook descrita anteriormente haya cargado directamente los datos en PostgreSQL.

**Evidencias:** consultar `docs/validaciones.md` y el índice de capturas en `docs/evidencias/README.md`.