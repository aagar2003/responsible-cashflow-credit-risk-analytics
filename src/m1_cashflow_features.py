"""
Methodology 1 (Section II): Consumer-Permissioned Cash-Flow Data Quality,
Transaction Normalization, Income Classification, 6 Feature Families, and Leakage Guards.
"""
from __future__ import annotations
import numpy as np
import pandas as pd


REQUIRED_TXN_COLUMNS = [
    "application_id",
    "account_id",
    "txn_id",
    "txn_date",
    "amount",
    "direction",
    "category",
    "balance_after_txn",
    "consent_authorized",
]


def validate_consent_and_completeness(
    df: pd.DataFrame,
    required_cols: list[str],
    max_missing_rate: float = 0.05,
) -> dict:
    """Verify consumer permissioning and column-level missingness thresholds."""
    if "consent_authorized" not in df.columns or (df["consent_authorized"] != 1).any():
        raise ValueError("All records must carry verified consumer permission (consent_authorized == 1).")
    missing_rates = {c: float(df[c].isna().mean()) for c in required_cols if c in df.columns}
    flagged = {c: r for c, r in missing_rates.items() if r > max_missing_rate}
    return {
        "row_count": int(len(df)),
        "missing_rates": missing_rates,
        "flagged_features": flagged,
        "passed": len(flagged) == 0,
    }


def enforce_point_in_time_cutoff(
    txns: pd.DataFrame,
    application_dates: pd.DataFrame,
    date_col: str = "txn_date",
    app_date_col: str = "application_date",
) -> pd.DataFrame:
    """Leakage guard: retain only transactions strictly on or before application_date."""
    merged = txns.merge(application_dates[["application_id", app_date_col]], on="application_id", how="inner")
    merged[date_col] = pd.to_datetime(merged[date_col])
    merged[app_date_col] = pd.to_datetime(merged[app_date_col])
    leaked = int((merged[date_col] > merged[app_date_col]).sum())
    if leaked > 0:
        raise ValueError(f"Point-in-time leakage detected: {leaked} transaction(s) occur after application_date.")
    return merged.drop(columns=[app_date_col])


def normalize_transactions(txns: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and normalize raw consumer-permissioned deposit transactions:
    - Enforce schema & consent
    - Deduplicate exact transaction IDs
    - Standardize signed amounts (positive = inflow, negative = outflow)
    - Flag internal transfers (excluded from income/obligation totals)
    """
    missing_schema = [c for c in REQUIRED_TXN_COLUMNS if c not in txns.columns]
    if missing_schema:
        raise KeyError(f"Missing required transaction columns: {missing_schema}")

    validate_consent_and_completeness(txns, REQUIRED_TXN_COLUMNS, max_missing_rate=0.05)

    df = txns.copy()
    df["txn_date"] = pd.to_datetime(df["txn_date"])
    df = df.drop_duplicates(subset=["txn_id"]).copy()

    df["direction"] = df["direction"].str.upper().str.strip()
    df["signed_amount"] = np.where(
        df["direction"] == "INFLOW",
        np.abs(df["amount"].astype(float)),
        -np.abs(df["amount"].astype(float)),
    )
    df["category_clean"] = df["category"].astype(str).str.lower().str.strip()
    df["is_internal_transfer"] = df["category_clean"].isin({"internal_transfer", "transfer_self", "savings_sweep"})
    return df.sort_values(["application_id", "txn_date"]).reset_index(drop=True)


def classify_recurring_income(norm_txns: pd.DataFrame, min_occurrences: int = 2) -> pd.DataFrame:
    """Tag recurring payroll/income inflows based on category and repeat frequency."""
    df = norm_txns.copy()
    inflows = df[(df["signed_amount"] > 0) & (~df["is_internal_transfer"])].copy()
    counts = (
        inflows.groupby(["application_id", "category_clean"])["txn_id"]
        .transform("count")
    )
    payroll_mask = inflows["category_clean"].isin({"payroll", "salary", "direct_deposit", "benefits", "pension"})
    inflows["is_recurring_income"] = payroll_mask | (counts >= min_occurrences)

    df["is_recurring_income"] = False
    df.loc[inflows.index, "is_recurring_income"] = inflows["is_recurring_income"]
    return df


def engineer_cashflow_features(
    norm_txns: pd.DataFrame,
    low_balance_threshold: float = 100.0,
    lookback_days: int = 90,
) -> pd.DataFrame:
    """
    Compute the 6 Methodology 1 / Appendix A cash-flow feature families (14 attributes):
    1. Income consistency (3)
    2. Cash-flow capacity (2)
    3. Liquidity (3)
    4. Obligation burden (2)
    5. Financial volatility (2)
    6. Payment behavior (2)
    """
    df = classify_recurring_income(norm_txns)
    non_transfer = df[~df["is_internal_transfer"]].copy()
    non_transfer["month"] = non_transfer["txn_date"].dt.to_period("M")

    rows = []
    for app_id, g in non_transfer.groupby("application_id"):
        inflows = g[g["signed_amount"] > 0]
        outflows = g[g["signed_amount"] < 0]
        rec_inflows = inflows[inflows["is_recurring_income"]]

        total_inflow = float(inflows["signed_amount"].sum())
        total_outflow = float(np.abs(outflows["signed_amount"]).sum())

        monthly_in = inflows.groupby("month")["signed_amount"].sum()
        monthly_out = outflows.groupby("month")["signed_amount"].apply(lambda s: np.abs(s).sum())

        rec_monthly = rec_inflows.groupby("month")["signed_amount"].sum()
        recurring_cats = {"rent", "mortgage", "utilities", "loan_payment", "insurance", "auto_loan"}
        obligations = outflows[outflows["category_clean"].isin(recurring_cats)]
        total_obligations = float(np.abs(obligations["signed_amount"]).sum())

        # 1. Income consistency
        deposit_frequency_monthly = float(len(inflows) / max(monthly_in.nunique() if len(monthly_in) else 1, 1))
        recurring_payroll_ratio = float(rec_inflows["signed_amount"].sum() / max(total_inflow, 1e-6))
        income_cv = float(rec_monthly.std(ddof=0) / max(rec_monthly.mean(), 1e-6)) if len(rec_monthly) > 1 else 0.0

        # 2. Cash-flow capacity
        net_inflow = total_inflow - total_outflow
        net_inflow_after_obligations_ratio = float((total_inflow - total_obligations) / max(total_inflow, 1e-6))
        net_cashflow_margin = float(net_inflow / max(total_inflow, 1e-6))

        # 3. Liquidity
        avg_daily_balance = float(g["balance_after_txn"].mean())
        low_balance_days_90d = int((g["balance_after_txn"] < low_balance_threshold).sum())
        avg_daily_outflow = max(total_outflow / max(lookback_days, 1), 1e-6)
        net_cash_buffer_days = float(np.clip(max(avg_daily_balance, 0.0) / avg_daily_outflow, 0.0, 365.0))

        # 4. Obligation burden
        obligation_to_inflow_ratio = float(total_obligations / max(total_inflow, 1e-6))
        discretionary_outflow = max(total_outflow - total_obligations, 0.0)
        discretionary_burn_ratio = float(discretionary_outflow / max(total_inflow, 1e-6))

        # 5. Financial volatility
        inflow_volatility = float(monthly_in.std(ddof=0)) if len(monthly_in) > 1 else 0.0
        outflow_volatility = float(monthly_out.std(ddof=0)) if len(monthly_out) > 1 else 0.0

        # 6. Payment behavior
        nsf_overdraft_90d_count = int(g["category_clean"].isin({"nsf", "overdraft", "overdraft_fee"}).sum())
        recurring_payment_interruptions_6m = int(
            g["category_clean"].isin({"returned_payment", "missed_bill", "nsf"}).sum()
        )

        rows.append({
            "application_id": app_id,
            # Family 1: Income consistency
            "deposit_frequency_monthly": round(deposit_frequency_monthly, 4),
            "recurring_payroll_ratio": round(recurring_payroll_ratio, 4),
            "income_cv": round(income_cv, 4),
            # Family 2: Cash-flow capacity
            "net_inflow_after_obligations_ratio": round(net_inflow_after_obligations_ratio, 4),
            "net_cashflow_margin": round(net_cashflow_margin, 4),
            # Family 3: Liquidity
            "avg_daily_balance": round(avg_daily_balance, 2),
            "low_balance_days_90d": low_balance_days_90d,
            "net_cash_buffer_days": round(net_cash_buffer_days, 2),
            # Family 4: Obligation burden
            "obligation_to_inflow_ratio": round(obligation_to_inflow_ratio, 4),
            "discretionary_burn_ratio": round(discretionary_burn_ratio, 4),
            # Family 5: Financial volatility
            "inflow_volatility": round(inflow_volatility, 2),
            "outflow_volatility": round(outflow_volatility, 2),
            # Family 6: Payment behavior
            "nsf_overdraft_90d_count": nsf_overdraft_90d_count,
            "recurring_payment_interruptions_6m": recurring_payment_interruptions_6m,
        })

    return pd.DataFrame(rows)
