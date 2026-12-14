# Modelo predictivo

Objetivo: regresión de precipitación acumulada en las 24 horas posteriores a cada instante. La etiqueta se construye exclusivamente con las 24 observaciones futuras disponibles en el histórico. El entrenamiento exige al menos 1.000 ventanas válidas y utiliza partición temporal 80/20 para reducir fuga de información.

```bash
pip install -r scraping/requirements.txt
pip install -r ml/requirements.txt
python scraping/worker.py --start 2023-01-01 --end 2025-12-31
python ml/train.py
```

Artefactos: `data/modelos/precipitacion_24h.joblib`, `metrics.json` y `data/historico/dataset_supervisado.csv`. El baseline de persistencia usa la lluvia acumulada en las 24 horas previas. Revisar MAE/RMSE del modelo frente al baseline antes de afirmar utilidad predictiva.
