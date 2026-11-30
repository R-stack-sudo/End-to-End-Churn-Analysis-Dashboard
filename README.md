# Donor Churn Analysis

End-to-end donor churn project: data generation, EDA, modelling, explainability and a small scoring API.

## What is in the repo

- `DonorChrun.ipynb` - data creation, cleaning, feature engineering and EDA (Phase 1-2).
- `train_donors.csv`, `test_donors.csv` - the datasets used for modelling.
- `phase2_outputs/` - EDA outputs.
- `phase3_outputs/` - model comparison tables, the champion pipeline, SHAP outputs, `flask_app.py` and `phase3_report.md`.

## Data

The donor data is **synthetic**. It was generated in the notebook with donor personas, and the churn label comes from a formula over the generated fields, so model scores show how well the models recover that formula, not how well they predict real donor behaviour.

## SQL layer

The `sql/` folder puts the data in a relational database and scores it back, so the model output can be queried with SQL.

```bash
pip install sqlalchemy pandas scikit-learn joblib
python sql/build_database.py      # CSVs -> donor_churn.db (SQLite) with tables, constraints and views, loaded via SQLAlchemy
python sql/score_donors.py        # pd.read_sql -> champion model -> donor_scores table
python sql/run_queries.py         # 8 analysis queries (window functions, CTEs, NTILE deciles, cohorts)
python sql/export_for_powerbi.py  # views -> powerbi/data/*.csv
```

- `schema.sql`: `donors` (raw), `donor_features` (engineered), `donor_scores` (model output) and the views `vw_donor_dashboard`, `vw_churn_by_segment`, `vw_risk_summary`.
- `analysis_queries.sql`: churn by persona, tenure and recency, yearly cohorts, a model decile table, a confusion matrix, and a ranked retention call list.
- The scoring script reproduces the report's held-out numbers from the database: test recall 0.7734.

Things to know:
- The CSVs have no donor ID, so IDs are assigned on load (train rows first, then test).
- Scores on train donors are in-sample (recall about 0.96 against 0.77 on test); use `split = 'test'` for honest results.
- About 96% of test donors get `tenure_category = 'Unknown'`: the tenure bins come from train donors (24 to 127 months) and test donors joined later (1 to 23 months). This is a side effect of the time-based split.
- The saved pipeline was pickled with scikit-learn 1.9.0; other versions load it with a warning.

## Power BI

The dashboard is `powerbi/churn_dashboard.pbix` (open it in Power BI Desktop, Windows). It has three pages: Overview, Drivers, and Model and actions. The model page is filtered to the test split (1,000 donors; recall 77.34%, precision 86.76%). The data is synthetic. A step-by-step build guide with the DAX measures and page layouts is in `powerbi/POWER_BI_GUIDE.md`.

## Scope

The modelling is Python (pandas, scikit-learn, imbalanced-learn, XGBoost, SHAP, Flask). SQL is used to store, query and serve model output as described above. The Power BI dashboard is in `powerbi/`.

## Results

See `phase3_outputs/phase3_report.md` for the model comparison. Recall is the main metric. Logistic Regression has the highest test recall; the tuned Random Forest is the pipeline saved as the champion.
