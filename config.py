from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
LOG_DIR = ROOT / "logs"

for folder in (RAW_DIR, PROCESSED_DIR, LOG_DIR):
    folder.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = PROCESSED_DIR / "agadir_houses.csv"

# Start with manual/exported CSV imports. Set to True only after checking
# the source site's terms and confirming automated access is permitted.
ENABLE_NETWORK_COLLECTORS = False
REQUEST_TIMEOUT = 20
USER_AGENT = "AgadirHousePriceResearch/1.0 (educational project; contact: replace-with-your-email)"
