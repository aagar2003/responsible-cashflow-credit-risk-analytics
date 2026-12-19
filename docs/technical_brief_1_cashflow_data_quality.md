# Technical Brief 1: Consumer-Permissioned Cash-Flow Data Quality

*Companion Practitioner Checklist for Exhibit 27 (v2.0.0), Section II — Methodology 1*

## 1. Consent & Governance Gate
- [ ] Confirm `consent_authorized == 1` on 100% of ingested records before feature computation.
- [ ] Record consent timestamp, scope, and revocation status in the provenance ledger.

## 2. Point-in-Time & Leakage Prevention
- [ ] Enforce `txn_date <= application_date` on all deposit transactions (`enforce_point_in_time_cutoff`).
- [ ] Exclude post-decision transactions, charge-offs, and account-closure adjustments from underwriting features.

## 3. Transaction Normalization & Deduplication
- [ ] Deduplicate exact `txn_id` entries prior to aggregation.
- [ ] Standardize signed amounts (`INFLOW > 0`, `OUTFLOW < 0`).
- [ ] Flag and exclude internal transfers (`internal_transfer`, `transfer_self`, `savings_sweep`) to avoid double-counting income or inflating obligation ratios.

## 4. Six Cash-Flow Feature Families (14 Attributes)
| Family | Features | Purpose |
| :--- | :--- | :--- |
| **1. Income Consistency** | `deposit_frequency_monthly`, `recurring_payroll_ratio`, `income_cv` | Measures stability and predictability of recurring inflows |
| **2. Cash-Flow Capacity** | `net_inflow_after_obligations_ratio`, `net_cashflow_margin` | Captures residual repayment headroom |
| **3. Liquidity** | `avg_daily_balance`, `low_balance_days_90d`, `net_cash_buffer_days` | Quantifies short-term liquidity cushion |
| **4. Obligation Burden** | `obligation_to_inflow_ratio`, `discretionary_burn_ratio` | Measures fixed vs. discretionary outflow intensity |
| **5. Financial Volatility** | `inflow_volatility`, `outflow_volatility` | Tracks month-to-month cash-flow dispersion |
| **6. Payment Behavior** | `nsf_overdraft_90d_count`, `recurring_payment_interruptions_6m` | Flags acute liquidity stress and returned payments |

## 5. Missingness & Stability Screening
- [ ] Flag any required field with missingness exceeding `5.0%` (`max_missing_rate = 0.05`).
- [ ] Compare feature distributions separately across **thick-file**, **thin-file**, and **unscoreable** segments.
