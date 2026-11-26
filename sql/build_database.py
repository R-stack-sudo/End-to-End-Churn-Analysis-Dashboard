"""Build donor_churn.db (SQLite) from the project CSVs and load them with SQLAlchemy.

Run from the repository root:  python sql/build_database.py
"""
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "donor_churn.db"
engine = create_engine(f"sqlite:///{DB_PATH}")

RAW = {"train": ROOT / "train_donors.csv", "test": ROOT / "test_donors.csv"}
PROCESSED = {
    "train": ROOT / "phase2_outputs" / "train_donors_processed_median.csv",
    "test": ROOT / "phase2_outputs" / "test_donors_processed_median.csv",
}
FEATURE_COLS = [
    "age", "income", "months_as_donor", "donation_frequency", "avg_donation_amount", "email_open_rate",
    "event_attendance", "social_media_engagement", "recency_days", "log_income", "log_avg_donation_amount",
    "recency_frequency_ratio", "log_recency_frequency_ratio", "total_donation_value",
    "log_total_donation_value", "engagement_score", "income_quantile", "tenure_category",
]

# 1. Create tables and views
with engine.begin() as conn:
    for statement in (ROOT / "sql" / "schema.sql").read_text().split(";\n"):
        if statement.strip():
            conn.exec_driver_sql(statement)

# 2. Load raw and engineered rows. The CSVs have no ID, so IDs follow file order: train first, then test.
raw_parts, feat_parts, next_id = [], [], 1
for split in ("train", "test"):
    raw = pd.read_csv(RAW[split])
    feat = pd.read_csv(PROCESSED[split])
    assert len(raw) == len(feat), f"{split}: raw and processed row counts differ"
    assert (raw["join_date"] == feat["join_date"]).all(), f"{split}: raw and processed rows are not aligned"
    ids = range(next_id, next_id + len(raw))
    next_id += len(raw)
    raw.insert(0, "donor_id", ids)
    raw.insert(1, "split", split)
    feat = feat[FEATURE_COLS].copy()
    feat.insert(0, "donor_id", ids)
    raw_parts.append(raw)
    feat_parts.append(feat)

donors = pd.concat(raw_parts, ignore_index=True)
features = pd.concat(feat_parts, ignore_index=True)
donors.to_sql("donors", engine, if_exists="append", index=False)
features.to_sql("donor_features", engine, if_exists="append", index=False)

with engine.connect() as conn:
    n = conn.execute(text("SELECT split, COUNT(*), ROUND(AVG(churn), 3) FROM donors GROUP BY split")).fetchall()
print(f"Built {DB_PATH.name}:", [tuple(r) for r in n])
