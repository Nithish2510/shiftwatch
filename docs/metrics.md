# Metric definitions

## Population Stability Index (PSI)

For aligned buckets with reference proportions `pᵢ` and current proportions `qᵢ`, ShiftWatch calculates:

```text
Σ (qᵢ − pᵢ) × ln(qᵢ / pᵢ)
```

Numeric buckets come from reference quantiles. Categorical buckets keep frequent reference values and combine the remaining values. A small epsilon is added to every bucket so a zero-count bucket does not cause a logarithm error. PSI is a heuristic, and its interpretation depends on bucket design and sample size.

## Kolmogorov–Smirnov distance

The numeric KS distance is the maximum absolute difference between the two empirical cumulative distribution functions. ShiftWatch reports a value from 0 to 1. It does not calculate a p-value, confidence interval, or statistical-significance claim.

## Total variation distance

For categorical distributions, TVD is half of the sum of absolute probability differences over the union of categories. It ranges from 0 to 1 and can be read as the share of probability mass that would need to be moved to make the two distributions equal.

## Missing-rate change

The report contains `current missing rate - reference missing rate`. A positive value means more current values are missing; the warning test uses its absolute value. Recognized missing strings are empty, `na`, `n/a`, `null`, `none`, and `nan`, compared without case sensitivity.

## Alert semantics

Thresholds are operational flags, not statistical guarantees. PSI critical or twice a configured KS/TVD/missingness warning threshold makes a feature critical. Any other threshold crossing makes it a warning. A large sample can make small, low-impact changes visible, while a small sample can hide important changes.
