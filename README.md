# ShiftWatch

ShiftWatch is a small, explainable data-drift monitor for tabular machine-learning inputs. Give it a **reference CSV** that represents the data used during model development and a **current CSV** to inspect. It validates their schemas, compares each feature, and writes a JSON and/or Markdown report without requiring NumPy, pandas, or a network connection.

> The included customer data is synthetic and exists only to demonstrate the workflow.

## Why ShiftWatch

A model can receive different data after deployment even when its code has not changed. ShiftWatch helps surface changes in feature distributions and missing values before a team decides whether to investigate, retrain, or take another action. It describes input drift; it does not measure model accuracy or explain why a change happened.

## Features

- Reads UTF-8 CSV files, including files with a byte-order mark.
- Checks column names and row availability before comparing data.
- Infers numeric and categorical features from the reference data.
- Reports numeric Population Stability Index (PSI), two-sample Kolmogorov–Smirnov (KS) distance, and missing-rate change.
- Reports categorical PSI, total variation distance (TVD), top category-share changes, and missing-rate change.
- Configurable histogram bins, category limit, and warning thresholds.
- Writes structured JSON and readable Markdown; can also print a compact summary.
- Deterministic, standard-library-only implementation with tests and runnable examples.

## Install

Python 3.11 or newer is required.

```bash
python -m pip install .
```

To use from a source checkout without installing (PowerShell):

```powershell
$env:PYTHONPATH = "src"
python -m shiftwatch --help
```

## Quick start

```bash
shiftwatch compare \
  --reference examples/reference.csv \
  --current examples/current.csv \
  --json reports/drift.json \
  --markdown reports/drift.md
```

PowerShell:

```powershell
python -m shiftwatch compare `
  --reference examples/reference.csv `
  --current examples/current.csv `
  --json reports/drift.json `
  --markdown reports/drift.md
```

Exit code is `0` when the comparison completed. Add `--fail-on-alert` to return `2` when at least one feature crosses a configured warning threshold, which is useful in a scheduled job. Invalid input returns `1` with a readable error.

## Thresholds and options

```bash
shiftwatch compare --help
```

| Option | Default | Meaning |
| --- | ---: | --- |
| `--bins` | `10` | Maximum number of reference quantile intervals for numeric PSI. |
| `--max-categories` | `50` | Number of most frequent reference categories kept separately; the rest are grouped as other. |
| `--psi-warning` | `0.10` | PSI value at which a feature receives a warning. |
| `--psi-critical` | `0.25` | PSI value at which a feature is marked critical. |
| `--ks-warning` | `0.10` | Numeric KS distance warning threshold. |
| `--tvd-warning` | `0.10` | Categorical TVD warning threshold. |
| `--missing-warning` | `0.10` | Absolute change in missing-rate warning threshold. |

These are investigation triggers, not universal definitions of meaningful drift. Pick thresholds using the data volume, feature behavior, model risk, and the cost of false alarms.

## Example output

The bundled example shifts the synthetic `monthly_spend` and `region` features. A summary looks like this:

```text
ShiftWatch comparison complete
Reference rows: 12 | Current rows: 12
Features: 3 | Warnings: 0 | Critical: 2

Feature          Type       PSI     KS/TVD  Missing Δ  Status
monthly_spend    numeric   10.91    0.75    0.00       critical
region           categorical 8.29  0.50    0.00       critical
visits           numeric    0.00    0.00    0.00       stable
```

Exact values are computed from the checked-in example files. Generate reports with the quick-start command to see the full feature details.

## Metrics in plain language

- **PSI:** compares the share of records in reference-derived bins or categories. It is symmetric in this implementation and uses a small smoothing constant so empty buckets remain computable.
- **KS distance:** the largest vertical gap between two empirical cumulative distributions for numeric values. It is a distance, not a p-value or a significance test.
- **TVD:** half the sum of absolute share differences across categorical values. It ranges from 0 (same distribution) to 1 (no overlap).
- **Missing-rate change:** current missing share minus reference missing share. The alert threshold uses the absolute change, while the report retains the signed direction.

## Repository map

```text
src/shiftwatch/   CSV loading, metrics, comparison engine, reports, and CLI
tests/            standard-library unit and command-line tests
examples/         small synthetic reference/current CSV files
docs/             design, metric definitions, limits, and interview notes
```

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

## Known limits

ShiftWatch compares one snapshot with another. It does not ingest streams, detect seasonality, adjust for sampling bias, evaluate labels or model performance, infer causal explanations, or automatically retrain a model. Numeric PSI depends on bins derived from reference quantiles; categoricals beyond the configured top reference values are grouped together. See [design](docs/design.md), [metrics](docs/metrics.md), and [known limits](docs/limits.md).

Use the report as a prompt for investigation. A drift alert alone is not a reason to block a person, deny a service, or deploy a new model.

