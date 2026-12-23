from prefect import flow, task
from pipeline import run_pipeline
from config import DEFAULT_INPUT

@task(name="ingest-validate-track-lineage", retries=1, retry_delay_seconds=5)
def execute_pipeline(input_file: str):
    return run_pipeline(input_file)

@flow(name="project-422-manufacturing-iot-pipeline", log_prints=True)
def project_422_flow(input_file: str = str(DEFAULT_INPUT)):
    result = execute_pipeline(input_file)
    print(f"Run status: {result['status']} | rows: {result['input_rows']} → {result['output_rows']}")
    return result

if __name__ == "__main__":
    project_422_flow()
