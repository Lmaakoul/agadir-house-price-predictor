import pandas as pd
import numpy as np
import joblib

# 1. قراءة البيانات
df = pd.read_csv('data/processed/agadir_houses.csv')

# 2. تحديد الميزات (Features) والهدف (Target)
cat_cols = ['neighborhood', 'property_type', 'condition']
num_cols = ['surface_m2', 'bedrooms', 'bathrooms', 'floor', 'garage', 'elevator', 'furnished', 'terrace']

# تنظيف الأعمدة الرقمية والمنطقية (تحويل Yes/No أو True/False إلى 1 و 0)
for col in num_cols:
    if df[col].dtype == 'object' or df[col].dtype == 'bool':
        df[col] = df[col].astype(str).str.lower().map({
            'yes': 1, 'true': 1, '1': 1, 'oui': 1,
            'no': 0, 'false': 0, '0': 0, 'non': 0
        }).fillna(0)
    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# تحويل النصوص لأرقام (One-Hot Encoding) باستعمال Pandas
X_df = pd.get_dummies(df[cat_cols + num_cols], columns=cat_cols, drop_first=False, dtype=float)
feature_columns = X_df.columns.tolist()

X = X_df.to_numpy(dtype=np.float64)
y = pd.to_numeric(df['price_mad'], errors='coerce').to_numpy(dtype=np.float64)

# 3. تقسيم البيانات: 80% للتدريب و 20% للاختبار
np.random.seed(42)
indices = np.random.permutation(len(X))
split_idx = int(len(X) * 0.8)

train_idx, test_idx = indices[:split_idx], indices[split_idx:]
X_train, X_test = X[train_idx], X[test_idx]
y_train, y_test = y[train_idx], y[test_idx]

# إضافة عمود الثابت (Bias / Intercept)
X_train_b = np.c_[np.ones((len(X_train), 1), dtype=np.float64), X_train]
X_test_b = np.c_[np.ones((len(X_test), 1), dtype=np.float64), X_test]

# 4. تدريب الموديل (Ridge Regression باستعمال NumPy)
alpha = 10.0
I = np.eye(X_train_b.shape[1], dtype=np.float64)
I[0, 0] = 0
weights, _, _, _ = np.linalg.lstsq(X_train_b.T @ X_train_b + alpha * I, X_train_b.T @ y_train, rcond=None)

# 5. التنبؤ وتقييم الدقة
y_pred = X_test_b @ weights

mae = np.mean(np.abs(y_test - y_pred))
ss_res = np.sum((y_test - y_pred) ** 2)
ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)
r2 = 1 - (ss_res / ss_tot)

print("="*50)
print("🤖 نتائج تدريب وتقييم الموديل (Ridge Regression)")
print("="*50)
print(f"دقة الموديل (R² Score): {r2:.2%}")
print(f"متوسط هامش الخطأ (MAE): {mae:,.0f} MAD")

# 6. حفظ الموديل الجاهز للاستعمال
model_data = {
    'weights': weights,
    'feature_columns': feature_columns,
    'cat_cols': cat_cols,
    'num_cols': num_cols
}
joblib.dump(model_data, 'agadir_price_model.pkl')
print("\n✅ تم حفظ الموديل بنجاح في ملف: agadir_price_model.pkl")