# INAMHI BI – Reto del ETL al dashboard decisional

Aplicación web de inteligencia de negocios que transforma los datos integrados de **INAMHI (HTML)** y **Open-Meteo (JSON)** en indicadores, visualizaciones, comparación de escenarios y simulaciones para apoyar la priorización académica de localidades de Ecuador ante lluvias previstas para las próximas 24 horas.

> **Alcance y advertencia:** el Índice de Prioridad de Monitoreo (IPM) es una regla académica y experimental. No constituye una alerta oficial, no predice inundaciones y no reemplaza los avisos de INAMHI ni las indicaciones de las autoridades.

---

## 1. Problema de negocio

La información meteorológica procedente de distintas fuentes requiere integración y análisis para facilitar su interpretación. Este proyecto integra información de INAMHI y Open-Meteo mediante un proceso ETL y la presenta en una aplicación web para explorar localidades, comparar escenarios y evaluar cómo cambian las prioridades cuando se modifican los parámetros de decisión.

**Audiencia:** usuarios académicos y analistas que necesitan explorar los resultados del proceso ETL.

**Objetivo:** identificar localidades con mayor prioridad relativa de monitoreo según la regla IPM definida para el proyecto.

**Pregunta de negocio:**

¿Qué localidades de Ecuador debemos priorizar para monitoreo de lluvias en las próximas 24 horas?

## 2. Tecnologías

- **ETL:** Python y Jupyter Notebook.
- **Fuentes:** páginas HTML de INAMHI y respuestas JSON de Open-Meteo.
- **Frontend:** React, Vite, Recharts y Lucide.
- **Backend:** Python, FastAPI, SQLAlchemy y psycopg.
- **Base de datos:** PostgreSQL 16.
- **Contenedores:** Docker y Docker Compose.
- **Control de versiones:** Git y GitHub.

### Justificación del stack tecnológico

- **Conectividad:** FastAPI se integra con PostgreSQL mediante SQLAlchemy y psycopg. Las credenciales de conexión permanecen en el backend y no se exponen al navegador.
- **Facilidad de desarrollo:** Python se reutiliza en el ETL y el backend; FastAPI genera documentación interactiva en `/docs`; Vite facilita el desarrollo y la recarga del frontend.
- **Personalización:** React y Recharts permiten construir filtros, gráficos, tablas comparativas y un simulador de decisiones ajustados a la pregunta de negocio, sin depender de una plataforma BI cerrada.
- **Mantenibilidad:** la solución separa frontend, API y persistencia. El dashboard consume una API y el análisis se organiza alrededor de la tabla `fact_prioridad_lluvias`, con una fila por localidad y escenario.
- **Despliegue:** Docker Compose permite levantar los servicios con un comando y mantener una configuración reproducible para los modos independiente e integrado.

## 3. Arquitectura

```text
INAMHI (HTML) ─┐
               ├─> ETL Python / Jupyter ─> PostgreSQL
Open-Meteo ────┘                              │
                                             ▼
React + Recharts <── HTTP / API ── FastAPI + SQLAlchemy
```

La tabla analítica utilizada por el dashboard es `fact_prioridad_lluvias`. Su granularidad es una fila por localidad y escenario.

La aplicación está dividida en tres componentes:

1. **Frontend:** permite visualizar indicadores, gráficos, filtros, escenarios y simulaciones.
2. **Backend:** procesa las solicitudes, consulta PostgreSQL y entrega los resultados mediante una API.
3. **Base de datos:** almacena los resultados analíticos del proceso ETL y los escenarios.

## 4. Estructura del repositorio

```text
proyecto_etl_dashboard/
├── app/
│   ├── backend/
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── frontend/
│       ├── src/
│       ├── package.json
│       ├── nginx.conf
│       └── Dockerfile
├── data/
│   ├── originales/
│   ├── escenarios/
│   └── salidas/
├── database/
│   ├── schema.sql
│   ├── datos.sql
│   └── validaciones.sql
├── docs/
│   ├── diseno.md
│   ├── escenarios.md
│   ├── hallazgos.md
│   ├── indicadores.md
│   ├── resultados_etl.md
│   ├── validaciones.md
│   ├── wireframe.svg
│   └── evidencias/
│       ├── README.md
│       ├── 01_docker_ps.png
│       ├── 02_health.png
│       ├── 03_integridad_granularidad.png
│       ├── 04_kpi_dashboard_base.png
│       ├── 05_filtro_guayas_dashboard.png
│       ├── 06_filtro_guayas_dashboard_detalle.png
│       ├── 07_filtro_guayas_sql.png
│       ├── 08_simulador_caso1_dashboard.png
│       ├── 09_simulador_caso2_dashboard.png
│       ├── 10_lluvia_maxima_analisis.png
│       ├── 11_comparacion_escenarios_sql.png
│       ├── 12_ranking_localidades_sql.png
│       ├── 13_comparacion_duplicados_sql.png
│       ├── 14_validacion_deduplicacion_etl.png
│       ├── 15_comparacion_resultados_base_duplicado.png
│       ├── 16_simulador_ipm_alta_6_validado.png
│       └── 17_simulador_corte_1_5_validado.png
├── screenshots/
│   ├── dashboard.png
│   ├── analisis.png
│   ├── escenarios.png
│   └── simulador.png
├── Proyecto_ETL_INAMHI.ipynb
├── docker-compose.yml
├── docker-compose.standalone.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── .gitignore
```

## 5. Escenarios

El proceso contempla tres escenarios independientes:

| Escenario | Descripción |
|---|---|
| `BASE` | Datos originales integrados de INAMHI y Open-Meteo. |
| `CAMBIO_LLUVIA` | Variante experimental que modifica un dato horario de precipitación para evaluar el efecto en la priorización. |
| `DUPLICADO_HTML` | Variante que incorpora un duplicado HTML para comprobar que la limpieza evita alterar los resultados. |

En la ejecución documentada en este proyecto se almacenaron 12 localidades por escenario (36 filas en total). Los escenarios no representan períodos temporales ni deben sumarse como una única población.

### Resultados de validación

| Escenario | Registros | IPM máximo |
|---|---:|---:|
| BASE | 12 | 6 |
| CAMBIO_LLUVIA | 12 | 7 |
| DUPLICADO_HTML | 12 | 6 |
| **Total** | **36** | |

El notebook documenta la ejecución del ETL y sus pruebas de escenarios en memoria. Posteriormente, la carga de datos en PostgreSQL y el funcionamiento de la API se comprobaron mediante consultas SQL y endpoints de validación. Los resultados y el alcance de cada comprobación se detallan en [docs/resultados_etl.md](docs/resultados_etl.md) y [docs/validaciones.md](docs/validaciones.md).

Consulta [docs/escenarios.md](docs/escenarios.md) para los detalles y limitaciones.

## 6. Funcionalidades del dashboard

- Cinco indicadores clave (KPI) y ranking de localidades.
- Gráficos de comparación, composición por clasificación, relación lluvia/IPM y resumen provincial.
- Selector de escenario.
- Filtros por provincia, clasificación y localidad.
- Comparación de `BASE`, `CAMBIO_LLUVIA` y `DUPLICADO_HTML`.
- Simulador de parámetros de lluvia, umbrales IPM y puntuación de alerta extrema.
- Tabla de detalle y sección de hallazgos y acciones.
- API para consultar salud, escenarios, filtros, dashboard, comparación, simulación y validación.

La simulación se realiza en memoria y no modifica permanentemente los registros almacenados en PostgreSQL.

## 7. Requisitos previos

Para ejecutar el proyecto se necesita:

- Windows, Linux o macOS.
- Docker Desktop o Docker Engine.
- Docker Compose.
- Git para clonar el repositorio.

No es necesario instalar manualmente Python, Node.js o PostgreSQL para ejecutar la versión independiente, ya que los servicios se ejecutan mediante contenedores Docker.

## 8. Configuración y ejecución con Docker

El proyecto ofrece dos formas de ejecución:

- **Modo independiente:** recomendado para clonar y ejecutar el repositorio sin depender del proyecto ETL original.
- **Modo de integración:** utiliza la infraestructura ETL existente y su base de datos PostgreSQL.

### 8.1 Modo independiente (recomendado)

Este modo crea automáticamente los tres servicios necesarios:

- PostgreSQL 16.
- Backend FastAPI.
- Frontend React servido mediante Nginx.

También inicializa la base de datos con los scripts SQL incluidos en el repositorio.

#### Paso 1. Clonar el repositorio

```powershell
git clone https://github.com/fabufabri/reto-bi-inamhi.git
cd reto-bi-inamhi
```

#### Paso 2. Iniciar los servicios

Desde la carpeta raíz del proyecto, ejecutar:

```powershell
docker compose -f docker-compose.standalone.yml up --build -d
```

Docker construirá las imágenes, creará la red interna, inicializará PostgreSQL y levantará el frontend y backend.

#### Paso 3. Verificar los contenedores

```powershell
docker compose -f docker-compose.standalone.yml ps
```

Los tres servicios deben aparecer activos. El servicio de PostgreSQL debe alcanzar el estado `healthy`.

#### Paso 4. Acceder a la aplicación

| Servicio | Dirección |
|---|---|
| Dashboard BI | http://localhost:8082 |
| API FastAPI | http://localhost:8002 |
| Documentación de la API | http://localhost:8002/docs |
| Verificación de conexión | http://localhost:8002/api/health |
| PostgreSQL (puerto publicado en el host) | localhost:5434 |

#### Paso 5. Verificar los escenarios

Ejecutar la siguiente consulta:

```powershell
docker compose -f docker-compose.standalone.yml exec bi_db psql -U etl_user -d etl_lluvias -c "SELECT escenario_id, COUNT(*) AS total_registros, MAX(ipm) AS ipm_maximo FROM fact_prioridad_lluvias GROUP BY escenario_id ORDER BY escenario_id;"
```

El resultado esperado es:

| Escenario | Registros | IPM máximo |
|---|---:|---:|
| BASE | 12 | 6 |
| CAMBIO_LLUVIA | 12 | 7 |
| DUPLICADO_HTML | 12 | 6 |

También se puede verificar el estado de la API:

```powershell
Invoke-RestMethod http://localhost:8002/api/health
```

#### Detener el proyecto independiente

```powershell
docker compose -f docker-compose.standalone.yml down
```

Este comando detiene y elimina los contenedores, pero conserva los datos almacenados en el volumen de PostgreSQL.

**Importante:** no utilizar `-v` al detener los servicios si se desea conservar la base de datos. El comando `docker compose down -v` elimina también el volumen y sus datos.

### 8.2 Modo de integración con el ETL original

El archivo `docker-compose.yml` está configurado para integrarse con la infraestructura ETL existente.

Utiliza:

- La red Docker externa `proyecto_etl_default`.
- El contenedor PostgreSQL `etl_lluvias_db`.
- La base de datos `etl_lluvias`.

Por tanto, esta configuración requiere que el proyecto ETL original esté levantado previamente y que la red y el contenedor PostgreSQL estén disponibles.

En el modo de integración, el PostgreSQL del proyecto ETL está publicado en el host en el puerto `5433`. El backend BI no se conecta a `localhost:5433` desde el contenedor: utiliza el nombre del contenedor PostgreSQL (`etl_lluvias_db`) y el puerto interno `5432` a través de la red Docker compartida.

En el modo independiente, el propio servicio PostgreSQL del archivo `docker-compose.standalone.yml` publica el puerto interno `5432` en el host como `5434` (`5434:5432`). Por eso los puertos host son distintos: `5433` corresponde al PostgreSQL del entorno ETL integrado y `5434` al PostgreSQL independiente.

#### Configurar credenciales

Crear un archivo `.env` en la raíz a partir de `.env.example` y configurar `POSTGRES_PASSWORD` con la contraseña correspondiente al contenedor PostgreSQL existente.

No publicar el archivo `.env`. Se encuentra excluido mediante `.gitignore`.

#### Levantar el dashboard integrado

```powershell
docker compose -p inamhi_bi up --build -d
```

Comprobar los contenedores:

```powershell
docker ps
```

Servicios del dashboard:

| Servicio | URL local |
|---|---|
| Frontend INAMHI BI | http://localhost:8081 |
| Documentación de FastAPI | http://localhost:8001/docs |
| Health check | http://localhost:8001/api/health |

La API se conecta al contenedor PostgreSQL mediante la red Docker compartida. No se crea un segundo contenedor de base de datos con esta configuración.

#### Detener solamente el dashboard integrado

```powershell
docker compose -p inamhi_bi down
```

Este comando corresponde al proyecto Compose `inamhi_bi`. No ejecutar `docker compose down` desde la carpeta del ETL si se desea conservar sus servicios activos.

## 9. Inicialización o restauración de PostgreSQL

Los scripts incluidos permiten reconstruir la tabla analítica en una base PostgreSQL compatible.

- `database/schema.sql`: contiene la definición de la estructura.
- `database/datos.sql`: contiene los registros exportados para los escenarios.
- `database/validaciones.sql`: incluye consultas de comprobación.

### Inicialización automática

En el modo independiente, los archivos `schema.sql` y `datos.sql` se ejecutan automáticamente al crear por primera vez el volumen de PostgreSQL.

Si el volumen ya existe, PostgreSQL no vuelve a ejecutar automáticamente los scripts de inicialización.

### Inicialización manual

En el entorno de integración con el ETL, el puerto publicado en el host es `5433`. En el modo independiente, el puerto publicado en el host es `5434`. Utiliza el puerto que corresponda al entorno que se está ejecutando.

Ejemplo para el modo de integración:

```bash
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/schema.sql
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/datos.sql
psql -h localhost -p 5433 -U etl_user -d etl_lluvias -f database/validaciones.sql
```

Ejemplo para el modo independiente, si se ejecutan los comandos desde el host:

```bash
psql -h localhost -p 5434 -U etl_user -d etl_lluvias -f database/schema.sql
psql -h localhost -p 5434 -U etl_user -d etl_lluvias -f database/datos.sql
psql -h localhost -p 5434 -U etl_user -d etl_lluvias -f database/validaciones.sql
```

Los comandos presuponen que PostgreSQL ya está creado, accesible y que el usuario tiene permisos. En el modo independiente, los scripts se ejecutan automáticamente al inicializar por primera vez el volumen; no es necesario volver a ejecutarlos si la base ya fue inicializada.

### Regenerar los resultados desde el ETL

Para regenerar los resultados desde el proceso ETL, abre `Proyecto_ETL_INAMHI.ipynb` en Jupyter y ejecuta las celdas en orden.

**Atención:** el notebook recrea la tabla `fact_prioridad_lluvias`; no lo ejecutes durante una demostración o consulta que dependa de esa tabla.

## 10. API

La aplicación dispone de los siguientes endpoints:

| Método | Ruta | Función |
|---|---|---|
| GET | `/api/health` | Verifica conectividad con PostgreSQL. |
| GET | `/api/scenarios` | Lista los escenarios cargados. |
| GET | `/api/filters` | Devuelve valores disponibles para filtros. |
| GET | `/api/dashboard` | Devuelve KPI, ranking y agregaciones. |
| GET | `/api/compare` | Compara los escenarios. |
| POST | `/api/simulate` | Ejecuta una simulación en memoria. |
| GET | `/api/validation` | Devuelve un resumen de control por escenario. |

Documentación interactiva:

- Modo independiente: http://localhost:8002/docs
- Modo de integración: http://localhost:8001/docs

## 11. Evidencias de la aplicación

### Resumen ejecutivo

![Dashboard principal](screenshots/dashboard.png)

### Análisis y filtros

![Análisis](screenshots/analisis.png)

### Comparación de escenarios

![Escenarios](screenshots/escenarios.png)

### Simulador de decisiones

![Simulador](screenshots/simulador.png)

### Wireframe de la solución

El siguiente wireframe presenta la organización conceptual de la interfaz antes de su implementación:

![Wireframe del dashboard](docs/wireframe.svg)

## Mejoras funcionales incorporadas

- Simulador con validación Pydantic en la API y resumen calculado automáticamente: distribución por clasificación, localidades que entran/salen del Top 5 y localidades con cambios en IPM, clase o posición.
- Comparación visual de IPM entre BASE y CAMBIO_LLUVIA.
- Drill-down desde el gráfico de barras horizontales del ranking hacia el detalle de la localidad seleccionada (probado). Los gráficos de lluvia, dispersión y comparación de escenarios incluyen la misma interacción, sin prueba documentada.
- Fecha de evaluación leída desde PostgreSQL (`fecha_evaluacion`), diferenciada de la hora de consulta.
- Scripts SQL sin directivas de restricción propias de dumps de `pg_dump`.

Las mejoras funcionales fueron reconstruidas y probadas en el entorno Docker. Se validaron los resultados del simulador mediante pruebas de API e interfaz, así como el acceso al detalle de localidades desde el gráfico de barras horizontales.

## 12. Validaciones y evidencias

- [Diseño, audiencia y arquitectura](docs/diseno.md)
- [Diccionario de indicadores KPI](docs/indicadores.md)
- [Definición y comparación de escenarios](docs/escenarios.md)
- [Resultados del proceso ETL](docs/resultados_etl.md)
- [Validaciones y resultados](docs/validaciones.md)
- [Consultas SQL de validación](database/validaciones.sql)
- [Carpeta de evidencias](docs/evidencias/)
- [Hallazgos y recomendaciones](docs/hallazgos.md)
- [Wireframe](docs/wireframe.svg)

## 13. Repositorio de GitHub

Código fuente y documentación:

https://github.com/fabufabri/reto-bi-inamhi

El repositorio es público y contiene el código de la aplicación, scripts SQL, archivos de configuración, documentación y evidencias del proyecto.

## 14. Video demostrativo

https://drive.google.com/file/d/1EV_0aaW5PS7hPcbDvoJnkh5bKfj3Fcwx/view?usp=sharing

El video muestra el funcionamiento del dashboard, los filtros, la comparación de escenarios, el simulador y los principales resultados analíticos.

## 15. Limitaciones

- Los resultados dependen de los datos de entrada guardados por el proceso ETL.
- Los escenarios son experimentos independientes y no series temporales.
- La modificación de precipitación en `CAMBIO_LLUVIA` es intencional y no representa un pronóstico real.
- El IPM es una regla didáctica definida para este trabajo y no un instrumento oficial de gestión de riesgos.
- Las recomendaciones deben interpretarse dentro del alcance y la calidad de las fuentes utilizadas.

---

**INAMHI BI – Reto del ETL al dashboard decisional**

**DATO → SEÑAL → EXPLICACIÓN → ACCIÓN**

Un dashboard no es una colección de gráficos. Es una herramienta para comprender la información y tomar mejores decisiones.

---

# Ampliación para la actividad integradora: histórico, scraping y ML

Se añadió un flujo separado que conserva la solución ETL/dashboard original y evita mezclar los escenarios académicos (`BASE`, `CAMBIO_LLUVIA`, `DUPLICADO_HTML`) con observaciones meteorológicas históricas.

## 1. Worker de extracción

El worker utiliza Playwright para navegar páginas públicas de INAMHI, esperar su renderizado, realizar desplazamiento progresivo y guardar el HTML con su hash SHA-256. Además consulta el histórico horario de Open-Meteo Archive para las 12 localidades configuradas en `scraping/locations.json`.

> La captura de INAMHI es evidencia de navegación/captura web; el histórico cuantitativo procede de Open-Meteo Archive. No se debe describir el histórico de Open-Meteo como observación instrumental de INAMHI.

Levantar PostgreSQL:

```powershell
docker compose -f docker-compose.standalone.yml up -d bi_db bi_backend bi_frontend
```

Ejecutar la extracción (ajusta el rango según la disponibilidad de la API):

```powershell
docker compose -f docker-compose.standalone.yml --profile tools run --rm scraper --start 2023-01-01 --end 2025-12-31
```

Repite exactamente el comando para comprobar idempotencia. Las observaciones se identifican por localidad, fecha-hora y fuente; `ON CONFLICT DO UPDATE` actualiza la fila existente. Consulta:

```powershell
docker compose -f docker-compose.standalone.yml exec bi_db psql -U etl_user -d etl_lluvias -f /dev/null
```

Para ejecutar las validaciones, abre una sesión SQL en `localhost:5434` y ejecuta `database/validaciones_historico.sql`. El endpoint `http://localhost:8002/api/data-quality` expone volumen, cobertura temporal y última actualización.

## 2. Entrenamiento del modelo

Desde una terminal con Python 3.11/3.12, instala las dependencias y configura `DATABASE_URL` para conectar al puerto publicado de PostgreSQL:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r scraping/requirements.txt
pip install -r ml/requirements.txt
$env:DATABASE_URL="postgresql+psycopg://etl_user:etl_password_local@localhost:5434/etl_lluvias"
python ml/train.py
```

El proceso construye un objetivo real a partir de las 24 horas posteriores, aplica partición temporal 80/20, entrena Random Forest y compara MAE/RMSE con un baseline de persistencia. Si hay menos de 1.000 ventanas válidas, el entrenamiento se detiene e informa el volumen disponible. No se generan métricas ficticias.

Los artefactos quedan en `data/modelos/`. Reinicia el backend para que monte los artefactos disponibles:

```powershell
docker compose -f docker-compose.standalone.yml up -d --build bi_backend
```

Endpoints nuevos:

- `GET http://localhost:8002/api/data-quality`
- `GET http://localhost:8002/api/model/metrics`
- `POST http://localhost:8002/api/predict`

Ejemplo de cuerpo para `/api/predict`:

```json
{
  "rain_24h": 12.5,
  "rain_6h": 3.2,
  "temp_mean_24h": 25.1,
  "humidity_mean_24h": 82,
  "pressure_mean_24h": 1009,
  "wind_mean_24h": 8.5,
  "hour": 12,
  "month": 1,
  "location_id_code": 0
}
```

Consulta `docs/nuevo_reto/arquitectura_y_trazabilidad.md` para metodología, limitaciones y matriz de cumplimiento.
