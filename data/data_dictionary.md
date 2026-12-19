# Synthetic Data Dictionary

All datasets generated in this repository are **100% synthetic** and contain no consumer PII or proprietary institutional records.

## Appendix B Feature Set (8 Features — `seed = 20261214`)

### Conventional Bureau Features (4)
| Feature | Type | Description |
| :--- | :--- | :--- |
| `thin_file_flag` | int (0/1) | Indicator for thin-file / credit-unscoreable applicant (35% Dev, 40% OOT) |
| `bureau_score` | float | Conventional credit score (imputed/uninformative on thin-file records) |
| `revolving_util_ratio` | float | Revolving credit utilization ratio |
| `delinq_12m_count` | int | Number of 12-month delinquency events |

### Consumer-Permissioned Cash-Flow Features (4)
| Feature | Type | Description |
| :--- | :--- | :--- |
| `net_cash_buffer_days` | float | Available liquidity coverage in days (90-day normalized deposit average) |
| `income_cv` | float | Coefficient of variation of recurring inflows (stability metric) |
| `nsf_overdraft_90d_count` | int | 90-day NSF / overdraft event count (liquidity stress) |
| `discretionary_burn_ratio` | float | Discretionary outflows relative to net inflows |

## Appendix A Cash-Flow Feature Families (14 Attributes across 6 Families)
1. **Income consistency:** deposit frequency, recurring payroll stability, income volatility
2. **Cash-flow capacity:** net inflow after recurring obligations ratio
3. **Liquidity:** average daily balance, low-balance days (< $100)
4. **Obligation burden:** obligation-to-inflow ratio
5. **Financial volatility:** inflow/outflow volatility
6. **Payment behavior:** recurring payment interruptions (6m)
