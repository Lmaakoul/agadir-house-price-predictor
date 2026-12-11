import re
import pandas as pd
from config import PROCESSED_DIR, OUTPUT_FILE
from schema import COLUMNS

YES_NO = {
    "yes": True, "oui": True, "نعم": True, "true": True, "1": True,
    "no": False, "non": False, "لا": False, "false": False, "0": False,
}

def normalize_bool(value):
    if pd.isna(value):
        return pd.NA
    return YES_NO.get(str(value).strip().lower(), pd.NA)

def clean():
    source = PROCESSED_DIR / "agadir_houses_un_cleaned.csv"
    if not source.exists():
        raise FileNotFoundError(f"{source} not found. Run data_merger.py first.")

    df = pd.read_csv(source)
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    # Keep only sale listings in Agadir; adjust aliases as needed.
    df["city"] = df["city"].astype("string").str.strip()
    df["transaction_type"] = df["transaction_type"].astype("string").str.lower().str.strip()
    sale_values = {"sale", "sell", "vente", "للبيع"}
    df = df[
        df["city"].str.contains("agadir", case=False, na=False)
        & df["transaction_type"].isin(sale_values)
    ].copy()

    for col in ["price_mad", "surface_m2", "bedrooms", "bathrooms", "floor"]:
        df[col] = pd.to_numeric(
            df[col].astype("string").str.replace(r"[^0-9.]", "", regex=True),
            errors="coerce"
        )

    for col in ["garage", "elevator", "furnished", "terrace"]:
        df[col] = df[col].apply(normalize_bool)

    # Remove impossible/invalid records; do not silently guess missing target values.
    df = df[
        df["price_mad"].gt(0)
        & df["surface_m2"].gt(0)
        & df["price_mad"].lt(100_000_000)
        & df["surface_m2"].lt(10_000)
    ].copy()

    # Prefer listing URL as identity; fallback to source + ID.
    has_url = df["listing_url"].notna() & df["listing_url"].astype(str).str.strip().ne("")
    df["_dedupe_key"] = pd.NA
    df.loc[has_url, "_dedupe_key"] = df.loc[has_url, "listing_url"].astype(str).str.strip().str.lower()
    fallback = ~has_url
    df.loc[fallback, "_dedupe_key"] = (
        df.loc[fallback, "source"].astype(str) + ":" +
        df.loc[fallback, "listing_id"].astype(str)
    )
    df = df.drop_duplicates("_dedupe_key", keep="last").drop(columns="_dedupe_key")

    df["price_per_m2"] = df["price_mad"] / df["surface_m2"]
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Clean dataset: {len(df)} rows -> {OUTPUT_FILE}")
    print("Reminder: asking price is not necessarily the final transaction price.")
    return df

if __name__ == "__main__":
    clean()
