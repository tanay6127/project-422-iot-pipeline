from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs"
DB_PATH = OUTPUT_DIR / "lineage.db"
DEFAULT_INPUT = RAW_DIR / "ai4i2020_clean.csv"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Illustrative rates for an academic cost-monitoring metric (not cloud billing).
COST_PER_GB_PROCESSED_USD = 0.02
COST_PER_PIPELINE_MINUTE_USD = 0.001
