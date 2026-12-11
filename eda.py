import pandas as pd

# 1. قراءة البيانات المنظفة
df = pd.read_csv('data/processed/agadir_houses.csv')

print("="*50)
print("📊 ملخص عام للبيانات (Agadir Synthetic Data)")
print("="*50)
print(f"عدد العقارات: {len(df)}")
print(f"متوسط الثمن العام: {df['price_mad'].mean():,.0f} MAD")
print(f"متوسط المساحة: {df['surface_m2'].mean():.1f} m²")
print(f"متوسط ثمن المتر المربع: {df['price_per_m2'].mean():,.0f} MAD/m²\n")

print("="*50)
print("🏘️ توزيع ومتوسط الأثمنة حسب الحي (Neighborhood)")
print("="*50)
neigh_stats = df.groupby('neighborhood').agg(
    count=('price_mad', 'count'),
    avg_price=('price_mad', 'mean'),
    avg_price_m2=('price_per_m2', 'mean')
).sort_values(by='avg_price_m2', ascending=False)
print(neigh_stats.round(0))
print("\n")

print("="*50)
print("🏠 متوسط الأثمنة حسب نوع العقار (Property Type)")
print("="*50)
type_stats = df.groupby('property_type').agg(
    count=('price_mad', 'count'),
    avg_price=('price_mad', 'mean'),
    avg_surface=('surface_m2', 'mean')
)
print(type_stats.round(0))
print("\n")

print("="*50)
print("📈 العلاقة مع الثمن (Correlation)")
print("="*50)
corr = df[['price_mad', 'surface_m2', 'bedrooms', 'bathrooms', 'floor']].corr()['price_mad']
print(corr.sort_values(ascending=False).round(2))