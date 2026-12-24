# PEP Purchase Prediction — Bank Customer Targeting

Predicting which of 600 bank customers will buy a Personal Equity Plan (PEP), comparing a decision tree, logistic regression and a neural network, with an SPSS TwoStep cluster analysis of the customer base.

**Author:** Malay Patel · Course project · [github.com/malay-afk](https://github.com/malay-afk)

---

## Findings

- **Linear vs non-linear is the real divide.** A decision tree and a properly configured neural network both reach a test AUC near 0.88 (means over ten splits: 0.888 and 0.880). Logistic regression reaches about 0.67.
- **Why:** the purchase rate is not monotonic in the number of children (0 children: 36.5%, 1: 81.5%, 2: 41.0%, 3: 19.1%), and income matters differently within each group. A linear model cannot represent that.
- **The headline 0.939 AUC is a favourable split.** On the original 70/30 split the tree scored 0.939, but across ten other splits it averaged 0.889 (range 0.854 to 0.926).
- **The homework's neural network was misconfigured.** Early stopping held out 10% of only 420 training rows, and the grids were too narrow. That gave AUC 0.667; with early stopping off, wider grids, higher iteration limits and scaling fitted inside each fold it reaches 0.906 on the same split. The corrected protocol changes these settings together, so the gain cannot be attributed to any one of them. Both protocols are reported side by side.
- **Clusters separate buyers only modestly.** The five SPSS segments have purchase rates of 40.4% to 54.8% around a 45.7% base rate (values from the SPSS output, which is not included in this repository).

---

## Results

Test set: 180 customers (82 buyers), threshold 0.5, 5-fold CV tuning scored on ROC AUC.

| Protocol | Model | CV AUC | Test AUC (95% CI) | CA | F1 | Precision | Recall | Predicted positives |
|---|---|---:|---|---:|---:|---:|---:|---:|
| As submitted | Decision tree | 0.849 | 0.939 (0.899–0.971) | 0.872 | 0.844 | 0.954 | 0.756 | 65 |
| | Logistic regression | 0.660 | 0.601 (0.516–0.686) | 0.567 | 0.418 | 0.538 | 0.341 | 52 |
| | Neural network | 0.623 | 0.667 (0.588–0.748) | 0.644 | 0.660 | 0.585 | 0.756 | 106 |
| Corrected | Decision tree | 0.853 | 0.946 (0.907–0.981) | 0.911 | 0.905 | 0.884 | 0.927 | 86 |
| | Logistic regression | 0.664 | 0.579 (0.495–0.663) | 0.567 | 0.093 | 1.000 | 0.049 | 4 |
| | Neural network | 0.840 | 0.906 (0.858–0.947) | 0.822 | 0.814 | 0.778 | 0.854 | 90 |

Logistic regression's best corrected setting is a very small `C` (0.001), which shrinks the model almost to nothing, so it flags only 4 customers at the 0.5 threshold. All 4 are buyers, but a precision of 1.000 on 4 customers says little: recall is 0.049 and the AUC is close to chance.

**Stability: test AUC over ten other random splits** (mean ± SD, range)

| Protocol | Decision tree | Logistic regression | Neural network |
|---|---|---|---|
| As submitted | 0.889 ± 0.026 (0.854–0.926) | 0.673 ± 0.030 (0.619–0.707) | 0.643 ± 0.054 (0.534–0.729) |
| Corrected | 0.888 ± 0.028 (0.843–0.926) | 0.673 ± 0.031 (0.619–0.708) | 0.880 ± 0.012 (0.855–0.897) |

![Test AUC over ten random splits for each model, as submitted and corrected](report/figures/repeated_splits.png)

Targeting the top 20% of customers by predicted probability reaches about 2.1 times as many buyers as a random mailing for the tree and the corrected network, against 1.3 times for logistic regression. The tree's top features are children (importance 0.292), income (0.269), marital status (0.117), mortgage (0.103) and age (0.093).

| ROC, corrected protocol | Cumulative lift |
|---|---|
| ![ROC curves for the three models under the corrected protocol](report/figures/roc_curve.png) | ![Cumulative lift by share of customers targeted](report/figures/lift_curve.png) |

The tree is recommended for interpretability, not because it beats the network. The full write-up is in [`report/PEP_Report.pdf`](report/PEP_Report.pdf) (IEEE format, LaTeX source alongside).

---

## Method

- **Encoding:** `pep` and the binary fields mapped YES/NO to 1/0, `gender` male = 1, `region` one-hot with the first level dropped.
- **Split:** stratified 70/30, `random_state=42`. `StandardScaler` fit on training data only (used for logistic regression and the network; the tree uses unscaled features).
- **Tuning:** `GridSearchCV`, 5-fold, scored on ROC AUC.
  - *As submitted:* the original homework grids, neural network with early stopping.
  - *Corrected:* wider grids (tree depth 2 to 10, `C` from 1e-4 to 1e3, five network shapes with `alpha` 1e-3 to 1), iteration limits raised to 5,000 for logistic regression and the network (from 2,000 and 3,000), no early stopping, and the scaler fitted inside each cross-validation fold through a `Pipeline`.
- **Uncertainty:** 2,000-draw bootstrap intervals on the test set, and ten repeated splits (seeds 1 to 10) with the full tuning redone each time.
- **Part 1, clustering:** SPSS TwoStep on region, age and income, with `pep` held out and used only to profile the five segments. This part was run in SPSS and is not reproducible from this repository; the cluster values come from the SPSS output, which is not included. The cluster sizes sum to 600 and their size-weighted purchase rate matches the overall 45.7%.

---

## Limitations

- Only 600 customers from one bank, so every test number rests on 180 customers and carries wide intervals.
- Tuning and evaluation share the same family of random splits, and the network uses a single initialization.
- The as-submitted protocol keeps the homework's scaling, fitted on all 420 training rows before 5-fold cross-validation, so each fold's validation rows influence it. The corrected protocol fits the scaler inside each fold. Test rows never influence the scaling in either one.
- The corrected protocol turns early stopping off, widens the grids, raises the iteration limits and moves scaling inside the folds at the same time, so the network's improvement cannot be attributed to any one change.
- The descriptive purchase rates use all 600 customers and are not adjusted for other variables; the customer counts within the children-by-income cells are not reported.
- The 0.5 threshold was not tuned and there is no cost model for a missed sale against a wasted mailing.
- PEPs were a historical U.K. product, so this illustrates a method rather than current marketing evidence.

---

## Reproduce

Use Python 3.12 or newer, which the pinned NumPy 2.5.3 requires; the saved results were produced with Python 3.13.14.

```bash
pip install -r requirements.txt
cd notebooks
jupyter nbconvert --to notebook --execute --inplace pep_prediction.ipynb
```

The notebook looks for `bank_data.xlsx` in the working directory, `../data/` or `data/`. The dataset is course-provided and is **not redistributed**; see [`data/README.md`](data/README.md). A full run takes several minutes because the ten-split check re-tunes all three models for both protocols. Results were produced with scikit-learn 1.9.1, pandas 3.0.5 and NumPy 2.5.3, and the as-submitted numbers match the original homework run exactly.

---

## Files

```
pep-prediction/
├── README.md
├── requirements.txt
├── data/
│   └── README.md                 # where to put bank_data.xlsx
├── notebooks/
│   └── pep_prediction.ipynb      # both protocols, bootstrap, ten splits, ROC, lift
└── report/
    ├── PEP_Report.pdf            # IEEE-format report
    ├── PEP_Report.tex            # LaTeX source
    └── figures/                  # ROC, lift, repeated-split figures
```

---

## License

MIT — see ../LICENSE
