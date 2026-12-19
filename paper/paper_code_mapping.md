# Paper-to-Code Traceability Matrix (Exhibit 27 v2.0.0 / SSRN ID 7773480)

| Paper Section / Appendix | Core Methodological Component | Repository Module(s) | Notebook / Output |
| :--- | :--- | :--- | :--- |
| **Section II (Methodology 1)** | Consumer permission, completeness, normalization, 6 cash-flow feature families | `src/m1_cashflow_features.py` | `notebooks/01_m1_m5_data_quality_and_ocr_integrity.ipynb` |
| **Section III (Methodology 2)** | Models A–D comparison, AUC/KS/calibration, reject inference, bootstrap CIs | `src/m2_model_validation.py`, `src/m2_bootstrap_uncertainty.py` | `notebooks/02_appendix_a_four_model_benchmark.ipynb` |
| **Section IV (Methodology 3)** | Fixed-bin PSI (ε = 1e-6), CSI, screening bands (`<0.10`, `0.10–0.25`, `>=0.25`), 6-step escalation | `src/m3_drift_telemetry.py` | `notebooks/03_appendix_a_multidimensional_drift_q1_q3.ipynb` |
| **Section V (Methodology 4)** | 10-step Reg B (12 C.F.R. § 1002.9(b)(2)) audit, reason mapping, suppression, counterfactual check | `src/m4_adverse_action_regb.py`, `src/model_artifacts.py` | `notebooks/04_appendix_a_regb_syn_app_08419_audit.ipynb` |
| **Section VI (Methodology 5)** | Provenance lineage, OCR/LLM precision/recall/FAR, confidence threshold & HITL queue | `src/m5_source_integrity_ocr.py` | `notebooks/01_m1_m5_data_quality_and_ocr_integrity.ipynb` |
| **Section VIII (TB 1–5)** | Five modular technical briefs & practitioner checklists | `docs/technical_brief_1_*.md` – `5_*.md` | `docs/` |
| **Appendix A (A.1–A.4)** | N=50,000, 18+14 features, Q1–Q3 drift, `SYN-APP-08419` frozen re-score | `data/generate_appendix_a_data.py` | `outputs/appendix_a_*.csv/json` |
| **Appendix B (B.1–B.4)** | seed=20261214, N=25k Dev / 12k OOT, 4+4 features, B=2,000 bootstrap, Fig. B.1 | `data/generate_appendix_b_data.py` | `notebooks/05_appendix_b_worked_example_full.ipynb`, `outputs/figure_b1_oot_diagnostics.png` |
