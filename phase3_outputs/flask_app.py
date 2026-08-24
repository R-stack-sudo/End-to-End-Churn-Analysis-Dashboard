
from flask import Flask, request, jsonify
import joblib
import pandas as pd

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
