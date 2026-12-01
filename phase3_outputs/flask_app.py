
import sys

from flask import Flask, request, jsonify
import joblib
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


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


# Also register the class on __main__ so loading works when the app is started through another module
# (for example "gunicorn phase3_outputs.flask_app:app") and not only with "python flask_app.py".
sys.modules["__main__"].CategoryAligner = CategoryAligner

app = Flask(__name__)
model_pipeline = joblib.load("phase3_outputs/champion_model_pipeline.pkl")

expected_features = ['age', 'income', 'months_as_donor', 'donation_frequency', 'avg_donation_amount', 'email_open_rate', 'event_attendance', 'social_media_engagement', 'recency_days', 'log_income', 'log_avg_donation_amount', 'recency_frequency_ratio', 'log_recency_frequency_ratio', 'total_donation_value', 'log_total_donation_value', 'engagement_score', 'income_quantile', 'tenure_category']

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json
        df = pd.DataFrame([data])

        missing_features = [f for f in expected_features if f not in df.columns]
        if missing_features:
            return jsonify({"error": f"Missing features: {missing_features}"}), 400

        df = df[expected_features]

        churn_probability = model_pipeline.predict_proba(df)[:, 1][0]
        risk_level = "High" if churn_probability > 0.5 else "Low"

        return jsonify({
            "churn_probability": float(churn_probability),
            "risk_level": risk_level
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    app.run(debug=True, port=5000)
