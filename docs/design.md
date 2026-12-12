# Design notes

## Comparison flow

1. Read both CSVs as UTF-8 with BOM support. Skip fully blank lines, reject duplicate or blank headers, and reject rows with the wrong width.
2. Confirm both snapshots have the same column names. Column order may differ because comparisons use names.
3. Infer each feature type from non-missing reference values. A column is numeric only when all present reference values parse as finite numbers.
4. Exclude recognized missing tokens from distribution metrics, then report missingness as a share of all rows.
5. Compute metrics with fixed reference-derived numeric quantile edges or bounded categorical buckets.
6. Apply configured thresholds and render a report. The engine does not perform a model action.

## Numeric PSI

Quantile cut values are learned only from the reference snapshot. Both snapshots are assigned to those same intervals, including out-of-range current values. This makes the comparison reproducible and makes the reference the baseline. Empty bins use an epsilon of `1e-6` before normalization.

## Categorical grouping

The most frequent reference categories are represented individually, up to `max_categories`. Less frequent values and values only seen in the current snapshot share an `(other/rare)` bucket. This caps report size and avoids a giant histogram for high-cardinality identifiers. Do not use an ID as a categorical signal when it is not a meaningful feature.

## Determinism

Given the same rows and options, the feature order follows the reference header, quantile boundaries are stable, and metrics are deterministic. `generated_at` naturally varies by run.
