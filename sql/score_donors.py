"""Score every donor with the saved champion model and write the result back to SQL.

Reads engineered features with pd.read_sql, applies phase3_outputs/champion_model_pipeline.pkl,
and writes donor_scores. Run after build_database.py:  python sql/score_donors.py
"""
import datetime as dt
from pathlib import Path

import joblib
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine(f"sqlite:///{ROOT / 'donor_churn.db'}")

FEATURES = [
    "age", "income", "months_as_donor", "donation_frequency", "avg_donation_amount", "email_open_rate",
    "event_attendance", "social_media_engagement", "recency_days", "log_income", "log_avg_donation_amount",
    "recency_frequency_ratio", "log_recency_frequency_ratio", "total_donation_value",
    "log_total_donation_value", "engagement_score", "income_quantile", "tenure_category",
]


# The saved pipeline was pickled from the notebook, so this class must exist (as __main__.CategoryAligner)
# when it is loaded. It is a copy of the class defined in DonorChrun.ipynb.
class CategoryAligner(BaseEstimator, TransformerMixin):
    def __init__(self, columns, fixed_categories):
        self.columns = columns
        self.fixed_categories = fixed_categories

    def fit(self, X, y=None):
        return self

    def transform(self, X, y=None):
        X_copy = X.copy()
        for col in self.columns:
            X_copy[col] = X_copy[col].astype(str)
            X_copy[col] = X_copy[col].apply(lambda x: x if x in self.fixed_categories[col] else "Unknown")
            X_copy[col] = pd.Categorical(X_copy[col], categories=self.fixed_categories[col], ordered=True)
        return X_copy

    def get_feature_names_out(self, input_features=None):
        return self.columns if input_features is None else input_features


def risk_band(p: float) -> str:
    # High uses the same 0.5 cut-off as flask_app.py; the Medium band (0.3-0.5) is a choice made for the dashboard.
    return "High" if p > 0.5 else ("Medium" if p >= 0.3 else "Low")


if __name__ == "__main__":
    model = joblib.load(ROOT / "phase3_outputs" / "champion_model_pipeline.pkl")
    features = pd.read_sql("SELECT * FROM donor_features ORDER BY donor_id", engine)
    proba = model.predict_proba(features[FEATURES])[:, 1]

    scores = pd.DataFrame({
        "donor_id": features["donor_id"],
        "churn_probability": proba,
        "risk_band": [risk_band(p) for p in proba],
        "model_name": "Tuned Random Forest",
        "scored_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
    })
    with engine.begin() as conn:
        conn.exec_driver_sql("DELETE FROM donor_scores")
    scores.to_sql("donor_scores", engine, if_exists="append", index=False)

    check = pd.read_sql(
        "SELECT split, COUNT(*) AS donors, "
        "ROUND(1.0 * SUM(CASE WHEN actual_churn = 1 AND predicted_churn = 1 THEN 1 ELSE 0 END) / SUM(actual_churn), 4) AS recall "
        "FROM vw_donor_dashboard GROUP BY split", engine)
    print(check.to_string(index=False))
