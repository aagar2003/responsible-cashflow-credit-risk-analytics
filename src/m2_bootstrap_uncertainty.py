"""Methodology 2 (Section III.B & App. B.3): Stratified paired bootstrap confidence intervals."""
import numpy as np
from sklearn.metrics import roc_auc_score

def paired_bootstrap_auc_delta(y_true, prob_a, prob_b, n_boot: int = 2000, seed: int = 20261214) -> dict:
    rng = np.random.default_rng(seed)
    y = np.asarray(y_true)
    pa = np.asarray(prob_a)
    pb = np.asarray(prob_b)
    pos_idx = np.where(y == 1)[0]
    neg_idx = np.where(y == 0)[0]

    deltas = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        s_pos = rng.choice(pos_idx, size=len(pos_idx), replace=True)
        s_neg = rng.choice(neg_idx, size=len(neg_idx), replace=True)
        idx = np.concatenate([s_pos, s_neg])
        deltas[b] = roc_auc_score(y[idx], pb[idx]) - roc_auc_score(y[idx], pa[idx])

    point = float(roc_auc_score(y, pb) - roc_auc_score(y, pa))
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return {
        "point_delta": point,
        "bootstrap_se": float(deltas.std(ddof=1)),
        "ci_95_low": float(lo),
        "ci_95_high": float(hi),
        "excludes_zero": bool(lo > 0 or hi < 0),
    }
