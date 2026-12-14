
"""Entrena un modelo Random Forest para estimar la precipitación
acumulada durante las próximas 24 horas.

Fuente de datos: Open-Meteo Archive.
El modelo no representa un pronóstico oficial del INAMHI.
"""

import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sqlalchemy import create_engine, text

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# 1. CONFIGURACIÓN
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

OUT = ROOT / "data" / "modelos"
OUT.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://etl_user:etl_password_local@localhost:5434/etl_lluvias"
)

MODEL_FILE = OUT / "precipitacion_24h.joblib"
METRICS_FILE = OUT / "metrics.json"
DATASET_FILE = OUT / "dataset_entrenamiento.csv"

FEATURES = [
    "rain_24h",
    "rain_6h",
    "temp_mean_24h",
    "humidity_mean_24h",
    "pressure_mean_24h",
    "wind_mean_24h",
    "hour",
    "month",
    "location_id_code"
]

TARGET = "target_rain_next_24h"


# ============================================================
# 2. CONSTRUCCIÓN DE VARIABLES Y OBJETIVO
# ============================================================

def build_frame(df):
    """
    Construye variables históricas y el objetivo de precipitación
    acumulada de las siguientes 24 horas.
    """

    frames = []

    locations = sorted(df["location_id"].unique())

    location_codes = {
        str(location): index
        for index, location in enumerate(locations)
    }

    for location, group in df.groupby("location_id"):

        group = (
            group.sort_values("observed_at")
            .set_index("observed_at")
            .asfreq("h")
        )

        rain = group["precipitation_mm"]

        # Precipitación histórica
        group["rain_24h"] = rain.rolling(
            window=24,
            min_periods=24
        ).sum()

        group["rain_6h"] = rain.rolling(
            window=6,
            min_periods=6
        ).sum()

        # Promedios meteorológicos de las últimas 24 horas
        group["temp_mean_24h"] = (
            group["temperature_c"]
            .rolling(24, min_periods=18)
            .mean()
        )

        group["humidity_mean_24h"] = (
            group["humidity_pct"]
            .rolling(24, min_periods=18)
            .mean()
        )

        group["pressure_mean_24h"] = (
            group["pressure_hpa"]
            .rolling(24, min_periods=18)
            .mean()
        )

        group["wind_mean_24h"] = (
            group["wind_speed_kmh"]
            .rolling(24, min_periods=18)
            .mean()
        )

        # Objetivo: lluvia acumulada entre t+1 y t+24
        group[TARGET] = (
            rain.shift(-1)
            .rolling(24, min_periods=24)
            .sum()
            .shift(-23)
        )

        # Variables temporales
        group["hour"] = group.index.hour
        group["month"] = group.index.month

        # Código estable de localidad
        group["location_id_code"] = location_codes[str(location)]

        group["location_id"] = str(location)

        frames.append(group.reset_index())

    result = pd.concat(frames, ignore_index=True)

    result = result.replace(
        [np.inf, -np.inf],
        np.nan
    )

    result = result.dropna(
        subset=FEATURES + [TARGET]
    )

    # La precipitación no puede ser negativa
    result = result[result[TARGET] >= 0].copy()

    return result, location_codes


# ============================================================
# 3. SEPARACIÓN TEMPORAL GLOBAL
# ============================================================

def temporal_split(frame):
    """
    Utiliza un único punto de corte temporal para todas
    las localidades.

    Deja un intervalo de separación de 24 horas entre
    entrenamiento y prueba para evitar solapamiento
    de las ventanas del objetivo.
    """

    timestamps = np.sort(
        frame["observed_at"].drop_duplicates().to_numpy()
    )

    if len(timestamps) < 100:
        raise ValueError(
            "No existen suficientes fechas para separar los datos."
        )

    cutoff_index = int(len(timestamps) * 0.80)

    cutoff = pd.Timestamp(
        timestamps[cutoff_index]
    )

    if cutoff.tzinfo is None:
        cutoff = cutoff.tz_localize("UTC")

    # El objetivo termina 24 horas después del registro.
    # Se excluyen 24 horas adicionales antes del corte.
    training_limit = cutoff - pd.Timedelta(hours=25)

    train = frame[
        frame["observed_at"] <= training_limit
    ].copy()

    test = frame[
        frame["observed_at"] >= cutoff
    ].copy()

    if train.empty or test.empty:
        raise ValueError(
            "La separación temporal produjo conjuntos vacíos."
        )

    if train["observed_at"].max() >= cutoff:
        raise ValueError(
            "Se detectó una posible mezcla temporal."
        )

    return train, test, cutoff, training_limit


# ============================================================
# 4. ENTRENAMIENTO Y EVALUACIÓN
# ============================================================

def main():

    print("\nINICIANDO ENTRENAMIENTO DEL MODELO")
    print("=" * 55)

    engine = create_engine(DATABASE_URL)

    query = text("""
        SELECT
            location_id,
            observed_at,
            precipitation_mm,
            temperature_c,
            humidity_pct,
            pressure_hpa,
            wind_speed_kmh
        FROM weather_observations
        WHERE source = 'open_meteo_archive'
        ORDER BY location_id, observed_at
    """)

    print("\nConsultando PostgreSQL...")

    df = pd.read_sql(query, engine)

    engine.dispose()

    if df.empty:
        raise SystemExit(
            "No hay datos. Ejecuta primero el worker de scraping."
        )

    print(f"Registros originales: {len(df):,}")

    df["observed_at"] = pd.to_datetime(
        df["observed_at"],
        utc=True
    )

    print("\nConstruyendo variables...")

    frame, location_codes = build_frame(df)

    print(f"Registros válidos: {len(frame):,}")
    print(f"Localidades: {len(location_codes)}")

    if len(frame) < 1000:
        raise SystemExit(
            "No existen suficientes registros válidos para entrenar."
        )

    print("\nSeparando datos temporalmente...")

    train, test, cutoff, training_limit = temporal_split(frame)

    print(f"Entrenamiento: {len(train):,}")
    print(f"Prueba: {len(test):,}")
    print(f"Última fecha de entrenamiento: {training_limit}")
    print(f"Inicio de prueba: {cutoff}")

    X_train = train[FEATURES]
    X_test = test[FEATURES]

    y_train = train[TARGET]
    y_test = test[TARGET]

    # ========================================================
    # 5. MODELO RANDOM FOREST
    # ========================================================

    print("\nEntrenando Random Forest...")

    model = RandomForestRegressor(
        n_estimators=300,
        min_samples_leaf=2,
        max_features=0.9,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    predictions = np.maximum(
        0,
        model.predict(X_test)
    )

    # ========================================================
    # 6. MODELO BASE DE PERSISTENCIA
    # ========================================================

    baseline = np.maximum(
        0,
        test["rain_24h"].to_numpy()
    )

    # ========================================================
    # 7. MÉTRICAS
    # ========================================================

    mae = mean_absolute_error(
        y_test,
        predictions
    )

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(
        y_test,
        predictions
    )

    baseline_mae = mean_absolute_error(
        y_test,
        baseline
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(y_test, baseline)
    )

    metrics = {
        "target": "Precipitacion acumulada de las proximas 24 horas (mm)",
        "source": "Open-Meteo Archive",
        "n_observations": int(len(frame)),
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "n_locations": int(len(location_codes)),
        "split": "Temporal global 80/20 con intervalo de separacion de 24 horas",
        "cutoff": cutoff.isoformat(),
        "training_limit": training_limit.isoformat(),
        "model": "RandomForestRegressor",
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
        "baseline_persistence_mae": float(baseline_mae),
        "baseline_persistence_rmse": float(baseline_rmse),
        "features": FEATURES,
        "location_codes": location_codes,
        "limitations": (
            "Open-Meteo Archive proporciona datos historicos de "
            "reanálisis/modelado. El resultado es una estimacion "
            "experimental y no un pronostico oficial del INAMHI."
        )
    }

    # ========================================================
    # 8. GUARDAR MODELO Y MÉTRICAS
    # ========================================================

    artifact = {
        "model": model,
        "features": FEATURES,
        "location_codes": location_codes,
        "metrics": metrics
    }

    joblib.dump(
        artifact,
        MODEL_FILE
    )

    with open(
        METRICS_FILE,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            metrics,
            file,
            ensure_ascii=False,
            indent=4
        )

    # Dataset de entrenamiento para auditoría
    frame.to_csv(
        DATASET_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    # ========================================================
    # 9. RESUMEN
    # ========================================================

    print("\n" + "=" * 55)
    print("ENTRENAMIENTO FINALIZADO")
    print("=" * 55)

    print(f"\nMAE Random Forest: {mae:.4f} mm")
    print(f"RMSE Random Forest: {rmse:.4f} mm")
    print(f"R² Random Forest: {r2:.4f}")

    print("\nMODELO BASE DE PERSISTENCIA")
    print(f"MAE: {baseline_mae:.4f} mm")
    print(f"RMSE: {baseline_rmse:.4f} mm")

    print("\nARCHIVOS GENERADOS")
    print(f"Modelo: {MODEL_FILE}")
    print(f"Métricas: {METRICS_FILE}")
    print(f"Dataset: {DATASET_FILE}")

    print("\nLocalidades incluidas:")
    for location, code in location_codes.items():
        print(f"  {location}: {code}")

    print("\nLimitación:")
    print(metrics["limitations"])


if __name__ == "__main__":
    main()
