import os
import json
import math
import joblib
import pandas as pd

# 1. إنشاء مجلد public الخاص بالنشر
os.makedirs('public', exist_ok=True)

# 2. قراءة الموديل والبيانات النظيفة مع حماية ضد قيم NaN
model_data = joblib.load('agadir_price_model.pkl')
df = pd.read_csv('data/processed/agadir_houses.csv').dropna(subset=['price_mad', 'surface_m2'])
df = df[df['surface_m2'] > 0]
df['price_per_m2'] = df['price_mad'] / df['surface_m2']

neighborhood_stats = (
    df.groupby('neighborhood')['price_per_m2']
    .mean()
    .dropna()
    .round(0)
    .sort_values(ascending=False)
    .to_dict()
)

clean_weights = [
    0.0 if (w is None or math.isnan(float(w)) or math.isinf(float(w))) else float(w)
    for w in model_data['weights']
]
city_avg = float(df['price_per_m2'].mean()) if len(df) > 0 else 0.0

export_data = {
    'weights': clean_weights,
    'feature_columns': list(model_data['feature_columns']),
    'neighborhood_stats': {str(k): float(v) for k, v in neighborhood_stats.items()},
    'city_avg_m2': 0.0 if math.isnan(city_avg) else round(city_avg, 0),
    'total_listings': int(len(df))
}

with open('public/model_weights.json', 'w', encoding='utf-8') as f:
    json.dump(export_data, f, indent=2, ensure_ascii=False, allow_nan=False)

# 3. إنشاء واجهة index.html مع Dashboard & Charts
html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Agadir Real Estate AI Predictor & Market Dashboard</title>
<style>
  :root {
    --primary: #190B60;
    --accent: #0066FF;
    --cyan: #18C9D6;
    --bg: #F4F7FB;
    --card: #FFFFFF;
    --text: #1E293B;
    --muted: #64748B;
  }
  * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
  body { background: var(--bg); color: var(--text); margin: 0; padding: 24px 16px; display: flex; flex-direction: column; align-items: center; gap: 24px; }
  .container { max-width: 820px; width: 100%; background: var(--card); border-radius: 16px; box-shadow: 0 10px 30px rgba(25, 11, 96, 0.08); overflow: hidden; }
  .header { background: linear-gradient(135deg, var(--primary), var(--accent)); color: white; padding: 28px 32px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
  .header h1 { margin: 0; font-size: 24px; letter-spacing: 0.3px; }
  .header p { margin: 6px 0 0; opacity: 0.85; font-size: 14px; }
  .badge { background: rgba(24, 201, 214, 0.2); border: 1px solid var(--cyan); color: #E0F2FE; padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; }
  .form-body { padding: 28px 32px; }
  .grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px; }
  .field { display: flex; flex-direction: column; }
  label { font-size: 13px; font-weight: 600; margin-bottom: 6px; color: #475569; }
  select, input[type="number"] { padding: 10px 12px; border: 1.5px solid #CBD5E1; border-radius: 8px; font-size: 14px; outline: none; transition: 0.2s; }
  select:focus, input:focus { border-color: var(--accent); }
  .checkboxes { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 20px; padding-top: 18px; border-top: 1px solid #E2E8F0; }
  .check-item { display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 500; cursor: pointer; }
  .check-item input { width: 17px; height: 17px; accent-color: var(--accent); cursor: pointer; }
  button { width: 100%; margin-top: 24px; padding: 14px; background: linear-gradient(135deg, var(--accent), var(--primary)); color: white; border: none; border-radius: 10px; font-size: 16px; font-weight: 600; cursor: pointer; transition: transform 0.15s, box-shadow 0.15s; }
  button:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(0, 102, 255, 0.3); }

  .result-box { display: none; margin-top: 24px; padding: 22px; background: #F0F9FF; border: 1.5px solid var(--cyan); border-radius: 12px; text-align: center; }
  .result-label { font-size: 13px; text-transform: uppercase; letter-spacing: 1px; color: #0369A1; font-weight: 700; }
  .result-price { font-size: 34px; font-weight: 800; color: var(--primary); margin: 8px 0 6px; }
  .result-sub { font-size: 14px; color: #334155; font-weight: 500; }
  .comparison-pill { display: inline-block; margin-top: 10px; padding: 5px 14px; border-radius: 20px; font-size: 13px; font-weight: 600; background: #E0F2FE; color: #0369A1; }

  .dashboard { padding: 28px 32px; }
  .dash-title { font-size: 18px; font-weight: 700; color: var(--primary); margin: 0 0 6px; }
  .dash-sub { font-size: 13px; color: var(--muted); margin: 0 0 20px; }
  .kpi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 26px; }
  .kpi-card { background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px; padding: 16px; text-align: center; }
  .kpi-title { font-size: 12px; color: var(--muted); font-weight: 600; text-transform: uppercase; }
  .kpi-val { font-size: 20px; font-weight: 800; color: var(--primary); margin-top: 6px; }
  .kpi-foot { font-size: 12px; color: var(--accent); margin-top: 4px; font-weight: 600; }

  .chart-list { display: flex; flex-direction: column; gap: 11px; }
  .bar-row { display: grid; grid-template-columns: 140px 1fr 95px; align-items: center; gap: 12px; font-size: 13px; }
  .bar-label { font-weight: 600; color: #334155; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .bar-track { background: #E2E8F0; height: 12px; border-radius: 999px; overflow: hidden; position: relative; }
  .bar-fill { height: 100%; background: linear-gradient(90deg, var(--accent), var(--cyan)); border-radius: 999px; transition: width 0.5s ease; }
  .bar-row.active .bar-fill { background: linear-gradient(90deg, var(--primary), #EC4899); }
  .bar-row.active .bar-label { color: var(--primary); font-weight: 800; }
  .bar-val { text-align: right; font-weight: 700; color: #475569; font-variant-numeric: tabular-nums; }

  @media (max-width: 640px) {
    .grid, .kpi-grid { grid-template-columns: 1fr; }
    .checkboxes { grid-template-columns: repeat(2, 1fr); }
    .bar-row { grid-template-columns: 110px 1fr 80px; }
  }
</style>
</head>
<body>

<div class="container">
  <div class="header">
    <div>
      <h1>Agadir House Price Predictor</h1>
      <p>AI Real Estate Valuation • Live Agadir Market Data</p>
    </div>
    <span class="badge" id="listingsBadge">Live Market Dataset</span>
  </div>
  <div class="form-body">
    <form id="predictForm">
      <div class="grid">
        <div class="field">
          <label>Neighborhood (الحي)</label>
          <select id="neighborhood">
            <option value="Agadir Bay">