import os
import json
import joblib
import pandas as pd

# 1. إنشاء مجلد public الخاص بالنشر
os.makedirs('public', exist_ok=True)

# 2. قراءة الموديل والبيانات لحساب إحصائيات السوق الحقيقية من الداتا
model_data = joblib.load('agadir_price_model.pkl')
df = pd.read_csv('data/processed/agadir_houses.csv')
df['price_per_m2'] = df['price_mad'] / df['surface_m2']

neighborhood_stats = (
    df.groupby('neighborhood')['price_per_m2']
    .mean()
    .round(0)
    .sort_values(ascending=False)
    .to_dict()
)

export_data = {
    'weights': model_data['weights'].tolist(),
    'feature_columns': model_data['feature_columns'],
    'neighborhood_stats': neighborhood_stats,
    'city_avg_m2': round(float(df['price_per_m2'].mean()), 0),
    'total_listings': int(len(df))
}

with open('public/model_weights.json', 'w', encoding='utf-8') as f:
    json.dump(export_data, f, indent=2, ensure_ascii=False)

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

  /* Dashboard Section */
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
      <p>AI Real Estate Valuation & Market Analytics</p>
    </div>
    <span class="badge">R² Accuracy: 89.52%</span>
  </div>
  <div class="form-body">
    <form id="predictForm">
      <div class="grid">
        <div class="field">
          <label>Neighborhood (الحي)</label>
          <select id="neighborhood">
            <option value="Agadir Bay">Agadir Bay</option>
            <option value="Founty">Founty</option>
            <option value="Haut Founty">Haut Founty</option>
            <option value="Cité Suisse">Cité Suisse</option>
            <option value="Charaf">Charaf</option>
            <option value="Talborjt">Talborjt</option>
            <option value="Dakhla">Dakhla</option>
            <option value="Bensergao">Bensergao</option>
            <option value="Al Wifaq">Al Wifaq</option>
            <option value="Hay Mohammadi" selected>Hay Mohammadi</option>
            <option value="Tilila">Tilila</option>
            <option value="Anza">Anza</option>
          </select>
        </div>
        <div class="field">
          <label>Property Type (نوع العقار)</label>
          <select id="property_type">
            <option value="Apartment" selected>Apartment (شقة)</option>
            <option value="House">House (منزل)</option>
            <option value="Villa">Villa (فيلا)</option>
          </select>
        </div>
        <div class="field">
          <label>Surface (m²)</label>
          <input type="number" id="surface_m2" value="90" min="20" max="2000" required>
        </div>
        <div class="field">
          <label>Condition (الحالة)</label>
          <select id="condition">
            <option value="New">New (جديد)</option>
            <option value="Renovated">Renovated (مصلوح)</option>
            <option value="Good" selected>Good (مزيان)</option>
            <option value="Needs Renovation">Needs Renovation (خاصو إصلاح)</option>
          </select>
        </div>
        <div class="field">
          <label>Bedrooms (الغرف)</label>
          <input type="number" id="bedrooms" value="2" min="0" max="15" required>
        </div>
        <div class="field">
          <label>Bathrooms (الحمامات)</label>
          <input type="number" id="bathrooms" value="1" min="1" max="10" required>
        </div>
        <div class="field">
          <label>Floor (الطابق - 0 للأرضي/فيلا)</label>
          <input type="number" id="floor" value="2" min="0" max="20" required>
        </div>
      </div>

      <div class="checkboxes">
        <label class="check-item"><input type="checkbox" id="garage" checked> Garage</label>
        <label class="check-item"><input type="checkbox" id="elevator" checked> Elevator</label>
        <label class="check-item"><input type="checkbox" id="furnished"> Furnished</label>
        <label class="check-item"><input type="checkbox" id="terrace" checked> Terrace</label>
      </div>

      <button type="submit">Calculate Estimated Price</button>
    </form>

    <div class="result-box" id="resultBox">
      <div class="result-label">Estimated Market Value</div>
      <div class="result-price" id="priceOutput">0 MAD</div>
      <div class="result-sub" id="pricePerM2Output">0 MAD / m²</div>
      <div class="comparison-pill" id="comparisonOutput"></div>
    </div>
  </div>
</div>

<div class="container">
  <div class="dashboard">
    <h2 class="dash-title">Agadir Market Overview (Average MAD / m²)</h2>
    <p class="dash-sub">Comparison across 12 Agadir neighborhoods based on dataset averages</p>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-title">City Average</div>
        <div class="kpi-val" id="kpiCityAvg">-</div>
        <div class="kpi-foot">Across 12 Zones</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Highest Zone</div>
        <div class="kpi-val" id="kpiTopPrice">-</div>
        <div class="kpi-foot" id="kpiTopName">-</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">Most Affordable</div>
        <div class="kpi-val" id="kpiLowPrice">-</div>
        <div class="kpi-foot" id="kpiLowName">-</div>
      </div>
    </div>

    <div class="chart-list" id="chartContainer"></div>
  </div>
</div>

<script>
let modelData = null;

function renderDashboard(selectedNeighborhood = 'Hay Mohammadi', userPriceM2 = null) {
  if (!modelData || !modelData.neighborhood_stats) return;

  const stats = modelData.neighborhood_stats;
  const entries = Object.entries(stats);
  const maxVal = Math.max(...entries.map(e => e[1]), userPriceM2 || 0);

  // KPIs
  document.getElementById('kpiCityAvg').textContent = Math.round(modelData.city_avg_m2).toLocaleString('en-US') + ' MAD';
  document.getElementById('kpiTopName').textContent = entries[0][0];
  document.getElementById('kpiTopPrice').textContent = Math.round(entries[0][1]).toLocaleString('en-US') + ' MAD';
  const last = entries[entries.length - 1];
  document.getElementById('kpiLowName').textContent = last[0];
  document.getElementById('kpiLowPrice').textContent = Math.round(last[1]).toLocaleString('en-US') + ' MAD';

  // Bar Chart
  const container = document.getElementById('chartContainer');
  container.innerHTML = '';

  if (userPriceM2 !== null) {
    const pct = Math.min(100, (userPriceM2 / maxVal) * 100);
    container.innerHTML += `
      <div class="bar-row active">
        <div class="bar-label">★ Your Property</div>
        <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
        <div class="bar-val">${Math.round(userPriceM2).toLocaleString('en-US')} MAD</div>
      </div>`;
  }

  entries.forEach(([name, avgM2]) => {
    const pct = Math.min(100, (avgM2 / maxVal) * 100);
    const isSelected = name === selectedNeighborhood;
    container.innerHTML += `
      <div class="bar-row ${isSelected ? 'active' : ''}">
        <div class="bar-label">${name}</div>
        <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
        <div class="bar-val">${Math.round(avgM2).toLocaleString('en-US')} MAD</div>
      </div>`;
  });
}

fetch('model_weights.json')
  .then(res => res.json())
  .then(data => {
    modelData = data;
    renderDashboard();
  });

document.getElementById('neighborhood').addEventListener('change', (e) => {
  renderDashboard(e.target.value);
});

document.getElementById('predictForm').addEventListener('submit', (e) => {
  e.preventDefault();
  if (!modelData) return alert('Model is still loading...');

  const selectedNeighborhood = document.getElementById('neighborhood').value;
  const inputs = {
    surface_m2: parseFloat(document.getElementById('surface_m2').value),
    bedrooms: parseInt(document.getElementById('bedrooms').value),
    bathrooms: parseInt(document.getElementById('bathrooms').value),
    floor: parseInt(document.getElementById('floor').value),
    garage: document.getElementById('garage').checked ? 1 : 0,
    elevator: document.getElementById('elevator').checked ? 1 : 0,
    furnished: document.getElementById('furnished').checked ? 1 : 0,
    terrace: document.getElementById('terrace').checked ? 1 : 0,
    ['neighborhood_' + selectedNeighborhood]: 1,
    ['property_type_' + document.getElementById('property_type').value]: 1,
    ['condition_' + document.getElementById('condition').value]: 1
  };

  let predictedPrice = modelData.weights[0];
  modelData.feature_columns.forEach((col, idx) => {
    const val = inputs[col] || 0;
    predictedPrice += val * modelData.weights[idx + 1];
  });

  predictedPrice = Math.max(0, predictedPrice);
  const priceM2 = predictedPrice / inputs.surface_m2;
  const formattedPrice = Math.round(predictedPrice).toLocaleString('en-US') + ' MAD';
  const formattedM2 = Math.round(priceM2).toLocaleString('en-US') + ' MAD / m²';

  document.getElementById('priceOutput').textContent = formattedPrice;
  document.getElementById('pricePerM2Output').textContent = 'Average: ' + formattedM2;

  const zoneAvg = modelData.neighborhood_stats[selectedNeighborhood];
  if (zoneAvg) {
    const diffPct = (((priceM2 - zoneAvg) / zoneAvg) * 100).toFixed(1);
    const sign = diffPct >= 0 ? '+' : '';
    document.getElementById('comparisonOutput').textContent =
      `${sign}${diffPct}% vs ${selectedNeighborhood} average (${Math.round(zoneAvg).toLocaleString('en-US')} MAD/m²)`;
  }

  document.getElementById('resultBox').style.display = 'block';
  renderDashboard(selectedNeighborhood, priceM2);
});
</script>
</body>
</html>
"""

with open('public/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("✅ تم تحديث 'public/' بنجاح وإضافة Market Dashboard & Charts!")