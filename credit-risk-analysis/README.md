# Credit Risk Analysis: From Applicant Data to Lending Policy

A leakage-safe pipeline that ranks loan applicants by payment-difficulty risk and turns that ranking into a review policy using explicit error costs instead of a default 0.5 cut-off. Run on the real Home Credit Default Risk data.

**Author:** Malay Patel · [github.com/malay-afk](https://github.com/malay-afk) · Personal project

---

## Problem

Which applicants are most at risk of payment difficulty, and at what risk score should an application be sent to human review rather than approved automatically?

- **Imbalanced target.** 8.07% of applicants have payment difficulty, so a model that approves everyone is about 92% accurate and useless.
- **Asymmetric errors.** Approving a future payment-difficulty case costs a share of the loan; sending a good applicant to review is costed as a forgone margin. The threshold should reflect that.

**Dataset:** [Home Credit Default Risk](https://www.kaggle.com/c/home-credit-default-risk) (Kaggle): `application_train.csv` (307,511 applications) joined with applicant-level aggregates of `bureau.csv` (1,716,428 prior credits). 85.7% of applications have bureau history.

---

## Approach

1. **Data validation.** Asserts one row per applicant and a complete binary target, then profiles missingness. The `DAYS_EMPLOYED` anomaly code `365243` is replaced with a missing value and kept as an indicator (55,374 rows, 18.0%, 99.96% of them pensioners).
2. **Feature engineering.** Age and employment years; credit-to-income, annuity-to-income, credit-to-goods and credit-to-annuity ratios; income per family member; mean, standard deviation and count of the external scores; 15 bureau aggregates joined at one row per applicant, with the row count asserted unchanged. Bureau debt and credit totals use `sum(min_count=1)`, so the 8,372 bureau applicants with no recorded debt amounts keep a missing value instead of 0, and the debt-to-credit ratio is computed only over loans with both amounts recorded.
3. **Leakage-safe split.** Stratified 60/20/20 train / validation / test (184,506 / 61,502 / 61,503). Every imputer, encoder and scaler is fitted on training rows only. Gender, age, family status and the applicant ID are excluded from model inputs; gender and age band are kept for the subgroup audit, which also covers income type (a model input); raw `DAYS_EMPLOYED` is dropped as a duplicate of employment years. 141 raw features, 331 after encoding.
4. **Feature policy.** Keep all fields, or drop fields above 70% training missingness. No field exceeds 70% missingness in the training split, so all fields are kept. (On the full table, the sparsest fields are 69.9% missing.)
5. **Models.** Prior-only baseline, L2 logistic regression (convergence checked), and XGBoost with and without class weighting (up to 5,000 rounds, early stopping after 60 rounds without validation-AP improvement). Early stopping ended training at 1,368 and 942 rounds (best iterations 1,307 and 881). Selection is on validation average precision.
6. **Threshold.** Minimizes a 5:1 false-negative-to-false-positive cost over 199 thresholds on validation data, then is applied once to the test set.
7. **Sensitivity and pricing.** Re-optimizes the threshold for 3:1, 5:1, 10:1 and 15:1 cost ratios and converts the 5:1 policy into currency using stated loss and margin assumptions.
8. **Drivers and subgroups.** Original-column permutation importance, plus outcome tables by gender, age band and income type.
9. **Integrity checks.** A final cell asserts disjoint partitions, no excluded field among the inputs, valid output ranges, consistent quartile counts, monotonic approval across cost ratios, an unchanged row count after the bureau join and consistent pricing inputs. All checks pass.

---

## Results

### Model comparison (validation)

| Model | ROC-AUC | Avg precision | Train AP | Brier |
|---|---|---|---|---|
| **XGBoost, unweighted** (selected) | **0.768** | **0.263** | 0.351 | 0.067 |
| XGBoost, class-weighted | 0.765 | 0.258 | 0.307 | 0.185 |
| Logistic regression | 0.751 | 0.235 | — | 0.068 |
| Prior-only baseline | 0.500 | 0.081 | — | 0.074 |

The selected model leads the class-weighted model by only 0.005 AP. Its train-to-validation AP gap is 0.088 (the class-weighted model's is 0.049), above the notebook's 0.05 flag. Boosted trees usually score higher on their own training rows, so this gap is reported as a diagnostic, not as evidence of overfitting; early stopping on validation AP is the overfitting control. The logistic baseline converged (lbfgs, 1,545 iterations) and was eligible for selection, but trails both XGBoost models on validation AP.

### Test set (evaluated once)

| Metric | Value | 95% interval |
|---|---|---|
| ROC-AUC | 0.774 | 0.767–0.780 |
| Average precision | 0.262 | 0.249–0.274 |
| Brier score | 0.067 | 0.065–0.069 |
| Positive prevalence | 0.081 | — |

Intervals come from 1,000 bootstrap resamples of the test set with the model and threshold held fixed, so they do not cover the uncertainty from retraining or from choosing the model.

Calibration by score decile follows the diagonal closely, though no calibration step was fitted.

![ROC curve, precision-recall curve and calibration by score decile on the test set](report/figures/test_evaluation.png)

### Review policy at the 5:1 cost ratio

Threshold **0.149**, chosen on validation and applied once to test. Cost is in scenario units (missed case = 5, unnecessary review = 1).

| Metric | Validation | Test |
|---|---|---|
| Approval rate | 85.3% | 85.5% |
| Payment-difficulty cases detected | 44.7% | 44.4% |
| Precision among flagged | 24.5% | 24.8% |
| Cost per applicant (units) | 0.334 | 0.333 |

The approved portfolio's observed target rate on test is 5.2%, against 8.1% overall. The 95% bootstrap intervals on test are 85.3–85.8% for approval, about 43–46% for detection and 23.9–25.7% for precision.

### How the policy moves with the cost assumption (test)

| Cost ratio | Threshold | Approved | Detected | Precision among flagged |
|---|---|---|---|---|
| 3:1 | 0.262 | 95.3% | 20.6% | 35.5% |
| 5:1 | 0.149 | 85.5% | 44.4% | 24.8% |
| 10:1 | 0.079 | 67.2% | 70.3% | 17.3% |
| 15:1 | 0.059 | 56.4% | 80.0% | 14.8% |

For the selected model, the cost ratio moves detection from 21% to 80%, while the candidate models differ by only 0.017 validation ROC-AUC. Cost sensitivity was run for the selected model only.

![Detection, review volume and the selected threshold at cost ratios from 3:1 to 15:1](report/figures/cost_sensitivity.png)

**Pricing (illustrative):** with a 45% loss given payment difficulty and a 9% forgone margin (their ratio is the 5:1 weight), the review policy costs 15,435 per applicant against 18,694 for approving everyone, a modelled saving of about 3.26 million currency units per 1,000 applications. This depends entirely on the assumed rates, and it costs review as if it ended in a decline: every flagged good applicant forgoes the full margin, and every flagged payment-difficulty case avoids the full loss. A real reviewer would approve some applicants and miss some cases, and reviewer time is not included.

### Risk quartiles (test)

| Quartile | Applicants | Mean score | Observed rate |
|---|---|---|---|
| Lowest 25% | 15,376 | 0.017 | 1.4% |
| 25–50% | 15,376 | 0.038 | 3.6% |
| 50–75% | 15,375 | 0.072 | 7.4% |
| Highest 25% | 15,376 | 0.195 | **19.8%** |

The observed rate rises monotonically across quartiles, about 14 times from bottom to top (1.43% to 19.84%).

### What drives the ranking

- **Permutation importance** (drop in validation AP): external-score mean 0.060, credit-to-annuity ratio 0.018, bureau debt-to-credit ratio 0.012, credit-to-goods ratio 0.011, `EXT_SOURCE_3` 0.009, employment years 0.007. Many smaller effects are as large as their standard deviations.
- **Descriptive gradients:** the observed rate falls from 22.9% in the lowest external-score decile to 2.0% in the highest. Credit-to-income quintiles show no monotonic gradient (7.3%, 8.6%, 8.9%, 8.3%, 7.3%). Applicants with no bureau history default more often (10.1% vs 7.7%).
- **Subgroup screen (test):** approval is 87.9% for women vs 80.9% for men (observed rates 7.0% vs 10.2%; ROC-AUC 0.771 vs 0.768). Approval ranges from 98.8% (65+) to 63.0% (18–24) across age bands, tracking observed rates of 3.5% and 12.3%. Age and gender are not model inputs, but correlated features carry the same information. This is a descriptive screen, not a fairness assessment.

![Observed target rate by credit-to-income quintile and by external-score decile](report/figures/risk_gradients.png)

---

## Limitations

1. **Narrow model margin.** The selected model beats the class-weighted model by only 0.005 validation AP. Its train-to-validation AP gap (0.088) is a descriptive diagnostic, not an overfitting test.
2. **No dedicated calibration step**, even though scores look well calibrated in this run.
3. **One validation partition does too much:** feature policy, early stopping, model selection, threshold and importance all use it. The test intervals do not capture this selection uncertainty.
4. **Random split, not out-of-time.**
5. **Cost and pricing assumptions are illustrative**, not audited lender figures, and review is costed as a decline.
6. **Two of seven tables.** Previous-application, installment, POS and credit-card history are not used.
7. **Subgroup differences are described, not resolved.**

---

## Repository layout

```
credit-risk-analysis/
├── README.md
├── requirements.txt
├── notebooks/
│   └── credit-dynamic-analysis.ipynb   # Complete pipeline, fully executed on real data
├── report/
│   ├── Credit_Risk_Report.pdf          # IEEE-format report
│   ├── Credit_Risk_Report.tex          # LaTeX source
│   └── figures/                        # Figures exported from the notebook
└── data/
    └── README.md                       # Data dictionary and download steps
```

The Kaggle CSVs are not included (they are excluded by `.gitignore`). See [data/README.md](data/README.md).

---

## Reproduce

The committed outputs were produced with Python 3.13 and the versions in `requirements.txt`. Newer scikit-learn and XGBoost releases change early stopping and the selected model, so keep the pins.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Place `application_train.csv` and `bureau.csv` in `data/` (see [data/README.md](data/README.md)), then open `notebooks/credit-dynamic-analysis.ipynb` and run all cells. The full run took about 19 minutes on a Windows laptop. Without the Kaggle files the notebook falls back to a small synthetic dataset and prints `SYNTHETIC VALIDATION DATA`; its outputs then only show that the workflow runs.

Key settings are in the first code cell: `FALSE_NEGATIVE_COST`, `FALSE_POSITIVE_COST`, `COST_RATIO_SCENARIOS`, `ASSUMED_LOSS_GIVEN_DEFAULT`, `ASSUMED_MARGIN_RATE` and `MAX_MODEL_ROWS`.

---

## Next steps

1. Replace the single validation partition with repeated stratified folds and report intervals.
2. Add an out-of-time split if a reliable ordering field can be established.
3. Fit a calibration layer and validate it.
4. Join the remaining relational tables.

---

MIT License. See [../LICENSE](../LICENSE).
