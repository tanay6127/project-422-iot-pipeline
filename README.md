# Project 422 — IoT Sensor Data Pipeline Metadata & Lineage

A student-friendly implementation of metadata management, data lineage tracking, workflow orchestration and cloud-pipeline cost monitoring for manufacturing sensor data.

## Dataset

Primary dataset: **AI4I 2020 Predictive Maintenance Dataset**, UCI Machine Learning Repository, DOI: https://doi.org/10.24432/C5HS5C (CC BY 4.0). Official page: https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset

Download it with:

```bash
python src/download_dataset.py
```

This uses `ucimlrepo` to fetch UCI dataset ID 601 and writes `data/raw/ai4i2020.csv`.

The included `data/raw/demo_sensor_data.csv` is a small **synthetic demo file**, not the UCI dataset. Use it to test the pipeline before downloading the full dataset.

## What the MVP does

1. Reads manufacturing sensor data from CSV.
2. Validates required columns, nulls and duplicates.
3. Creates a cleaned output dataset.
4. Stores each pipeline run, dataset metadata, quality metrics, lineage events and estimated processing cost in SQLite.
5. Orchestrates the workflow with Prefect.
6. Displays pipeline runs, data quality, lineage and cost estimates in Streamlit.

## Windows setup (PowerShell or CMD)

Use Python 3.10–3.12 recommended for broad package compatibility.

```bash
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install ucimlrepo
```

If PowerShell blocks activation, use CMD and run `.venv\Scripts\activate.bat`.

## Run the first pipeline (no Kafka required)

```bash
python src/run_pipeline.py
```

Default input is `data/raw/demo_sensor_data.csv`. To use the UCI data:

```bash
python src/download_dataset.py
python src/run_pipeline.py --input data/raw/ai4i2020.csv
```

Run the dashboard:

```bash
streamlit run src/dashboard.py
```

## Prefect orchestration

The same pipeline is wrapped as a Prefect flow:

```bash
python src/prefect_flow.py
```

## Optional Kafka streaming demonstration

Start Kafka:

```bash
docker compose up -d
```

In one terminal:

```bash
python src/kafka_consumer.py
```

In another terminal:

```bash
python src/kafka_producer.py --input data/raw/demo_sensor_data.csv
```

The producer publishes CSV rows as JSON messages to topic `factory-sensors`; the consumer saves received messages to `data/raw/kafka_sensor_events.jsonl`. Run the normal pipeline against a CSV export for lineage and quality tracking. Kafka is an optional streaming extension; the CSV/Prefect MVP works without Docker.

## Project folders

- `data/raw/` — source data
- `data/processed/` — cleaned outputs
- `outputs/` — SQLite metadata database and logs
- `src/` — ingestion, validation, lineage, orchestration and dashboard code

## Cost-monitoring note

The project records an **estimated** processing cost using configurable rates in `src/config.py`. It is a transparent demonstration metric, not an actual cloud-provider bill. For a real cloud deployment, replace the estimate with billing/API telemetry from the selected provider.

## Suggested evaluation

- Input rows vs output rows
- Null and duplicate counts
- Validation status
- Processing duration
- Bytes processed
- Estimated run cost
- Source-to-output lineage records

## Dataset attribution

Matzka, S. (2020). *AI4I 2020 Predictive Maintenance Dataset*. UCI Machine Learning Repository. https://doi.org/10.24432/C5HS5C. Licensed CC BY 4.0.
