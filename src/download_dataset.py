from pathlib import Path
import pandas as pd
from ucimlrepo import fetch_ucirepo
from config import RAW_DIR

if __name__ == "__main__":
    print("Fetching UCI AI4I 2020 dataset (ID 601)...")
    ds = fetch_ucirepo(id=601)
    data = pd.concat([ds.data.features, ds.data.targets], axis=1)
    out = RAW_DIR / "ai4i2020.csv"
    data.to_csv(out, index=False)
    print(f"Saved {len(data)} rows and {len(data.columns)} columns to {out}")
    print("Dataset citation: Matzka (2020), UCI ML Repository, DOI 10.24432/C5HS5C, CC BY 4.0")
