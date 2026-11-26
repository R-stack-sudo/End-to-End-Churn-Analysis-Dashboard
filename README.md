# Donor Churn Analysis

End-to-end donor churn project: data generation, EDA, modelling, explainability and a small scoring API.

## What is in the repo

- `DonorChrun.ipynb` - data creation, cleaning, feature engineering and EDA (Phase 1-2).
- `train_donors.csv`, `test_donors.csv` - the datasets used for modelling.
- `phase2_outputs/` - EDA outputs.
- `phase3_outputs/` - model comparison tables, the champion pipeline, SHAP outputs, `flask_app.py` and `phase3_report.md`.

## Data

The donor data is **synthetic**. It was generated in the notebook with donor personas, and the churn label comes from a formula over the generated fields, so model scores show how well the models recover that formula, not how well they predict real donor behaviour.

## Scope

The project is Python only (pandas, scikit-learn, imbalanced-learn, XGBoost, SHAP, Flask). There is no SQL database and no Power BI dashboard in this repository. Loading the data from a SQL source with SQLAlchemy and building a Power BI dashboard on the scored output are planned extensions, not finished work.

## Results

See `phase3_outputs/phase3_report.md` for the model comparison. Recall is the main metric. Logistic Regression has the highest test recall; the tuned Random Forest is the pipeline saved as the champion.
