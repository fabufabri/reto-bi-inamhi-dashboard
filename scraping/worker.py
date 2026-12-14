"""Worker reproducible: captura páginas INAMHI con navegador y carga histórico horario real.
Ejecutar: DATABASE_URL=... python scraping/worker.py --start 2023-01-01 --end 2025-12-31
La extracción histórica usa Open-Meteo Archive API; las páginas INAMHI se archivan como evidencia
web. No se automatizan logins, CAPTCHA ni controles de acceso.
"""
import argparse, hashlib, json, os, time
from datetime import date, datetime, timezone
from pathlib import Path
import requests
from sqlalchemy import create_engine, text
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LOCATIONS = json.loads((Path(__file__).with_name('locations.json')).read_text(encoding='utf-8'))
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+psycopg://etl_user:etl_password_local@localhost:5434/etl_lluvias')
ARCHIVE_URL = 'https://archive-api.open-meteo.com/v1/archive'
INAMHI_URLS = [u.strip() for u in os.getenv('INAMHI_URLS','https://www.inamhi.gob.ec/').split(',') if u.strip()]
HEADERS = {'User-Agent':'INAMHI-BI-academic-research/1.0 (educational data collection)'}

DDL = '''
CREATE TABLE IF NOT EXISTS weather_observations (
  location_id varchar(20) NOT NULL, observed_at timestamptz NOT NULL,
  latitude double precision NOT NULL, longitude double precision NOT NULL,
  precipitation_mm double precision, temperature_c double precision,
  humidity_pct double precision, pressure_hpa double precision,
  wind_speed_kmh double precision, source varchar(40) NOT NULL,
  retrieved_at timestamptz NOT NULL DEFAULT now(), payload_hash char(64) NOT NULL,
  PRIMARY KEY(location_id, observed_at, source)
);
CREATE INDEX IF NOT EXISTS ix_weather_observations_time ON weather_observations(observed_at);
CREATE TABLE IF NOT EXISTS scraping_runs (
  run_id bigserial PRIMARY KEY, started_at timestamptz NOT NULL,
  finished_at timestamptz, status varchar(20) NOT NULL,
  observations_received integer NOT NULL DEFAULT 0,
  observations_upserted integer NOT NULL DEFAULT 0,
  pages_captured integer NOT NULL DEFAULT 0, message text
);
CREATE TABLE IF NOT EXISTS source_pages (
  url text PRIMARY KEY, captured_at timestamptz NOT NULL,
  http_title text, content_sha256 char(64), local_path text, status varchar(20), message text
);
'''

def capture_inamhi(engine):
    out = ROOT/'data'/'originales'/'inamhi_live'
    out.mkdir(parents=True, exist_ok=True)
    captured = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for idx, url in enumerate(INAMHI_URLS, 1):
            try:
                response = page.goto(url, wait_until='domcontentloaded', timeout=60000)
                page.wait_for_timeout(2500)
                # Scroll progresivo para disparar contenido diferido si la página lo implementa.
                for _ in range(3):
                    page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                    page.wait_for_timeout(700)
                html = page.content()
                title = page.title()
                digest = hashlib.sha256(html.encode('utf-8')).hexdigest()
                path = out/f'page_{idx}_{datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")}.html'
                path.write_text(html, encoding='utf-8')
                with engine.begin() as conn:
                    conn.execute(text('''INSERT INTO source_pages(url,captured_at,http_title,content_sha256,local_path,status,message)
                    VALUES(:u,now(),:t,:h,:p,:s,:m) ON CONFLICT(url) DO UPDATE SET captured_at=EXCLUDED.captured_at,
                    http_title=EXCLUDED.http_title,content_sha256=EXCLUDED.content_sha256,local_path=EXCLUDED.local_path,
                    status=EXCLUDED.status,message=EXCLUDED.message'''), {'u':url,'t':title,'h':digest,'p':str(path.relative_to(ROOT)),'s':'OK' if response and response.ok else 'HTTP_ERROR','m':None if response else 'Sin respuesta HTTP'})
                captured += 1
            except Exception as exc:
                with engine.begin() as conn:
                    conn.execute(text('''INSERT INTO source_pages(url,captured_at,status,message) VALUES(:u,now(),'ERROR',:m)
                    ON CONFLICT(url) DO UPDATE SET captured_at=now(),status='ERROR',message=EXCLUDED.message'''), {'u':url,'m':str(exc)[:1000]})
        browser.close()
    return captured

def fetch_location(location, start, end):
    params = {'latitude':location['latitude'],'longitude':location['longitude'],
      'start_date':start.isoformat(),'end_date':end.isoformat(),
      'hourly':'precipitation,temperature_2m,relative_humidity_2m,surface_pressure,wind_speed_10m',
      'timezone':'UTC'}
    response = requests.get(ARCHIVE_URL, params=params, headers=HEADERS, timeout=90)
    response.raise_for_status(); payload = response.json(); hourly = payload.get('hourly', {})
    rows=[]
    for i, stamp in enumerate(hourly.get('time', [])):
        def val(key):
            arr=hourly.get(key, []); return arr[i] if i < len(arr) else None
        row={'location_id':location['id'],'observed_at':stamp,'latitude':location['latitude'],'longitude':location['longitude'],
             'precipitation_mm':val('precipitation'),'temperature_c':val('temperature_2m'),
             'humidity_pct':val('relative_humidity_2m'),'pressure_hpa':val('surface_pressure'),
             'wind_speed_kmh':val('wind_speed_10m'),'source':'open_meteo_archive'}
        row['payload_hash']=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest(); rows.append(row)
    return rows

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--start',default='2023-01-01'); parser.add_argument('--end',default='2025-12-31'); args=parser.parse_args()
    start=date.fromisoformat(args.start); end=date.fromisoformat(args.end)
    if end < start: raise SystemExit('--end debe ser igual o posterior a --start')
    engine=create_engine(DATABASE_URL, pool_pre_ping=True)
    with engine.begin() as conn:
        for statement in DDL.split(';'):
            if statement.strip(): conn.exec_driver_sql(statement)
    with engine.begin() as conn:
        run_id=conn.execute(text("INSERT INTO scraping_runs(started_at,status) VALUES(now(),'RUNNING') RETURNING run_id")).scalar_one()
    total=0; upserted=0; pages=0
    try:
        pages=capture_inamhi(engine)
        for loc in LOCATIONS:
            rows=fetch_location(loc,start,end); total += len(rows)
            if rows:
                with engine.begin() as conn:
                    result=conn.execute(text('''INSERT INTO weather_observations(location_id,observed_at,latitude,longitude,precipitation_mm,temperature_c,humidity_pct,pressure_hpa,wind_speed_kmh,source,payload_hash)
                    VALUES(:location_id,:observed_at,:latitude,:longitude,:precipitation_mm,:temperature_c,:humidity_pct,:pressure_hpa,:wind_speed_kmh,:source,:payload_hash)
                    ON CONFLICT(location_id,observed_at,source) DO UPDATE SET latitude=EXCLUDED.latitude,longitude=EXCLUDED.longitude,
                    precipitation_mm=EXCLUDED.precipitation_mm,temperature_c=EXCLUDED.temperature_c,humidity_pct=EXCLUDED.humidity_pct,
                    pressure_hpa=EXCLUDED.pressure_hpa,wind_speed_kmh=EXCLUDED.wind_speed_kmh,payload_hash=EXCLUDED.payload_hash,retrieved_at=now()'''), rows)
                    upserted += result.rowcount
        with engine.begin() as conn:
            conn.execute(text("UPDATE scraping_runs SET finished_at=now(),status='SUCCESS',observations_received=:n,observations_upserted=:u,pages_captured=:p WHERE run_id=:id"), {'n':total,'u':upserted,'p':pages,'id':run_id})
        print(json.dumps({'run_id':run_id,'received':total,'upserted':upserted,'inamhi_pages':pages,'unique_observations':engine.connect().execute(text('SELECT count(*) FROM weather_observations')).scalar_one()},indent=2))
    except Exception as exc:
        with engine.begin() as conn: conn.execute(text("UPDATE scraping_runs SET finished_at=now(),status='FAILED',message=:m WHERE run_id=:id"), {'m':str(exc)[:2000],'id':run_id})
        raise
if __name__=='__main__': main()
