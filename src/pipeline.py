import argparse, json, time, uuid
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from config import DEFAULT_INPUT, PROCESSED_DIR, COST_PER_GB_PROCESSED_USD, COST_PER_PIPELINE_MINUTE_USD
from metadata_store import init_db, record_run, record_dataset, record_lineage

ALIASES = {
    "air temperature": "air_temperature",
    "process temperature": "process_temperature",
    "rotational speed": "rotational_speed",
    "machine failure": "machine_failure",
    "product id": "product_id",
    "tool wear": "tool_wear",
}
REQUIRED_ANY = {"air_temperature", "process_temperature", "rotational_speed", "torque", "tool_wear"}


def normalize_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().lower().replace("_", " ") for c in df.columns]
    df = df.rename(columns=ALIASES)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    return df


def run_pipeline(input_path=DEFAULT_INPUT):
    input_path = Path(input_path).resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")
    init_db()
    run_id = str(uuid.uuid4())
    started = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()
    status, message = "SUCCESS", "Pipeline completed"
    input_rows = output_rows = null_cells = duplicate_rows = 0
    try:
        df = pd.read_csv(input_path)
        input_rows = len(df)
        df = normalize_columns(df)
        missing = sorted(REQUIRED_ANY - set(df.columns))
        if missing:
            raise ValueError(f"Missing required sensor columns: {missing}")
        null_cells = int(df.isna().sum().sum())
        duplicate_rows = int(df.duplicated().sum())
        cleaned = df.drop_duplicates().copy()
        cleaned = cleaned.dropna(subset=list(REQUIRED_ANY))
        output_rows = len(cleaned)
        if output_rows == 0:
            raise ValueError("No valid rows remain after cleaning")
        output_path = PROCESSED_DIR / f"cleaned_{run_id[:8]}.csv"
        cleaned.to_csv(output_path, index=False)
        duration = time.perf_counter() - t0
        bytes_processed = input_path.stat().st_size
        cost = (bytes_processed / (1024**3) * COST_PER_GB_PROCESSED_USD) + (duration / 60 * COST_PER_PIPELINE_MINUTE_USD)
        record_dataset(run_id, input_path.stem, input_path, input_rows, df.shape[1], list(df.columns))
        record_dataset(run_id, output_path.stem, output_path, output_rows, cleaned.shape[1], list(cleaned.columns))
        record_lineage(run_id, input_path.name, output_path.name, "read → normalize → validate → deduplicate → drop missing → write", json.dumps({"input_rows":input_rows,"output_rows":output_rows,"null_cells":null_cells,"duplicate_rows":duplicate_rows}))
        record_run({"run_id":run_id,"started_at":started,"finished_at":datetime.now(timezone.utc).isoformat(),"source_file":str(input_path),"output_file":str(output_path),"status":status,"input_rows":input_rows,"output_rows":output_rows,"null_cells":null_cells,"duplicate_rows":duplicate_rows,"bytes_processed":bytes_processed,"duration_seconds":round(duration,4),"estimated_cost_usd":round(cost,8),"message":message})
        return {"run_id":run_id,"status":status,"input_rows":input_rows,"output_rows":output_rows,"null_cells":null_cells,"duplicate_rows":duplicate_rows,"output_file":str(output_path),"duration_seconds":round(duration,4),"estimated_cost_usd":round(cost,8)}
    except Exception as exc:
        duration = time.perf_counter() - t0
        record_run({"run_id":run_id,"started_at":started,"finished_at":datetime.now(timezone.utc).isoformat(),"source_file":str(input_path),"output_file":"","status":"FAILED","input_rows":input_rows,"output_rows":output_rows,"null_cells":null_cells,"duplicate_rows":duplicate_rows,"bytes_processed":input_path.stat().st_size if input_path.exists() else 0,"duration_seconds":round(duration,4),"estimated_cost_usd":0,"message":str(exc)})
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="Path to source sensor CSV")
    args = parser.parse_args()
    print(json.dumps(run_pipeline(args.input), indent=2))
