import pandas as pd
import numpy as np
import joblib

# 1. تحميل الموديل المدرب
model_data = joblib.load('agadir_price_model.pkl')
weights = model_data['weights']
feature_columns = model_data['feature_columns']
cat_cols = model_data['cat_cols']
num_cols = model_data['num_cols']

def predict_house_price(house_details):
    df_input = pd.DataFrame([house_details])
    df_encoded = pd.get_dummies(df_input, columns=cat_cols, dtype=float)
    
    for col in feature_columns:
        if col not in df_encoded.columns:
            df_encoded[col] = 0.0
            
    df_encoded = df_encoded[feature_columns]
    X_input = np.c_[np.ones((1, 1), dtype=np.float64), df_encoded.to_numpy(dtype=np.float64)]
    predicted_price = (X_input @ weights)[0]
    
    return max(0, predicted_price)

# أمثلة للتجربة
apt_mohammadi = {
    'neighborhood': 'Hay Mohammadi', 'property_type': 'Apartment',
    'surface_m2': 85, 'bedrooms': 2, 'bathrooms': 1, 'floor': 3,
    'condition': 'Good', 'garage': 1, 'elevator': 1, 'furnished': 0, 'terrace': 1
}

apt_founty = {
    'neighborhood': 'Founty', 'property_type': 'Apartment',
    'surface_m2': 120, 'bedrooms': 3, 'bathrooms': 2, 'floor': 2,
    'condition': 'New', 'garage': 1, 'elevator': 1, 'furnished': 1, 'terrace': 1
}

villa_suisse = {
    'neighborhood': 'Cité Suisse', 'property_type': 'Villa',
    'surface_m2': 320, 'bedrooms': 5, 'bathrooms': 4, 'floor': 0,
    'condition': 'Renovated', 'garage': 1, 'elevator': 0, 'furnished': 0, 'terrace': 1
}

print("="*55)
print("🔮 توقعات الموديل لأثمنة العقار في أكادير (تجريبي)")
print("="*55)
print(f"1. شقة 85m² في Hay Mohammadi : {predict_house_price(apt_mohammadi):,.0f} MAD")
print(f"2. شقة 120m² جديدة في Founty  : {predict_house_price(apt_founty):,.0f} MAD")
print(f"3. فيلا 320m² في Cité Suisse : {predict_house_price(villa_suisse):,.0f} MAD")
print("="*55)