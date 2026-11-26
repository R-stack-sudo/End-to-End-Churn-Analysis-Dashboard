-- Analysis queries on donor_churn.db. Run with:  python sql/run_queries.py  (or: sqlite3 donor_churn.db < sql/analysis_queries.sql)
-- (or paste any query into pd.read_sql). All rates use the actual churn label.
--

.headers on
.mode column

-- 1. Overall churn rate by split. Note the jump from train to test: the split is by join date.
SELECT split, COUNT(*) AS donors, SUM(churn) AS churned, ROUND(100.0 * AVG(churn), 1) AS churn_rate_pct
FROM donors GROUP BY split;

-- 2. Churn by persona and tenure (two-way table). Caution: about 96% of test donors have tenure_category 'Unknown',
--    because the tenure bins were learned on train donors (24-127 months) and test donors joined later (1-23 months).
SELECT persona, tenure_category, COUNT(*) AS donors, ROUND(100.0 * AVG(actual_churn), 1) AS churn_rate_pct
FROM vw_donor_dashboard
GROUP BY persona, tenure_category
HAVING COUNT(*) >= 30
ORDER BY persona, churn_rate_pct DESC;

-- 3. Churn by days since last donation, with each band's lift over the overall rate.
SELECT recency_band, COUNT(*) AS donors,
       ROUND(100.0 * AVG(actual_churn), 1) AS churn_rate_pct,
       ROUND(AVG(actual_churn) / (SELECT AVG(actual_churn) FROM vw_donor_dashboard), 2) AS lift
FROM vw_donor_dashboard
GROUP BY recency_band
ORDER BY MIN(recency_days);

-- 4. Cohorts: churn rate by the year donors joined, plus the change from the previous cohort (window function).
WITH cohort AS (
    SELECT join_year, COUNT(*) AS donors, ROUND(100.0 * AVG(actual_churn), 1) AS churn_rate_pct
    FROM vw_donor_dashboard GROUP BY join_year
)
SELECT join_year, donors, churn_rate_pct,
       ROUND(churn_rate_pct - LAG(churn_rate_pct) OVER (ORDER BY join_year), 1) AS change_vs_prev_year
FROM cohort ORDER BY join_year;

-- 5. Model decile table on the held-out test donors: do higher scores really churn more?
WITH ranked AS (
    SELECT actual_churn, churn_probability,
           NTILE(10) OVER (ORDER BY churn_probability DESC) AS decile
    FROM vw_donor_dashboard WHERE split = 'test'
)
SELECT decile, COUNT(*) AS donors,
       ROUND(AVG(churn_probability), 3) AS avg_score,
       ROUND(100.0 * AVG(actual_churn), 1) AS actual_churn_pct,
       ROUND(100.0 * SUM(SUM(actual_churn)) OVER (ORDER BY decile)
             / SUM(SUM(actual_churn)) OVER (), 1) AS cumulative_churners_captured_pct
FROM ranked GROUP BY decile ORDER BY decile;

-- 6. Confusion matrix and recall on the test donors (the metric the project optimises).
SELECT actual_churn, predicted_churn, COUNT(*) AS donors
FROM vw_donor_dashboard WHERE split = 'test'
GROUP BY actual_churn, predicted_churn ORDER BY actual_churn, predicted_churn;

SELECT ROUND(1.0 * SUM(CASE WHEN predicted_churn = 1 THEN 1 ELSE 0 END) / COUNT(*), 4) AS recall
FROM vw_donor_dashboard WHERE split = 'test' AND actual_churn = 1;

-- 7. Retention call list: the 15 test donors in the High band with the largest expected loss
--    (churn probability x estimated lifetime value). Ranked by score only, never by the actual label.
SELECT donor_id, persona, tenure_category, ROUND(churn_probability, 3) AS churn_probability,
       ROUND(total_donation_value, 0) AS lifetime_value,
       ROUND(churn_probability * total_donation_value, 0) AS expected_loss,
       RANK() OVER (ORDER BY churn_probability * total_donation_value DESC) AS priority_rank
FROM vw_donor_dashboard
WHERE split = 'test' AND risk_band = 'High'
ORDER BY priority_rank
LIMIT 15;

-- 8. Value at stake per risk band on the held-out test donors (the dashboard's summary tile).
SELECT * FROM vw_risk_summary WHERE split = 'test'
ORDER BY CASE risk_band WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;
