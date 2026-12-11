import json
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
import pandas as pd
import numpy as np
import joblib

# 1. تحميل الموديل المدرب
model_data = joblib.load('agadir_price_model.pkl')
weights = model_data['weights']
feature_columns = model_data['feature_columns']
cat_cols = model_data['cat_cols']

def predict_price(details):
    df_input = pd.DataFrame([details])
    df_encoded = pd.get_dummies(df_input, columns=cat_cols, dtype=float)
    for col in feature_columns:
        if col not in df_encoded.columns:
            df_encoded[col] = 0.0
    df_encoded = df_encoded[feature_columns]
    X_input = np.c_[np.ones((1, 1), dtype=np.float64), df_encoded.to_numpy(dtype=np.float64)]
    pred = (X_input @ weights)[0]
    return max(0, float(pred))

# 2. واجهة HTML + CSS + JS مدمجة
HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Agadir Real Estate AI Predictor</title>
<style>
  :root {
    --primary: #190B60;
    --accent: #0066FF;
    --cyan: #18C9D6;
    --bg: #F4F7FB;
    --card: #FFFFFF;
    --text: #1E293B;
  }
  * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
  body { background: var(--bg); color: var(--text); margin: 0; padding: 20px; display: flex; justify-content: center; }
  .container { max-width: 720px; width: 100%; background: var(--card); border-radius: 16px; box-shadow: 0 10px 30px rgba(25, 11, 96, 0.08); overflow: hidden; }
  .header { background: linear-gradient(135deg, var(--primary), var(--accent)); color: white; padding: 28px 32px; }
  .header h1 { margin: 0; font-size: 24px; letter-spacing: 0.3px; }
  .header p { margin: 6px 0 0; opacity: 0.85; font-size: 14px; }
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
  .result-price { font-size: 32px; font-weight: 800; color: var(--primary); margin: 8px 0 4px; }
  .result-sub { font-size: 13px; color: #475569; }
  @media (max-width: 600px) { .grid { grid-template-columns: 1fr; } .checkboxes { grid-template-columns: repeat(2, 1fr); } }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Agadir House Price Predictor</h1>
    <p>AI Real Estate Valuation Model (Synthetic Prototype)</p>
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
    </div>
  </div>
</div>

<script>
document.getElementById('predictForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = {
    neighborhood: document.getElementById('neighborhood').value,
    property_type: document.getElementById('property_type').value,
    surface_m2: parseFloat(document.getElementById('surface_m2').value),
    condition: document.getElementById('condition').value,
    bedrooms: parseInt(document.getElementById('bedrooms').value),
    bathrooms: parseInt(document.getElementById('bathrooms').value),
    floor: parseInt(document.getElementById('floor').value),
    garage: document.getElementById('garage').checked ? 1 : 0,
    elevator: document.getElementById('elevator').checked ? 1 : 0,
    furnished: document.getElementById('furnished').checked ? 1 : 0,
    terrace: document.getElementById('terrace').checked ? 1 : 0
  };

  const res = await fetch('/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const data = await res.json();
  
  const formattedPrice = Math.round(data.price).toLocaleString('en-US') + ' MAD';
  const priceM2 = Math.round(data.price / payload.surface_m2).toLocaleString('en-US') + ' MAD / m²';
  
  document.getElementById('priceOutput').textContent = formattedPrice;
  document.getElementById('pricePerM2Output').textContent = 'Average: ' + priceM2;
  document.getElementById('resultBox').style.display = 'block';
});
</script>
</body>
</html>
"""

class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode('utf-8'))

    def do_POST(self):
        if self.path == '/predict':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            details = json.loads(post_data.decode('utf-8'))
            price = predict_price(details)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'price': price}).encode('utf-8'))

    def log_message(self, format, *args):
        pass

if __name__ == '__main__':
    PORT = 8000
    url = f"http://localhost:{PORT}"
    print("="*50)
    print(f"🚀 Web App خدامة دابا على الرابط: {url}")
    print("🛑 باش توقف السيرفر، ضغط على Ctrl + C فـ CMD")
    print("="*50)
    webbrowser.open(url)
    HTTPServer(('localhost', PORT), RequestHandler).serve_forever()