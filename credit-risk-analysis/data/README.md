# Data

The analysis uses the **Home Credit Default Risk** competition data from Kaggle. The files are **not redistributed** in this repository (`.gitignore` excludes both CSVs) and must be downloaded from Kaggle under the competition's terms.

## Files the notebook looks for

| File | Contents | Size |
|---|---|---|
| `application_train.csv` | One row per loan application: 307,511 rows × 122 columns, binary `TARGET` (8.07% positive) | ~166 MB |
| `bureau.csv` (used by the committed run) | Prior credits reported to credit bureaus, many rows per applicant: 1,716,428 rows | ~170 MB |

## Getting the data

1. Sign in to Kaggle and accept the rules at https://www.kaggle.com/c/home-credit-default-risk
2. Download `application_train.csv` and `bureau.csv`.
3. Place them in this `data/` folder.
4. Open `notebooks/credit-dynamic-analysis.ipynb` and run all cells.

The notebook checks `data/`, `../data/`, the working directory and the standard Kaggle input paths. If it finds no file it generates a **synthetic fallback** (15,000 rows × 22 columns) and prints `SYNTHETIC VALIDATION DATA`. The committed results were produced on the real files, with `bureau.csv` joined.

## Key columns

| Column | Meaning |
|---|---|
| `SK_ID_CURR` | Applicant identifier (asserted unique) |
| `TARGET` | 1 = payment difficulty, 0 = none |
| `AMT_INCOME_TOTAL`, `AMT_CREDIT`, `AMT_ANNUITY`, `AMT_GOODS_PRICE` | Income, credit amount, annuity and goods price |
| `DAYS_BIRTH`, `DAYS_EMPLOYED` | Days before the application (negative). `DAYS_EMPLOYED = 365243` is an anomaly code, replaced with missing plus an indicator |
| `EXT_SOURCE_1/2/3` | External scores, often missing |
| `NAME_INCOME_TYPE`, `NAME_CONTRACT_TYPE`, `FLAG_OWN_CAR`, ... | Applicant and contract categories |

Gender (`CODE_GENDER`), age and family status are excluded from model inputs. The subgroup audit covers gender, age band and income type.

## Bureau aggregation

With real data, `bureau.csv` is aggregated to one row per applicant (credit counts, active/closed/overdue counts, maximum overdue days and similar) and left-joined. Debt and credit totals are summed with `min_count=1`, so applicants with no recorded amounts stay missing instead of 0. The debt-to-credit ratio uses only loans with both amounts recorded. The notebook asserts that the join leaves the row count unchanged, and `HAS_BUREAU_HISTORY` marks applicants with a bureau record.
