# Building the Power BI dashboard

The `.pbix` file is **not** in this repository: it is built in Power BI Desktop from the exports below. Follow this guide to build it (about one to two hours).

## 1. Get the data

```bash
python sql/build_database.py      # CSVs -> donor_churn.db (SQLite, via SQLAlchemy)
python sql/score_donors.py        # champion model -> donor_scores table
python sql/export_for_powerbi.py  # views -> powerbi/data/*.csv
```

In Power BI Desktop: **Get data > Text/CSV**, load the three files in `powerbi/data/`. (Alternative: connect straight to the SQLite file through an SQLite ODBC driver; the CSV route needs no driver.)

| Table in Power BI | Source | Use |
|---|---|---|
| `Donors` | `vw_donor_dashboard.csv` | one row per donor; all visuals |
| `Segments` | `vw_churn_by_segment.csv` | ready-made churn rate by persona, tenure, income, recency |
| `RiskSummary` | `vw_risk_summary.csv` | donors and value per risk band, by split |

No relationships are needed; the three tables are independent. Set `Donors[risk_band]` to sort by a helper column (High = 1, Medium = 2, Low = 3) so bands appear in order.

## 2. DAX measures (create on the `Donors` table)

```DAX
Total Donors = COUNTROWS ( Donors )

Churned Donors = CALCULATE ( COUNTROWS ( Donors ), Donors[actual_churn] = 1 )

Churn Rate = DIVIDE ( [Churned Donors], [Total Donors] )

Overall Churn Rate = CALCULATE ( [Churn Rate], ALL ( Donors ) )

Churn Lift = DIVIDE ( [Churn Rate], [Overall Churn Rate] )

High Risk Donors = CALCULATE ( COUNTROWS ( Donors ), Donors[risk_band] = "High" )

Avg Churn Probability = AVERAGE ( Donors[churn_probability] )

Expected Loss = SUMX ( Donors, Donors[churn_probability] * Donors[total_donation_value] )

Value at Stake (High Risk) =
CALCULATE ( SUM ( Donors[total_donation_value] ), Donors[risk_band] = "High" )

Recall =
DIVIDE (
    CALCULATE ( COUNTROWS ( Donors ), Donors[actual_churn] = 1, Donors[predicted_churn] = 1 ),
    [Churned Donors]
)

Precision =
DIVIDE (
    CALCULATE ( COUNTROWS ( Donors ), Donors[actual_churn] = 1, Donors[predicted_churn] = 1 ),
    CALCULATE ( COUNTROWS ( Donors ), Donors[predicted_churn] = 1 )
)
```

## 3. Pages

**Page 1 - Overview.** Cards: Total Donors, Churn Rate, High Risk Donors, Value at Stake (High Risk). Bar chart: Churn Rate by `persona`. Line chart: Churn Rate by `join_year` (cohorts). Slicers: `split`, `persona`.

**Page 2 - Drivers.** Churn Rate by `recency_band`, `tenure_category`, `income_quantile` (three bar charts, or one chart from `Segments` with `segment_type` as a slicer). Add Churn Lift as a tooltip.

**Page 3 - Model and action list.** Cards: Recall, Precision. Donut or column chart of donors by `risk_band`. A table of the highest-risk donors sorted by Expected Loss, with a Top N filter (15) on `donor_id`. Set the `split` slicer to **test** on this page.

## 4. Things to get right

- **Filter the model page to `split = test`.** Train donors were seen by the model, so their scores are in-sample (train recall is about 0.96 against 0.77 on test) and would flatter the dashboard.
- **Tenure on the test split is almost all "Unknown".** The tenure bins were learned from training donors (24 to 127 months), but test donors joined later (1 to 23 months), so 962 of 1,000 test donors fall outside the bins. Tell the audience, or use `months_as_donor` directly in test-split visuals.
- **The data is synthetic.** Say so on the dashboard (a text box on page 1).
- The Medium band (probability 0.3 to 0.5) is a dashboard choice; the High cut-off of 0.5 matches `flask_app.py`.
