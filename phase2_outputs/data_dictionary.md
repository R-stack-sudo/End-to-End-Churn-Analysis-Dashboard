| Feature                     | Description                                               |
|:----------------------------|:----------------------------------------------------------|
| join_date                   | Date donor joined (used for splitting, drop for modeling) |
| age                         | Age of the donor in years                                 |
| income                      | Annual income in USD (imputed, clipped)                   |
| months_as_donor             | Months as a donor                                         |
| donation_frequency          | Number of donations per year                              |
| avg_donation_amount         | Average donation amount in USD (clipped)                  |
| email_open_rate             | Rate of opening marketing emails (imputed)                |
| event_attendance            | Number of nonprofit events attended (imputed)             |
| social_media_engagement     | Social media interaction rate                             |
| recency_days                | Days since last donation                                  |
| churn                       | Target variable: 1 if donor churns, 0 otherwise           |
| log_income                  | Log-transformed income                                    |
| log_avg_donation_amount     | Log-transformed average donation amount                   |
| recency_frequency_ratio     | Recency days divided by donation frequency                |
| log_recency_frequency_ratio | Log-transformed recency/frequency ratio                   |
| total_donation_value        | Estimated total lifetime donation value                   |
| log_total_donation_value    | Log-transformed total donation value                      |
| engagement_score            | Composite score of donor engagement                       |
| income_quantile             | Binned income category                                    |
| tenure_category             | Binned tenure category                                    |