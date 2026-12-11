import os, json, math, joblib, pandas as pd

os.makedirs('public', exist_ok=True)
model_data = joblib.load('agadir_price_model.pkl')
df = pd.read_csv('data/processed/agadir_houses.csv').dropna(subset=['price_mad', 'surface_m2'])
df = df[df['surface_m2'] > 0]
df['price_per_m2'] = df['price_mad'] / df['surface_m2']

neighborhood_stats = (
    df.groupby('neighborhood')['price_per_m2']
    .mean().dropna().round(0).sort_values(ascending=False).to_dict()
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

print('SUCCESS: public/model_weights.json exported cleanly!')
