"""Synthetic dataset generator for Exhibit 27 Appendix A (N=50,000, 18 bureau + 14 cash-flow features)."""
import numpy as np
import pandas as pd

def generate_appendix_a(n=50000, seed=20261201):
    rng = np.random.default_rng(seed)
    segments = rng.choice(["thick", "thin", "unscoreable"], size=n, p=[0.62, 0.26, 0.12])
    df = pd.DataFrame({
        "application_id": [f"SYN-APP-{i:05d}" for i in range(n)],
        "segment": segments,
        "month": np.where(np.arange(n) < 40000, rng.integers(1, 13, size=n), rng.integers(13, 19, size=n)),
        "consent_authorized": np.ones(n, dtype=int),
        "bureau_credit_score": np.where(segments == "unscoreable", np.nan, rng.normal(670, 55, size=n).clip(480, 830)),
        "revolving_utilization": rng.beta(2, 4, size=n),
        "oldest_trade_age_months": np.where(segments == "thick", rng.normal(84, 30, n).clip(12, 240), rng.normal(24, 10, n).clip(3, 60)),
        "net_inflow_after_obligations_ratio": rng.normal(0.24, 0.12, size=n).clip(-0.15, 0.65),
        "low_balance_days_90d": rng.poisson(lam=np.where(segments == "thick", 2.0, 6.5)).clip(0, 90),
        "recurring_payment_interruptions_6m": rng.poisson(lam=0.35, size=n).clip(0, 8),
        "recurring_payroll_stability": rng.beta(6, 2, size=n),
    })
    # Inject 3.5% synthetic missingness and 1.2% OCR/LLM misclassification flag
    miss_mask = rng.random(n) < 0.035
    df.loc[miss_mask, "net_inflow_after_obligations_ratio"] = np.nan
    df["ocr_misclassification_flag"] = (rng.random(n) < 0.012).astype(int)

    # Synthetic 12-month default outcome
    logit = (
        -2.2
        - 2.8 * df["net_inflow_after_obligations_ratio"].fillna(0.24)
        + 0.08 * df["low_balance_days_90d"]
        + 0.35 * df["recurring_payment_interruptions_6m"]
        + 0.45 * (segments == "thin").astype(float)
        + 0.65 * (segments == "unscoreable").astype(float)
    )
    prob = 1 / (1 + np.exp(-logit))
    df["default_12m"] = (rng.random(n) < prob).astype(int)
    return df

if __name__ == "__main__":
    data = generate_appendix_a()
    print(f"Generated Appendix A synthetic cohort: {data.shape}, default rate={data['default_12m'].mean():.4f}")
