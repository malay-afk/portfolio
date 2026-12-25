# Data Science Portfolio — Malay Patel

I'm Malay Patel, a data science student (B.Sc. Data Science and Computational Analytics), graduating in 2027. I build models that answer a practical question, then test how far the answer can be trusted.

This portfolio covers credit risk scoring with cost-based decisions, customer targeting for a bank campaign, and a Python package that evolves formulas to redraw images.

**LinkedIn:** [Malay Patel](https://www.linkedin.com/in/malay-patel-059285279/) · **GitHub:** [malay-afk](https://github.com/malay-afk)

---

## Featured projects

| Project | Domain | Methods | Headline result |
|---|---|---|---|
| [Credit Risk Analysis](credit-risk-analysis/) | Lending | XGBoost, cost-based thresholds, cost-sensitivity analysis | Test ROC-AUC **0.774** on 61,503 held-out applications (of 307,511); top risk quartile carries about **14×** the observed target rate of the bottom |
| [Evo Image Studio](evo-image-studio/) | Evolutionary AI | Genetic programming, least-squares calibration, fixed-budget benchmark | Smooth gradient fitted almost exactly (SSIM **0.999**); periodic patterns unreliable (checker SSIM 0.012 to 0.902 across seeds) |
| [PEP Purchase Prediction](pep-prediction/) | Bank marketing | Decision tree, logistic regression, neural network, SPSS TwoStep clustering, bootstrap and repeated splits | Tree and tuned network both reach test AUC **≈0.88** over ten splits; logistic regression **≈0.67** |

---

### Credit Risk Analysis — Home Credit Default Risk

*Personal project* · [Project README](credit-risk-analysis/) · [Notebook](credit-risk-analysis/notebooks/credit-dynamic-analysis.ipynb) · [Report (PDF)](credit-risk-analysis/report/Credit_Risk_Report.pdf)

A leakage-safe pipeline that ranks loan applicants by payment-difficulty risk and picks a decision threshold from explicit business costs rather than from a default 0.5 cut-off. Run on the real Kaggle application table (307,511 rows) joined with bureau history.

![Detection, review volume and the selected threshold at cost ratios from 3:1 to 15:1](credit-risk-analysis/report/figures/cost_sensitivity.png)

- **Test set (61,503 held-out applications):** ROC-AUC 0.774; the observed target rate rises from 1.4% in the lowest risk quartile to 19.8% in the highest
- **Cost assumption drives the policy:** moving from 5:1 to 15:1 raises detection from 44.4% to 80.0% while approvals fall from 85.5% to 56.4%
- **Close call between models:** the selected model leads the class-weighted one by only 0.005 validation average precision

---

### Evo Image Studio

*Personal project* · [Live demo](https://malay-afk.github.io/portfolio/evo-image-studio/demo/) · [Project README](evo-image-studio/) · [Report (PDF)](evo-image-studio/report/report.pdf)

A small Python package that evolves a compact expression tree to redraw a grayscale image from its coordinates, with a command-line tool, 40 tests and an offline results explorer.

![Checkerboard target beside the results from three seeds: two fail (SSIM 0.033 and 0.012) and one succeeds (0.902)](evo-image-studio/experiments/figures/checker_variability.png)

- **Benchmark:** 5 generated images × 3 seeds with an identical budget of 20,608 candidate scores per run; mean normalized MSE 0.0394
- **Reproducible:** an independent from-scratch rerun matched all 15 published results exactly
- **Performance across image types:** a smooth gradient is fitted almost exactly (SSIM 0.999), while periodic patterns are unreliable. Checker SSIM ranges from 0.012 to 0.902 across seeds, and rings stay weak in every run

---

### PEP Purchase Prediction — Bank Customer Targeting

*Course project* · [Project README](pep-prediction/) · [Notebook](pep-prediction/notebooks/pep_prediction.ipynb) · [Report (PDF)](pep-prediction/report/PEP_Report.pdf)

Predicts which of 600 bank customers will buy a Personal Equity Plan, comparing a decision tree, logistic regression and a neural network. With 180 test customers, the model comparison is repeated over ten random splits instead of relying on one.

![Test AUC over ten random splits for each model, as submitted and corrected](pep-prediction/report/figures/repeated_splits.png)

- **Linear vs non-linear:** the tree and a properly configured network reach mean test AUC 0.888 and 0.880 over ten random splits; logistic regression reaches about 0.67
- **Targeting value:** on the original test split, the top 20% by predicted probability holds about 2.1 times as many buyers as a random mailing, for the tree and the corrected network
- **Rechecked result:** the headline 0.939 AUC came from a favourable split (ten other splits averaged 0.889), and the submitted network was misconfigured (AUC 0.667, versus 0.906 once corrected on the same split)

---

## Skills

- **Modelling:** XGBoost, decision trees, logistic regression, neural networks, TwoStep clustering, genetic programming, symbolic regression
- **Evaluation:** ROC-AUC, average precision, Brier score, calibration, confusion analysis, lift curves, bootstrap intervals, repeated-split stability, SSIM and PSNR
- **Rigor:** leakage-safe train/validation/test design, training-only preprocessing, fixed-budget seeded experiments, checksummed results, integrity assertions
- **Tools:** Python (pandas, NumPy, scikit-learn, XGBoost, Pillow, Matplotlib), SPSS, Jupyter, LaTeX, Git

---

## Repository layout

```
portfolio/
├── README.md
├── LICENSE
├── .gitignore
├── credit-risk-analysis/       # notebooks/, data/, report/ (.tex + .pdf), README
├── evo-image-studio/           # Python package, tests, experiments/, demo/, report/ (IEEE paper), README
└── pep-prediction/             # notebooks/, data/, report/ (.tex + .pdf + figures/), README
```

All three reports are IEEE-format (IEEEtran) LaTeX papers — compile with `pdflatex` or paste into Overleaf.

Each project folder has its own README with full methodology, results, and limitations, plus a `requirements.txt` where the work is Python-based.

Datasets are not redistributed — Home Credit (application and bureau tables) is available from [Kaggle](https://www.kaggle.com/c/home-credit-default-risk), and the PEP bank dataset is course-provided (see `pep-prediction/data/README.md`). Evo Image Studio generates its own test images.

---

## License

MIT — see [LICENSE](LICENSE).
