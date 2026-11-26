-- SQLite schema for the donor churn project.
-- Tables:  donors (raw records), donor_features (engineered features), donor_scores (model output)
-- Views:   vw_donor_dashboard, vw_churn_by_segment, vw_risk_summary  (what the Power BI dashboard reads)

PRAGMA foreign_keys = ON;

DROP VIEW  IF EXISTS vw_risk_summary;
DROP VIEW  IF EXISTS vw_churn_by_segment;
DROP VIEW  IF EXISTS vw_donor_dashboard;
DROP TABLE IF EXISTS donor_scores;
DROP TABLE IF EXISTS donor_features;
DROP TABLE IF EXISTS donors;

-- Raw donor records. Missing values in the CSVs stay NULL here and are imputed in the modelling code.
CREATE TABLE donors (
    donor_id                INTEGER PRIMARY KEY,                    -- assigned on load; the CSVs have no ID column
    split                   TEXT    NOT NULL CHECK (split IN ('train', 'test')),
    join_date               TEXT    NOT NULL,                       -- ISO timestamp
    age                     REAL,
    income                  REAL,
    months_as_donor         REAL,
    donation_frequency      REAL,
    avg_donation_amount     REAL,
    email_open_rate         REAL,
    event_attendance        REAL,
    social_media_engagement REAL,
    recency_days            REAL,
    churn                   INTEGER NOT NULL CHECK (churn IN (0, 1))
);
CREATE INDEX idx_donors_split ON donors (split);

-- Engineered features exactly as the model consumes them (median-imputed, clipped, logged, binned).
CREATE TABLE donor_features (
    donor_id                    INTEGER PRIMARY KEY REFERENCES donors (donor_id),
    age                         REAL,
    income                      REAL,
    months_as_donor             REAL,
    donation_frequency          REAL,
    avg_donation_amount         REAL,
    email_open_rate             REAL,
    event_attendance            REAL,
    social_media_engagement     REAL,
    recency_days                REAL,
    log_income                  REAL,
    log_avg_donation_amount     REAL,
    recency_frequency_ratio     REAL,
    log_recency_frequency_ratio REAL,
    total_donation_value        REAL,
    log_total_donation_value    REAL,
    engagement_score            REAL,
    income_quantile             TEXT,
    tenure_category             TEXT
);

-- Output of the champion model (tuned Random Forest).
CREATE TABLE donor_scores (
    donor_id          INTEGER PRIMARY KEY REFERENCES donors (donor_id),
    churn_probability REAL NOT NULL CHECK (churn_probability BETWEEN 0 AND 1),
    risk_band         TEXT NOT NULL CHECK (risk_band IN ('Low', 'Medium', 'High')),
    model_name        TEXT NOT NULL,
    scored_at         TEXT NOT NULL
);

-- One row per donor: raw fields, persona, engineered segments, score and outcome. Power BI's main table.
CREATE VIEW vw_donor_dashboard AS
SELECT
    d.donor_id,
    d.split,
    substr(d.join_date, 1, 10)                      AS join_date,
    CAST(substr(d.join_date, 1, 4) AS INTEGER)      AS join_year,
    d.age,
    d.income,
    d.months_as_donor,
    d.donation_frequency,
    d.avg_donation_amount,
    d.recency_days,
    -- same rule as assign_persona() in the notebook; NULLs fall through to the ELSE branch like NaN does
    CASE
        WHEN d.age >= 55 AND d.avg_donation_amount <= 150                 THEN 'Loyal Elder'
        WHEN d.age >= 35 AND d.avg_donation_amount >= 100                 THEN 'High-Value Professional'
        WHEN d.age < 30  AND d.social_media_engagement >= 0.6             THEN 'Engaged Youth'
        ELSE 'Lapsing Donor'
    END                                             AS persona,
    f.income_quantile,
    f.tenure_category,
    f.engagement_score,
    f.total_donation_value,
    CASE
        WHEN d.recency_days IS NULL THEN 'Unknown'
        WHEN d.recency_days < 90    THEN '0-89 days'
        WHEN d.recency_days < 180   THEN '90-179 days'
        WHEN d.recency_days < 270   THEN '180-269 days'
        ELSE '270+ days'
    END                                             AS recency_band,
    s.churn_probability,
    s.risk_band,
    d.churn                                         AS actual_churn,
    CASE WHEN s.churn_probability > 0.5 THEN 1 ELSE 0 END AS predicted_churn
FROM donors d
JOIN donor_features f ON f.donor_id = d.donor_id
LEFT JOIN donor_scores s ON s.donor_id = d.donor_id;

-- Churn rate for each segment type (long format: easy to chart in Power BI).
CREATE VIEW vw_churn_by_segment AS
SELECT 'Persona' AS segment_type, persona AS segment, COUNT(*) AS donors,
       SUM(actual_churn) AS churned, ROUND(100.0 * AVG(actual_churn), 1) AS churn_rate_pct
FROM vw_donor_dashboard GROUP BY persona
UNION ALL
SELECT 'Tenure', tenure_category, COUNT(*), SUM(actual_churn), ROUND(100.0 * AVG(actual_churn), 1)
FROM vw_donor_dashboard GROUP BY tenure_category
UNION ALL
SELECT 'Income', income_quantile, COUNT(*), SUM(actual_churn), ROUND(100.0 * AVG(actual_churn), 1)
FROM vw_donor_dashboard GROUP BY income_quantile
UNION ALL
SELECT 'Recency', recency_band, COUNT(*), SUM(actual_churn), ROUND(100.0 * AVG(actual_churn), 1)
FROM vw_donor_dashboard GROUP BY recency_band;

-- Scored donors per split and risk band, with the value at stake. Use the 'test' rows for honest numbers:
-- train donors were seen by the model, so their scores are in-sample.
CREATE VIEW vw_risk_summary AS
SELECT split, risk_band,
       COUNT(*)                                   AS donors,
       ROUND(AVG(churn_probability), 3)           AS avg_churn_probability,
       ROUND(SUM(total_donation_value), 0)        AS lifetime_value_at_stake,
       SUM(actual_churn)                          AS actual_churners
FROM vw_donor_dashboard
WHERE risk_band IS NOT NULL
GROUP BY split, risk_band;
