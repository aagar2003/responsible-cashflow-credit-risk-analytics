import pandas as pd
import pytest
from src.m1_cashflow_features import (
    validate_consent_and_completeness,
    enforce_point_in_time_cutoff,
    normalize_transactions,
    classify_recurring_income,
    engineer_cashflow_features,
)


def _sample_txns():
    return pd.DataFrame([
        {"application_id": "A1", "account_id": "ACC1", "txn_id": "T1", "txn_date": "2026-09-01",
         "amount": 2500.0, "direction": "INFLOW", "category": "payroll", "balance_after_txn": 3200.0, "consent_authorized": 1},
        {"application_id": "A1", "account_id": "ACC1", "txn_id": "T2", "txn_date": "2026-09-15",
         "amount": 2500.0, "direction": "INFLOW", "category": "payroll", "balance_after_txn": 4100.0, "consent_authorized": 1},
        {"application_id": "A1", "account_id": "ACC1", "txn_id": "T3", "txn_date": "2026-09-05",
         "amount": 1200.0, "direction": "OUTFLOW", "category": "rent", "balance_after_txn": 2000.0, "consent_authorized": 1},
        {"application_id": "A1", "account_id": "ACC1", "txn_id": "T4", "txn_date": "2026-09-20",
         "amount": 300.0, "direction": "OUTFLOW", "category": "internal_transfer", "balance_after_txn": 3800.0, "consent_authorized": 1},
        {"application_id": "A1", "account_id": "ACC1", "txn_id": "T5", "txn_date": "2026-09-22",
         "amount": 35.0, "direction": "OUTFLOW", "category": "nsf", "balance_after_txn": 80.0, "consent_authorized": 1},
        # Duplicate txn_id should be removed during normalization
        {"application_id": "A1", "account_id": "ACC1", "txn_id": "T1", "txn_date": "2026-09-01",
         "amount": 2500.0, "direction": "INFLOW", "category": "payroll", "balance_after_txn": 3200.0, "consent_authorized": 1},
    ])


def test_consent_and_completeness_pass():
    df = pd.DataFrame({"consent_authorized": [1, 1, 1], "x": [1.0, 2.0, 3.0]})
    res = validate_consent_and_completeness(df, ["x"])
    assert res["passed"] is True


def test_consent_missing_raises():
    df = pd.DataFrame({"consent_authorized": [1, 0], "x": [1.0, 2.0]})
    with pytest.raises(ValueError, match="consent_authorized"):
        validate_consent_and_completeness(df, ["x"])


def test_point_in_time_leakage_guard():
    txns = _sample_txns()
    app_dates = pd.DataFrame({"application_id": ["A1"], "application_date": ["2026-09-10"]})
    with pytest.raises(ValueError, match="leakage"):
        enforce_point_in_time_cutoff(txns, app_dates)


def test_normalize_deduplicates_and_signs():
    norm = normalize_transactions(_sample_txns())
    assert len(norm) == 5
    assert norm.loc[norm["txn_id"] == "T3", "signed_amount"].iloc[0] == -1200.0
    assert bool(norm.loc[norm["txn_id"] == "T4", "is_internal_transfer"].iloc[0]) is True


def test_engineer_all_six_families():
    norm = normalize_transactions(_sample_txns())
    feats = engineer_cashflow_features(norm)
    assert len(feats) == 1
    assert feats.shape[1] == 15  # application_id + 14 features
    row = feats.iloc[0]
    assert row["recurring_payroll_ratio"] == 1.0
    assert row["nsf_overdraft_90d_count"] == 1
    assert row["low_balance_days_90d"] == 1
    assert row["obligation_to_inflow_ratio"] == round(1200.0 / 5000.0, 4)
