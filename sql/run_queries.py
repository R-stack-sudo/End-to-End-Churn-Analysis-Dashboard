"""Run sql/analysis_queries.sql against donor_churn.db and print each result (no sqlite3 CLI needed).

Run from the repository root:  python sql/run_queries.py
"""
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine(f"sqlite:///{ROOT / 'donor_churn.db'}")

text = "\n".join(line for line in (ROOT / "sql" / "analysis_queries.sql").read_text().splitlines()
                 if not line.lstrip().startswith("."))
for i, query in enumerate((q.strip() for q in text.split(";")), start=1):
    body = "\n".join(l for l in query.splitlines() if not l.lstrip().startswith("--")).strip()
    if not body:
        continue
    comment = next((l.lstrip("- ").strip() for l in query.splitlines()
                   if l.lstrip().startswith("-- ") and l.lstrip()[3:4].isdigit()), "")
    print(f"\n### {comment}")
    print(pd.read_sql(body, engine).to_string(index=False))
