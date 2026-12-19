"""Reproducible synthetic generator for Exhibit 27 Appendix B (seed=20261214)."""
import numpy as np
import pandas as pd

def generate_cohort(n, thin_share, drift_shift, rng):
    thin = (rng.random(n) < thin_share).astype(int)
    bureau_score = np.where(thin == 1, np.nan, rng.normal(675, 55, size=n).clip(480, 830))
    revolving_util = rng.beta(2, 4, size=n)
    delinq_12m = rng.poisson(0.30 + 0.15 * drift_shift, size=n).clip(0, 6)

    net_cash_buffer_days = rng.gamma(shape=3.0, scale=12.0 - 2.0 * drift_shift, size=n).clip(0, 120)
    income_cv = rng.beta(2 + drift_shift * 0.4, 5, size=n)
    nsf_90d = rng.poisson(0.45 + 0.35 * drift_shift, size=n).clip(0, 10)
    discretionary_burn = rng.normal(0.42 + 0.05 * drift_shift, 0.15, size=n).clip(0.05, 1.2)

    z = (
        -1.95
        + 0.35 * thin
        - 0.009 * (np.nan_to_num(bureau_score, nan=660) - 660) * (1 - thin)
        + 1.30 * revolving_util
        + 0.48 * delinq_12m
        - 0.045 * net_cash_buffer_days
        + 1.90 * income_cv
        + 0.42 * nsf_90d
        + 1.15 * discretionary_burn
        + 0.35 * drift_shift
    )
    pd_true = 1.0 / (1.0 + np.exp(-z))
    y = (rng.random(n) < pd_true).astype(int)

    return pd.DataFrame({
        "thin_file_flag": thin,
        "bureau_score": bureau_score,
        "revolving_util_ratio": revolving_util,
        "delinq_12m_count": delinq_12m,
        "net_cash_buffer_days": net_cash_buffer_days,
        "income_cv": income_cv,
        "nsf_overdraft_90d_count": nsf_90d,
        "discretionary_burn_ratio": discretionary_burn,
        "default_12m": y,
    })

def generate_appendix_b(seed=20261214):
    rng = np.random.default_rng(seed)
    dev = generate_cohort(25000, thin_share=0.35, drift_shift=0.0, rng=rng)
    oot = generate_cohort(12000, thin_share=0.40, drift_shift=0.35, rng=rng)
    return dev, oot

if __name__ == "__main__":
    dev, oot = generate_appendix_b()
    print(f"Dev: {dev.shape}, thin={dev['thin_file_flag'].mean():.3f}, bad={dev['default_12m'].mean():.4f}")
    print(f"OOT: {oot.shape}, thin={oot['thin_file_flag'].mean():.3f}, bad={oot['default_12m'].mean():.4f}")
