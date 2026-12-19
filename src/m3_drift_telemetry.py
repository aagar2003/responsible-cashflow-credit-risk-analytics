"""Methodology 3 (Section IV): Fixed-bin PSI/CSI calculation and governance escalation routing."""
import numpy as np

def calculate_psi(expected, actual, n_bins: int = 10, eps: float = 1e-6) -> float:
    expected = np.asarray(expected, dtype=float)
    actual = np.asarray(actual, dtype=float)
    quantiles = np.linspace(0, 100, n_bins + 1)
    edges = np.percentile(expected, quantiles)
    edges[0] = -np.inf
    edges[-1] = np.inf
    # Deduplicate identical edges if discrete values dominate
    edges = np.unique(edges)
    exp_counts, _ = np.histogram(expected, bins=edges)
    act_counts, _ = np.histogram(actual, bins=edges)
    exp_pct = np.clip(exp_counts / max(len(expected), 1), eps, 1.0)
    act_pct = np.clip(act_counts / max(len(actual), 1), eps, 1.0)
    return float(np.sum((act_pct - exp_pct) * np.log(act_pct / exp_pct)))

def classify_psi_band(psi_value: float) -> dict:
    if psi_value < 0.10:
        return {"band": "Green (< 0.10)", "action": "Continue routine monitoring"}
    elif psi_value < 0.25:
        return {"band": "Amber (0.10 to < 0.25)", "action": "Investigate affected variables/segments; increase monitoring"}
    else:
        return {"band": "Red (>= 0.25)", "action": "Formal escalation, impact assessment, and recalibration review"}
