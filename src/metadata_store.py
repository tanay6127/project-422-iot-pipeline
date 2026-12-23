import sqlite3
from datetime import datetime, timezone
from config import DB_PATH


def connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS pipeline_runs (
            run_id TEXT PRIMARY KEY, started_at TEXT, finished_at TEXT,
            source_file TEXT, output_file TEXT, status TEXT,
            input_rows INTEGER, output_rows INTEGER, null_cells INTEGER,
            duplicate_rows INTEGER, bytes_processed INTEGER,
            duration_seconds REAL, estimated_cost_usd REAL, message TEXT
        );
        CREATE TABLE IF NOT EXISTS dataset_metadata (
            dataset_id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT,
            dataset_name TEXT, file_path TEXT, row_count INTEGER,
            column_count INTEGER, columns_json TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS lineage_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT,
            source_name TEXT, target_name TEXT, operation TEXT,
            event_time TEXT, details TEXT
        );
        """)


def record_run(run):
    with connect() as con:
        con.execute("""INSERT OR REPLACE INTO pipeline_runs VALUES
        (:run_id,:started_at,:finished_at,:source_file,:output_file,:status,
         :input_rows,:output_rows,:null_cells,:duplicate_rows,:bytes_processed,
         :duration_seconds,:estimated_cost_usd,:message)""", run)


def record_dataset(run_id, name, path, rows, cols, columns):
    import json
    with connect() as con:
        con.execute("""INSERT INTO dataset_metadata
        (run_id,dataset_name,file_path,row_count,column_count,columns_json,created_at)
        VALUES (?,?,?,?,?,?,?)""", (run_id,name,str(path),rows,cols,json.dumps(columns),datetime.now(timezone.utc).isoformat()))


def record_lineage(run_id, source, target, operation, details):
    with connect() as con:
        con.execute("""INSERT INTO lineage_events
        (run_id,source_name,target_name,operation,event_time,details)
        VALUES (?,?,?,?,?,?)""", (run_id,source,target,operation,datetime.now(timezone.utc).isoformat(),details))
