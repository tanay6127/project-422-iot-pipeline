from pipeline import run_pipeline
import argparse, json

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Run the Project 422 data pipeline")
    p.add_argument("--input", default=None)
    a = p.parse_args()
    print(json.dumps(run_pipeline(a.input) if a.input else run_pipeline(), indent=2))
