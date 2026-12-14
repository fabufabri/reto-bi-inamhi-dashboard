CREATE TABLE IF NOT EXISTS weather_observations (
  location_id varchar(20) NOT NULL, observed_at timestamptz NOT NULL,
  latitude double precision NOT NULL, longitude double precision NOT NULL,
  precipitation_mm double precision, temperature_c double precision,
  humidity_pct double precision, pressure_hpa double precision,
  wind_speed_kmh double precision, source varchar(40) NOT NULL,
  retrieved_at timestamptz NOT NULL DEFAULT now(), payload_hash char(64) NOT NULL,
  PRIMARY KEY(location_id, observed_at, source),
  CHECK (precipitation_mm IS NULL OR precipitation_mm >= 0),
  CHECK (humidity_pct IS NULL OR humidity_pct BETWEEN 0 AND 100)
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
