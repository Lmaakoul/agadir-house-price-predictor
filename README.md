# Agadir House Price Prediction — Data Collection Starter

## 1) Setup
```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Add source exports
Place CSV exports or manually collected permitted data in `data/raw/`.
Name files like:
- `avito_export.csv`
- `mubawab_export.csv`
- `sarout_export.csv`

Expected fields (English names are preferred):
`source, listing_id, listing_url, listing_date, city, neighborhood,
property_type, transaction_type, price_mad, surface_m2, bedrooms,
bathrooms, floor, condition, garage, elevator, furnished, terrace, description`

Aliases supported: `price` -> `price_mad`, `surface` -> `surface_m2`,
`rooms` -> `bedrooms`, `district` -> `neighborhood`, `url` -> `listing_url`.

## 3) Run
```bash
python run_pipeline.py
```
Output: `data/processed/agadir_houses.csv`

## 4) Data quality and research notes
- Keep the original source URL and collection date where permitted.
- Distinguish asking prices from completed-sale prices.
- Do not combine rentals with sales.
- Do not infer missing prices or surfaces.
- Check duplicate listings across platforms.
- Record currency and units consistently (MAD and m²).
- Follow each website's terms, robots/access rules, rate limits, and privacy requirements.
- Do not bypass CAPTCHA, authentication, paywalls, rate limits, or technical controls.
- The included site collectors are safe adapter templates, not functioning scrapers.
  Implement them only against an authorized export/API or pages explicitly permitted
  for automated collection.

## 5) Important modeling warning
Online listings usually provide asking prices, not verified transaction prices.
A model trained on them predicts advertised asking prices. Label the target accordingly
and do not present it as an official market valuation.
