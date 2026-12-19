"""Methodology 4 (Section V): ECOA / Regulation B (12 C.F.R. § 1002.9(b)(2)) adverse-action checks."""

PROHIBITED_FEATURES = {"race", "sex", "gender", "religion", "national_origin", "marital_status", "age"}

def select_top_adverse_reasons(contributions: dict[str, float], reason_catalog: dict[str, str], top_k: int = 4) -> dict:
    """Select top-k strictly positive (risk-increasing) log-odds contributors; suppress risk-reducing factors."""
    prohibited_hits = [k for k in contributions if k.lower() in PROHIBITED_FEATURES]
    if prohibited_hits:
        raise ValueError(f"Prohibited basis attributes detected in reason layer: {prohibited_hits}")

    positive = [(k, v) for k, v in contributions.items() if v > 0]
    suppressed = {k: v for k, v in contributions.items() if v <= 0}
    positive.sort(key=lambda x: x[1], reverse=True)

    selected = []
    for feat, delta in positive[:top_k]:
        if feat not in reason_catalog:
            raise KeyError(f"Missing Regulation B reason-code mapping for feature '{feat}'")
        selected.append({
            "rank": len(selected) + 1,
            "feature": feat,
            "delta_log_odds": round(float(delta), 4),
            "reason_description": reason_catalog[feat],
        })

    return {
        "disclosed_reasons": selected,
        "suppressed_risk_reducing_factors": suppressed,
        "unique_reason_check": len({r["reason_description"] for r in selected}) == len(selected),
    }
