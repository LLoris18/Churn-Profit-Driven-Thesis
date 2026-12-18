# From Accuracy to Profit: Profit-Driven Churn Prediction

Master's thesis in Management Engineering, Politecnico di Bari (DMMM).
Supervisor: Prof. Umberto Panniello · Co-supervisor: Ing. Foggetti.

Churn models are usually compared by accuracy or AUC, but a retention campaign is judged by **profit**:
every contact costs money, incentives are partly wasted on customers who would have stayed, and losing a
high-value customer costs more than losing a low-value one. This project tests whether choosing a churn model
by **expected maximum profit (EMPC)** instead of AUC leads to different, and better, retention decisions,
and extends the question to **when** to intervene and **with which action**.

## Research questions

| | Question |
| --- | --- |
| RQ1 – Whom to contact | Does the ranking of models by AUC match the ranking by EMPC? How much profit is lost by choosing on AUC? |
| RQ2 – Class imbalance | With strong models, does SMOTE beat cost-sensitive weights or simply tuning the decision threshold? |
| RQ3 – Interpretability | How much profit is lost by using a 3-5 level decision tree instead of the best ensemble? |
| RQ4 – When to intervene | Does survival analysis reveal a useful intervention window? |
| RQ5 – Which action | Does an LLM that turns risk factors (SHAP) into actions yield more simulated profit than a one-size-fits-all rule? How does it compare with uplift modeling? |

A negative result, measured properly, is a valid outcome.

## Status

Work in progress.

- [x] Data collection and audit of all datasets
- [x] Cleaning rules and data loaders (`src/`)
- [x] Exploratory analysis of the main dataset (`notebooks/01_eda.ipynb`)
- [ ] Baseline models and classical evaluation (AUC, lift, Brier score)
- [ ] Profit evaluation: first AUC vs EMPC comparison
- [ ] Gradient boosting, imbalance strategies, calibration, SHAP
- [ ] Survival analysis, uplift modeling, LLM-selected actions

## Data

Only public datasets are used. They are **not stored in this repository**: a script downloads them from the
original source and records a SHA-256 fingerprint of every file in `results/data_manifest.json`.

| Dataset | Role | Customers | Churn rate |
| --- | --- | --- | --- |
| [IBM Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) | Main case | 7,043 | 26.5% |
| [Iranian Churn (UCI 563)](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset) | Control | 2,850 (after removing duplicates) | 15.6% |
| [Cell2Cell](https://www.kaggle.com/datasets/jpacse/datasets-for-churn-telecom) | Control, largest | 51,047 | 28.8% |
| [Hillstrom MineThatData](https://www.uplift-modeling.com/en/latest/api/datasets/fetch_hillstrom.html) | Uplift (randomized e-mail experiment) | 64,000 | – (outcome: site visit) |

Every cleaning choice (missing values, duplicates, variables excluded for data leakage) is recorded with its
date and reason in [`docs/registro_decisioni.md`](docs/registro_decisioni.md) (in Italian).

## Method in brief

- **Preparation:** all learned steps (imputation, encoding, scaling) inside a scikit-learn `Pipeline`, fitted on training folds only, to avoid leakage.
- **Models:** logistic regression, decision tree, random forest, gradient boosting (XGBoost / LightGBM).
- **Classical evaluation:** repeated stratified cross-validation, ROC/AUC, gain and lift curves, Brier score.
- **Profit evaluation:** EMPC and maximum profit (MPC) with the [Empulse](https://github.com/ShimantoRahman/empulse) library; default campaign parameters CLV = 200, incentive = 10, contact cost = 1, acceptance rate γ ~ Beta(6, 14), with sensitivity analysis.
- **Statistical tests:** Wilcoxon, Nadeau-Bengio corrected t-test, Friedman/Nemenyi, bootstrap, Spearman correlation between rankings.
- **When:** Kaplan-Meier and Cox models (lifelines), evaluated with the C-index.
- **Which action:** SHAP risk factors → an LLM picks an action from a fixed catalogue (temperature 0, JSON schema, every prompt and answer logged, replicated with a local open model) → profit simulation; uplift T-/S-/X-learners and Qini curve on Hillstrom.

## Reproduce

Requirements: [uv](https://docs.astral.sh/uv/) and a [Kaggle API token](https://www.kaggle.com/docs/api)
(saved in `~/.kaggle/access_token` or in the `KAGGLE_API_TOKEN` environment variable, never in the repository).

```bash
git clone https://github.com/LLoris18/Churn-Profit-Driven-Thesis.git
cd Churn-Profit-Driven-Thesis
uv sync                                   # Python >= 3.12 and locked dependencies
uv run python scripts/download_data.py    # downloads the datasets into data/raw/
uv run python scripts/audit_data.py       # checks them and writes results/data_audit.md
uv run jupyter lab notebooks/01_eda.ipynb # choose the .venv kernel
```

Random seeds are fixed (42). Every number and figure in the thesis is meant to be regenerated from code.

```python
from churn_profit_driven_thesis.data import load_churn, load_hillstrom

telco = load_churn("telco")              # telco.X, telco.y (1 = churner), telco.duration
hill = load_hillstrom("Womens E-Mail")   # treatment column: 1 = e-mail, 0 = no e-mail
```

## Repository layout

```
├── docs/registro_decisioni.md   # decision log: data rules and methodological choices
├── scripts/                     # download_data.py, audit_data.py
├── src/churn_profit_driven_thesis/
│   └── data.py                  # dataset loaders with the cleaning rules
├── notebooks/                   # narrative notebooks (logic lives in src/)
├── figures/                     # exported charts (PNG and PDF)
├── results/                     # data audit, data manifest, metrics (CSV/JSON)
└── ai_log.md                    # log of AI assistance
```

## Use of AI tools

AI assistants were used for parts of the code and for review. Each significant use is logged in
[`ai_log.md`](ai_log.md) and declared in the thesis appendix; all methodological choices were made, checked
and are defended by the author.
