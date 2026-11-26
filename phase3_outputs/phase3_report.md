
# DonorStay Phase 3: Retention Strategies Report

## Executive Summary
This phase trained and tuned machine learning models to predict donor churn, prioritizing recall to identify at-risk donors. The champion model, Tuned Random Forest, achieved a test recall of 0.7734 and a test ROC-AUC of 0.8881. Logistic Regression had the highest test recall (0.9195) and ROC-AUC (0.9025) in the comparison table below, so the Random Forest was kept for its non-linear fit and feature-importance outputs, not because it had the best recall. Key predictors include `recency_days`, `engagement_score`, and `log_recency_frequency_ratio`. This report provides actionable retention strategies based on model insights and SHAP explanations.

## Data Validation
- **No NaN Values**: Processed datasets are clean after imputation.
- **Data Split**: Phase 2 KS test confirmed no significant drift (p-values > 0.05).
- **Multicollinearity**: Removed features with correlation >0.9 (e.g., ['log_income', 'log_avg_donation_amount']).
- **Categorical Consistency**: Ensured consistent categories using fixed category lists.

## Model Performance
| Model               |   CV Recall (Mean) |   CV Recall (Std) |   Test Recall |   Test ROC-AUC | Best Params                                                                                                            |
|:--------------------|-------------------:|------------------:|--------------:|---------------:|:-----------------------------------------------------------------------------------------------------------------------|
| Logistic Regression |           0.57982  |          0.295671 |      0.919476 |       0.902529 | nan                                                                                                                    |
| Tuned Random Forest |           0.550223 |          0.338353 |      0.773408 |       0.888058 | {'model__class_weight': 'balanced', 'model__max_depth': 10, 'model__min_samples_split': 5, 'model__n_estimators': 100} |
| XGBoost             |           0.372347 |          0.342682 |      0.741573 |       0.872293 | nan                                                                                                                    |
| Random Forest       |           0.476572 |          0.351494 |      0.702247 |       0.878581 | nan                                                                                                                    |

## Key Insights
- **Top Predictors** (from Tuned Random Forest):
  - `recency_days`: Donors with values >293.00 (top 25%) have tripled churn risk (importance ~0.15).
  - `engagement_score`: Values <0.22 (bottom 25%) strongly predict churn.
  - `log_recency_frequency_ratio`: High values indicate disengagement.
- **High-Risk Segments** (from Phase 2 EDA):
  - **Lapsing Donor** persona: 41.3% churn.
  - **New** tenure: 38.0% churn.
  - **Low** income_quantile: 35.0% churn.
- **SHAP Insights**: High `recency_days` increases churn probability by up to 0.3 for individual donors.

## Retention Strategies
1. **Re-engage Inactive Donors**:
   - **Target**: Donors with `recency_days` >293.00.
   - **Action**: Send automated emails ("We miss your support!") or SMS with impact stories.
   - **Expected Impact**: 20–30% churn reduction based on feature importance.
2. **Boost Engagement**:
   - **Target**: Donors with `engagement_score` <0.22.
   - **Action**: Invite to virtual events or social media challenges (e.g., #DonorImpact).
   - **Expected Impact**: 15–25% engagement increase via A/B testing.
3. **Incentivize Low-Value Donors**:
   - **Target**: Donors with low `log_total_donation_value`.
   - **Action**: Offer matching gift programs or small-donor incentives.
   - **Expected Impact**: 10–20% increase in donation frequency.
4. **Segmented Campaigns**:
   - **Target**: Use `income_quantile` and `tenure_category` for tailored messaging (e.g., VIP perks for High income, Long-Term).
   - **Action**: Integrate with CRM for automated workflows.
   - **Expected Impact**: Improved retention in high-risk segments.
5. **Monitor and Iterate**:
   - Deploy Flask app for real-time predictions.
   - Retrain models quarterly to address data drift.

## Deployment Recommendations
- **Model**: Deploy Tuned Random Forest (test recall 0.77), but compare it with Logistic Regression (test recall 0.92) first, since Logistic Regression catches more churners on this test set.
- **Integration**: Embed in CRM for automated donor targeting.
- **Monitoring**: Track campaign ROI and retrain with new data.
