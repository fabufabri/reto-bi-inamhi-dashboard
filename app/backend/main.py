import os
from datetime import datetime, timezone
from typing import Optional, Literal
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+psycopg://etl_user:etl_password_local@localhost:5433/etl_lluvias')
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
app = FastAPI(title='INAMHI BI API', version='1.0.0', description='API analítica del reto ETL INAMHI + Open-Meteo')
app.add_middleware(CORSMiddleware, allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173').split(','), allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

BASE_PARAMS = {'corte_1': 10.0, 'corte_2': 30.0, 'corte_3': 60.0, 'ipm_media': 3, 'ipm_alta': 5, 'alerta_extrema_puntos': 4}


def query_rows(sql: str, params: dict = None):
    try:
        with engine.connect() as conn:
            return [dict(r._mapping) for r in conn.execute(text(sql), params or {}).fetchall()]
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail=f'No fue posible consultar PostgreSQL: {str(exc.orig)[:300]}')


def filters_sql(provincia: Optional[str], clasificacion: Optional[str], localidad: Optional[str]):
    clauses, params = [], {}
    if provincia:
        clauses.append('provincia = :provincia'); params['provincia'] = provincia
    if clasificacion:
        clauses.append('clasificacion = :clasificacion'); params['clasificacion'] = clasificacion.upper()
    if localidad:
        clauses.append('localidad_id = :localidad_id'); params['localidad_id'] = localidad
    return (' AND ' + ' AND '.join(clauses)) if clauses else '', params

@app.get('/api/health')
def health():
    rows = query_rows('SELECT current_database() AS database, current_timestamp AS server_time')
    return {'status':'ok', **rows[0]}

@app.get('/api/scenarios')
def scenarios():
    return query_rows('SELECT escenario_id, COUNT(*)::int AS localidades, MAX(fecha_evaluacion) AS fecha_evaluacion, MAX(ipm)::int AS ipm_max FROM fact_prioridad_lluvias GROUP BY escenario_id ORDER BY CASE escenario_id WHEN \'BASE\' THEN 1 WHEN \'CAMBIO_LLUVIA\' THEN 2 WHEN \'DUPLICADO_HTML\' THEN 3 ELSE 4 END, escenario_id')

@app.get('/api/filters')
def filters(escenario: str = 'BASE', provincia: Optional[str] = None, clasificacion: Optional[str] = None):
    # Las provincias y localidades disponibles se consultan dentro del escenario activo.
    # El selector de localidad respeta los filtros de provincia y clasificación.
    provincias = query_rows(
        'SELECT DISTINCT provincia FROM fact_prioridad_lluvias WHERE escenario_id=:escenario ORDER BY provincia',
        {'escenario': escenario},
    )
    clauses = ['escenario_id=:escenario']
    params = {'escenario': escenario}
    if provincia:
        clauses.append('provincia=:provincia')
        params['provincia'] = provincia
    if clasificacion:
        clauses.append('clasificacion=:clasificacion')
        params['clasificacion'] = clasificacion.upper()
    where = ' AND '.join(clauses)
    localidades = query_rows(
        f'SELECT DISTINCT localidad_id, localidad FROM fact_prioridad_lluvias WHERE {where} ORDER BY localidad',
        params,
    )
    return {
        'provincias': [r['provincia'] for r in provincias],
        'clasificaciones': ['ALTA', 'MEDIA', 'BAJA'],
        'localidades': localidades,
    }

@app.get('/api/dashboard')
def dashboard(escenario: str = 'BASE', provincia: Optional[str] = None, clasificacion: Optional[str] = None, localidad: Optional[str] = None):
    where, params = filters_sql(provincia, clasificacion, localidad); params['escenario'] = escenario
    kpis = query_rows(f'''SELECT COUNT(*)::int AS localidades_evaluadas, COUNT(*) FILTER (WHERE clasificacion='ALTA')::int AS prioridad_alta, COUNT(*) FILTER (WHERE clasificacion IN ('ALTA','MEDIA'))::int AS prioridad_media_alta, ROUND(AVG(lluvia_24h_mm)::numeric,2) AS lluvia_promedio_mm, ROUND(AVG(ipm)::numeric,2) AS ipm_promedio, ROUND(MAX(lluvia_24h_mm)::numeric,2) AS lluvia_maxima_mm, MAX(fecha_evaluacion) AS fecha_evaluacion FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where}''', params)
    ranking = query_rows(f'''SELECT localidad_id, localidad, provincia, lluvia_24h_mm, prob_max_pct, n_alertas, pts_lluvia, pts_alerta, ipm, clasificacion, posicion FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where} ORDER BY posicion''', params)
    classes = query_rows(f'''SELECT clasificacion, COUNT(*)::int AS total FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where} GROUP BY clasificacion ORDER BY CASE clasificacion WHEN 'ALTA' THEN 1 WHEN 'MEDIA' THEN 2 ELSE 3 END''', params)
    provinces = query_rows(f'''SELECT provincia, ROUND(AVG(lluvia_24h_mm)::numeric,2) AS lluvia_promedio, MAX(ipm)::int AS ipm_maximo, COUNT(*)::int AS localidades FROM fact_prioridad_lluvias WHERE escenario_id=:escenario{where} GROUP BY provincia ORDER BY lluvia_promedio DESC''', params)
    return {'scenario':escenario, 'updated_at':datetime.now(timezone.utc).isoformat(), 'kpis':kpis[0], 'ranking':ranking, 'classification':classes, 'provinces':provinces}

@app.get('/api/compare')
def compare():
    return query_rows('''SELECT b.localidad_id, b.localidad, b.provincia, b.lluvia_24h_mm AS lluvia_base, c.lluvia_24h_mm AS lluvia_cambio, b.ipm AS ipm_base, c.ipm AS ipm_cambio, b.clasificacion AS clase_base, c.clasificacion AS clase_cambio, b.posicion AS posicion_base, c.posicion AS posicion_cambio, d.ipm AS ipm_duplicado, d.posicion AS posicion_duplicado, CASE WHEN b.ipm=d.ipm AND b.posicion=d.posicion AND b.clasificacion=d.clasificacion THEN 'SIN_CAMBIO' ELSE 'DIFERENCIA' END AS resultado_duplicado, CASE WHEN b.posicion<=5 AND c.posicion>5 THEN 'SALE_DEL_TOP' WHEN b.posicion>5 AND c.posicion<=5 THEN 'ENTRA_AL_TOP' WHEN b.posicion<>c.posicion THEN 'CAMBIA_POSICION' WHEN b.ipm<>c.ipm THEN 'CAMBIA_IPM' ELSE 'SIN_CAMBIO' END AS efecto_cambio FROM fact_prioridad_lluvias b JOIN fact_prioridad_lluvias c USING(localidad_id) JOIN fact_prioridad_lluvias d USING(localidad_id) WHERE b.escenario_id='BASE' AND c.escenario_id='CAMBIO_LLUVIA' AND d.escenario_id='DUPLICADO_HTML' ORDER BY c.posicion''')

class SimulationRequest(BaseModel):
    escenario: Literal['BASE', 'CAMBIO_LLUVIA', 'DUPLICADO_HTML'] = 'BASE'
    corte_1: float = Field(default=10.0, gt=0, le=100)
    corte_2: float = Field(default=30.0, gt=0, le=100)
    corte_3: float = Field(default=60.0, gt=0, le=200)
    ipm_media: int = Field(default=3, ge=1, le=9)
    ipm_alta: int = Field(default=5, ge=2, le=10)
    alerta_extrema_puntos: int = Field(default=4, ge=1, le=7)


@app.post('/api/simulate')
def simulate(payload: SimulationRequest):
    if not (payload.corte_1 < payload.corte_2 < payload.corte_3):
        raise HTTPException(422, 'Los cortes de lluvia deben cumplir: corte_1 < corte_2 < corte_3.')
    if payload.ipm_media >= payload.ipm_alta:
        raise HTTPException(422, 'El umbral IPM medio debe ser menor que el umbral IPM alto.')

    scenario = payload.escenario
    rows = query_rows("""SELECT localidad_id, localidad, provincia, fecha_evaluacion,
        lluvia_24h_mm, pts_alerta, ipm, clasificacion, posicion
        FROM fact_prioridad_lluvias WHERE escenario_id=:s ORDER BY posicion""", {'s': scenario})
    if not rows:
        raise HTTPException(404, f'No existen datos para el escenario {scenario}. Ejecuta primero el notebook ETL.')

    original_by_id = {r['localidad_id']: r for r in rows}
    simulated = []
    for r in rows:
        rain = float(r['lluvia_24h_mm'] or 0)
        rain_points = 0 if rain <= payload.corte_1 else 1 if rain <= payload.corte_2 else 2 if rain <= payload.corte_3 else 3
        alert_points = int(r['pts_alerta'] or 0)
        if alert_points >= 4:
            alert_points = payload.alerta_extrema_puntos
        ipm = rain_points + alert_points
        classification = 'ALTA' if ipm >= payload.ipm_alta else 'MEDIA' if ipm >= payload.ipm_media else 'BAJA'
        simulated.append({**r, 'pts_lluvia_simulado': rain_points,
            'pts_alerta_simulado': alert_points, 'ipm_simulado': ipm,
            'clasificacion_simulada': classification})

    simulated.sort(key=lambda x: (-x['ipm_simulado'], -float(x['lluvia_24h_mm'] or 0), x['localidad_id']))
    for i, row in enumerate(simulated, 1):
        row['posicion_simulada'] = i

    original_top_ids = {r['localidad_id'] for r in sorted(rows, key=lambda x: x['posicion'])[:5]}
    simulated_top_ids = {r['localidad_id'] for r in simulated[:5]}
    entered = sorted(simulated_top_ids - original_top_ids)
    exited = sorted(original_top_ids - simulated_top_ids)
    for row in simulated:
        lid = row['localidad_id']
        row['efecto_top'] = ('ENTRA_AL_TOP' if lid in entered else 'SALE_DEL_TOP' if lid in exited
                             else 'SE_MANTIENE' if lid in original_top_ids else 'FUERA_DEL_TOP')

    class_counts = {name: sum(1 for r in simulated if r['clasificacion_simulada'] == name)
                    for name in ('ALTA', 'MEDIA', 'BAJA')}
    original_class_counts = {name: sum(1 for r in rows if r['clasificacion'] == name)
                             for name in ('ALTA', 'MEDIA', 'BAJA')}
    changes = []
    for row in simulated:
        original = original_by_id[row['localidad_id']]
        if (original['ipm'] != row['ipm_simulado'] or
            original['clasificacion'] != row['clasificacion_simulada'] or
            original['posicion'] != row['posicion_simulada']):
            changes.append(row['localidad_id'])

    return {
        'scenario': scenario,
        'evaluation_date': rows[0]['fecha_evaluacion'].isoformat() if rows[0]['fecha_evaluacion'] else None,
        'parameters': payload.model_dump(),
        'summary': {
            'localidades': len(rows),
            'top_original': len(original_top_ids),
            'top_simulado': len(simulated_top_ids),
            'top_entran': len(entered),
            'top_salen': len(exited),
            'localidades_con_cambio': len(changes),
            'clasificacion_original': original_class_counts,
            'clasificacion_simulada': class_counts,
            'entran_top': [next(r['localidad'] for r in simulated if r['localidad_id'] == lid) for lid in entered],
            'salen_top': [original_by_id[lid]['localidad'] for lid in exited]
        },
        'rows': simulated
    }

@app.get('/api/validation')
def validation():
    return query_rows('''SELECT escenario_id, COUNT(*)::int AS filas, COUNT(DISTINCT localidad_id)::int AS localidades_unicas, COUNT(*) FILTER (WHERE clasificacion='ALTA')::int AS alta, COUNT(*) FILTER (WHERE clasificacion='MEDIA')::int AS media, COUNT(*) FILTER (WHERE clasificacion='BAJA')::int AS baja, MIN(posicion)::int AS posicion_minima, MAX(posicion)::int AS posicion_maxima FROM fact_prioridad_lluvias GROUP BY escenario_id ORDER BY escenario_id''')

# Endpoint adicional del reto integrador: modelo de regresión entrenado fuera del backend.
class PredictionRequest(BaseModel):
    rain_24h: float = Field(ge=0, le=2000)
    rain_6h: float = Field(ge=0, le=1000)
    temp_mean_24h: float = Field(ge=-30, le=60)
    humidity_mean_24h: float = Field(ge=0, le=100)
    pressure_mean_24h: float = Field(ge=500, le=1200)
    wind_mean_24h: float = Field(ge=0, le=300)
    hour: int = Field(ge=0, le=23)
    month: int = Field(ge=1, le=12)
    location_id_code: int = Field(ge=0, le=1000)

@app.get('/api/model/metrics')
def model_metrics():
    import json
    from pathlib import Path
    path=Path(os.getenv('MODEL_METRICS_PATH','/app/models/metrics.json'))
    if not path.exists():
        raise HTTPException(404, 'Modelo no entrenado. Ejecuta ml/train.py y monta los artefactos en el backend.')
    return json.loads(path.read_text(encoding='utf-8'))

@app.post('/api/predict')
def predict_precipitation(payload: PredictionRequest):
    import joblib
    from pathlib import Path
    path=Path(os.getenv('MODEL_PATH','/app/models/precipitacion_24h.joblib'))
    if not path.exists():
        raise HTTPException(404, 'No existe el modelo entrenado. Ejecuta ml/train.py y monta el artefacto en el backend.')
    artifact=joblib.load(path)
    values=payload.model_dump()
    vector=[[values[name] for name in artifact['features']]]
    estimate=max(0.0,float(artifact['model'].predict(vector)[0]))
    return {'target':'precipitacion_acumulada_proximas_24h_mm','prediction_mm':round(estimate,2),
            'model':'RandomForestRegressor','warning':'Estimación académica basada en datos históricos; no es pronóstico oficial ni alerta de riesgo.'}

@app.get('/api/data-quality')
def data_quality():
    # Endpoint de monitoreo del histórico; responde de forma segura si aún no corre el worker.
    try:
        rows=query_rows('''SELECT COUNT(*)::int AS total_observations,
          COUNT(DISTINCT location_id)::int AS locations,
          MIN(observed_at) AS first_observation, MAX(observed_at) AS last_observation,
          MAX(retrieved_at) AS last_updated,
          COUNT(*) FILTER (WHERE precipitation_mm IS NULL)::int AS missing_precipitation
          FROM weather_observations''')
        return rows[0]
    except HTTPException as exc:
        if exc.status_code == 503:
            raise HTTPException(404,'El histórico aún no está creado. Ejecuta el worker de scraping.')
        raise
