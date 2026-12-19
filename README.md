# Responsible Cash-Flow Credit-Risk Analytics

**Companion Open-Source Reference Implementation for SSRN Working Paper v2.0.0**  
*Prepared by:* Ashish Agarwal  
*SSRN Abstract ID:* **7773480** (Exhibit 27 / Exhibit 27-R)  
*Version:* `v2.0.0` (Synthetic \& Non-Proprietary Reference Package)

> \*\*Compliance \& Non-Proprietary Disclaimer:\*\*  
> All code, schemas, model parameters, and synthetic datasets in this repository are independent, public-domain educational/research artifacts. They contain \*\*zero proprietary data, models, parameters, or intellectual property\*\* from any current or former employer. This repository does not represent formal peer review, third-party institutional adoption, or regulatory endorsement.

\---

## Overview

This repository operationalizes the five connected methodologies and two synthetic worked examples in **Exhibit 27 — *Responsible Cash-Flow Credit-Risk Analytics: Feature Development, Validation, Monitoring, and Decision Transparency Framework***:

1. **Methodology 1 (Section II):** Consumer-permissioned cash-flow data quality, normalization, and 6 feature families.
2. **Methodology 2 (Section III):** Four-model comparative validation (Models A–D), reject-inference sensitivity, calibration, and paired bootstrap confidence intervals.
3. **Methodology 3 (Section IV):** Multidimensional drift monitoring using fixed-bin **PSI / CSI** (ε = 1e-6), screening bands (`< 0.10`, `0.10–0.25`, `>= 0.25`), and 6-step governance escalation.
4. **Methodology 4 (Section V):** **ECOA / Regulation B (12 C.F.R. § 1002.9(b)(2))** 10-step adverse-action reason validation, point-in-time frozen re-scoring (`SYN-APP-08419`), suppression verification, and counterfactual flip tests.
5. **Methodology 5 (Section VI):** Data-source integrity and automated OCR/LLM extraction validation (precision, recall, false-acceptance rate, confidence calibration, and human-in-the-loop routing).

\---

## Repository Structure

|Path|Description|Paper Alignment|
|-|-|-|
|`paper/`|`CITATION.cff` and 1:1 `paper\_code\_mapping.md`|SSRN ID 7773480 (v2.0.0)|
|`data/`|Seeded synthetic generators \& lightweight preview CSVs|Appendix A (`N=50k`) \& Appendix B (`seed=20261214`)|
|`src/`|Core Python modules (`m1`–`m5`, bootstrap, frozen artifacts)|Sections II–VI|
|`notebooks/`|5 end-to-end Jupyter notebooks reproducing benchmarks \& audits|Sections II–VI, Appendices A–B|
|`docs/`|Technical Briefs 1–5 checklists \& Reg B reason catalog|Section VIII (TB 1–5)|
|`outputs/`|Pre-computed benchmark tables, audit JSON, and `figure\_b1\_oot\_diagnostics.png`|Tables A.2–A.4, B.3–B.4, Fig. B.1|
|`tests/`|Automated unit tests executed via GitHub Actions CI|Verification suite|

\---

## Quickstart

```bash
git clone https://github.com/aagar2003/responsible-cashflow-credit-risk-analytics.git
cd responsible-cashflow-credit-risk-analytics
pip install -r requirements.txt
pytest -v
```

### Run Key Workflows

```bash
# Generate synthetic Appendix B cohorts (seed=20261214)
python data/generate\_appendix\_b\_data.py

# Run unit tests for PSI drift telemetry, Reg B adverse action, and OCR/LLM gates
pytest tests/ -v
```

\---

## Highlighted Outputs

### Appendix B Out-of-Time Diagnostic Summary (`seed=20261214`)

!\[Figure B.1 Out-of-Time Diagnostics](outputs/figure\_b1\_oot\_diagnostics.png)

* **Model C (Combined Logistic) vs. Model A (Bureau-Only):** `+0.0997` Overall ROC-AUC lift (95% CI `\[+0.0903, +0.1105]`), `+0.1766` Thin-File ROC-AUC lift (95% CI `\[+0.1552, +0.1997]`).
* **Quarter 1–3 PSI Drift Simulation (Appendix A.3):** Q1 Stable (`PSI = 0.0034`), Q2 Mix Shift (`PSI = 0.1068`, amber monitoring), Q3 Feed Schema + Macro Shock (`PSI = 0.3234`, formal escalation).
* **Adverse-Action Audit (`SYN-APP-08419`, Appendix A.4):** Reproduces `p\_hat = 0.1680`, maps top-4 positive ΔLogOdds cash-flow/bureau factors, suppresses risk-reducing `bureau\_credit\_score = 645` (`-0.05` ΔLogOdds), and verifies counterfactual approval flip (`0.168 -> 0.079 <= 0.115`).

\---

## License

Released under the **MIT License** (see `LICENSE`).

