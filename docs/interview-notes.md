# Interview notes

## 30-second overview

“I built ShiftWatch, a Python command-line tool that compares a baseline CSV with a recent snapshot to identify tabular input drift. It checks schema compatibility, infers feature types from the reference data, computes PSI and KS distance for numeric features, and PSI and total variation distance for categorical features. It also tracks missing-rate changes and exports JSON or Markdown. I kept the calculations dependency-free and covered the input rules and CLI with unit tests.”

## Questions to prepare for

### Why compare to a reference snapshot?

It creates a fixed baseline so current values are evaluated using the same feature definitions and numeric cut points. If the reference changes silently, the meaning of the metric can change too.

### Why use both PSI and KS distance for numeric features?

PSI gives a bucket-level view that is straightforward to summarize. KS distance compares empirical CDFs without a histogram. They provide different views, and neither metric alone proves that a model is less accurate.

### Why use TVD for categories?

TVD summarizes total probability-mass movement across the category distribution. It is bounded between zero and one and is easy to compare across features.

### How are unseen categories handled?

The most common reference categories are kept individually up to a configured limit. Remaining categories, including current-only values, are combined in an “other/rare” bucket to bound report size.

### What would you add next?

I would add streaming for larger files, explicit schema/type manifests, confidence intervals or resampling, and connectors that attach model-performance labels. I would first define how those additions would be validated and how alert thresholds map to a team's review process.

## Tamil-la interview answer

“ShiftWatch-na reference CSV-um current CSV-um compare panni input data distribution change aagirukka nu kaattura Python CLI tool. Numeric columns-ku PSI, KS distance; category columns-ku PSI, TVD; missing value rate-um report pannum. Schema mismatch irundha compare pannaama error kudukkum. JSON/Markdown report generate pannum. Ithu model accuracy-ai prove pannaadhu; investigate panna signal mattum.”
