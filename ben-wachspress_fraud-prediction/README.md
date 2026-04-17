# Fraud Prediction Pipeline

**Author:** Ben Wachspress  
**Date:** 2026-04-17

## What It Does

End-to-end ML pipeline for credit card fraud detection. Covers data ingestion, preprocessing, feature engineering, model training, evaluation, and a FastAPI serving endpoint.

**Results on the ULB Credit Card Fraud dataset (284k real transactions):**

| Model | PR-AUC | ROC-AUC | F1 |
|---|---|---|---|
| XGBoost | 0.948 | 0.982 | 0.931 |
| LightGBM | 0.947 | 0.987 | 0.933 |

## How to Run

```bash
# Install dependencies
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# macOS only — required for XGBoost
brew install libomp

# Download the dataset (ULB Credit Card Fraud, public/OpenML)
curl -L "https://data.openml.org/datasets/0000/1597/dataset_1597.pq" \
     -o data/raw/creditcard.parquet

# Run the full end-to-end demo (~2 min)
python scripts/run_creditcard.py

# Or open the walkthrough notebook
jupyter notebook notebooks/new_dataset_walkthrough.ipynb

# Start the inference API
uvicorn src.serving.app:app --reload
```

## Project Structure

```
├── src/
│   ├── data/        # Ingest, preprocess, SMOTE
│   ├── features/    # Velocity windows, time features
│   ├── models/      # XGBoost/LightGBM + Optuna tuning + MLflow
│   ├── evaluation/  # PR-AUC, ROC-AUC, threshold optimisation
│   └── serving/     # FastAPI inference endpoint
├── scripts/
│   ├── run_creditcard.py          # End-to-end demo (~2 min)
│   └── run_pipeline.py            # Generic YAML-driven runner
├── notebooks/
│   └── new_dataset_walkthrough.ipynb  # Guide for applying to new data
├── configs/
│   ├── pipeline.yaml              # Generic config template
│   └── creditcard.yaml            # ULB dataset config
└── tests/
```

## How Claude Was Used

Built entirely with Claude Code (claude-code CLI). Claude scaffolded the full project structure, wrote all pipeline modules, debugged dependency issues (OpenMP, setuptools backend, SMOTE API changes), downloaded and adapted a real public dataset, tuned the script to run in under 2 minutes, and authored the Jupyter walkthrough notebook.

## Notes

- The dataset is downloaded separately — not committed due to size (70 MB Parquet)
- SMOTE is applied only to the training split to prevent leakage
- PR-AUC is the primary metric (more meaningful than accuracy under 0.17% fraud rate)
- The FastAPI endpoint loads saved artifacts from `models/` — run the training script first
