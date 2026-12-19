"""Methodology 2 (Section III): Four-model comparison metrics (AUC, KS, PR-AUC, Brier, ECE)."""
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, roc_curve

def compute_ks(y_true, y_prob) -> float:
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    return float(np.max(tpr - fpr))

def compute_ece(y_true, y_prob, n_bins: int = 10) -> float:
    y_true = np.asarray(y_true)
    y_prob = np.asarray(y_prob)
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        mask = (y_prob >= bins[i]) & (y_prob < bins[i + 1] if i < n_bins - 1 else y_prob <= bins[i + 1])
        if mask.any():
            ece += (mask.sum() / len(y_true)) * abs(y_true[mask].mean() - y_prob[mask].mean())
    return float(ece)

def evaluate_predictions(y_true, y_prob, thin_mask=None) -> dict:
    res = {
        "roc_auc": float(roc_auc_score(y_true, y_prob)),
        "pr_auc": float(average_precision_score(y_true, y_prob)),
        "ks": compute_ks(y_true, y_prob),
        "brier": float(brier_score_loss(y_true, y_prob)),
        "ece": compute_ece(y_true, y_prob),
    }
    if thin_mask is not None:
        m = np.asarray(thin_mask, dtype=bool)
        res["roc_auc_thin"] = float(roc_auc_score(np.asarray(y_true)[m], np.asarray(y_prob)[m]))
        res["roc_auc_thick"] = float(roc_auc_score(np.asarray(y_true)[~m], np.asarray(y_prob)[~m]))
    return res
