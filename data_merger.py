import pandas as pd
from config import RAW_DIR, PROCESSED_DIR
from schema import COLUMNS, RENAME_MAP

def load_csv_exports():
    frames = []
    for path in RAW_DIR.glob("*.csv"):
        df = pd.read_csv(path)
        df = df.rename(columns=RENAME_MAP)
        if "source" not in df.columns:
            df["source"] = path.stem.split("_")[0].lower()
        frames.append(df)
    if not frames:
        return pd.DataFrame(columns=COLUMNS)
    return pd.concat(frames, ignore_index=True, sort=False)

def merge():
    df = load_csv_exports()
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA
    df = df[COLUMNS]
    out = PROCESSED_DIR / "agadir_houses_un_cleaned.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"Merged {len(df)} rows -> {out}")
    return df

if __name__ == "__main__":
    merge()
