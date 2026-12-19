import numpy as np
from src.m2_model_validation import evaluate_predictions

def test_evaluate_predictions_bounds():
    y = np.array([0, 0, 1, 1])
    p = np.array([0.1, 0.2, 0.8, 0.9])
    res = evaluate_predictions(y, p, thin_mask=[True, False, True, False])
    assert res["roc_auc"] == 1.0
    assert 0.0 <= res["brier"] <= 1.0
