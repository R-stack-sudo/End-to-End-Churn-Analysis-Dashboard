"""Export the dashboard views to CSV files for Power BI (powerbi/data/).

Run from the repository root after build_database.py and score_donors.py:  python sql/export_for_powerbi.py
"""
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine(f"sqlite:///{ROOT / 'donor_churn.db'}")
out = ROOT / "powerbi" / "data"
out.mkdir(parents=True, exist_ok=True)

for view in ("vw_donor_dashboard", "vw_churn_by_segment", "vw_risk_summary"):
    df = pd.read_sql(f"SELECT * FROM {view}", engine)
    df.to_csv(out / f"{view}.csv", index=False)
    print(f"{view}: {len(df)} rows -> powerbi/data/{view}.csv")
