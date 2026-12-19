import numpy as np
from src.m3_drift_telemetry import calculate_psi, classify_psi_band

def test_psi_identity_and_bands():
    rng = np.random.default_rng(42)
    base = rng.normal(0, 1, 2000)
    assert calculate_psi(base, base) < 1e-4
    shifted = rng.normal(1.2, 1, 2000)
    assert calculate_psi(base, shifted) >= 0.25
    assert "Green" in classify_psi_band(0.0034)["band"]
    assert "Amber" in classify_psi_band(0.1068)["band"]
    assert "Red" in classify_psi_band(0.3234)["band"]
