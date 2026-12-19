import pytest
from src.m4_adverse_action_regb import select_top_adverse_reasons

CATALOG = {
    "net_inflow_after_obligations_ratio": "Insufficient net remaining cash flow",
    "low_balance_days_90d": "Frequent low balances",
    "bureau_credit_score": "Credit score",
}

def test_suppresses_risk_reducing_bureau():
    res = select_top_adverse_reasons({
        "net_inflow_after_obligations_ratio": 0.42,
        "low_balance_days_90d": 0.31,
        "bureau_credit_score": -0.05,
    }, CATALOG, top_k=4)
    assert len(res["disclosed_reasons"]) == 2
    assert "bureau_credit_score" in res["suppressed_risk_reducing_factors"]

def test_rejects_prohibited_feature():
    with pytest.raises(ValueError):
        select_top_adverse_reasons({"race": 0.1}, {"race": "Prohibited"})
