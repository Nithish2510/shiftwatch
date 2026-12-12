# Known limits and safe use

- A two-snapshot comparison does not model time, weekly seasonality, or gradual change.
- The tool does not inspect labels or outcomes and cannot tell whether model quality improved or degraded.
- Type inference uses the reference snapshot. An all-missing reference column is rejected because its intended type and baseline distribution are unknown.
- KS distance has no p-value or sample-size correction in this release.
- PSI is sensitive to bin choices, and high-cardinality categorical values are grouped after the top reference categories.
- CSV parsing is in-memory. This first version is intended for small and medium files, not multi-gigabyte streaming workloads.
- Input values are compared as provided; there is no date parsing, timezone handling, text normalization beyond trimming, or outlier filtering.
- An alert does not establish a cause, model failure, or retraining need. Validate data lineage, sample selection, and downstream performance with domain owners.
- Do not use drift scores as the sole basis for decisions about an individual person.

The included data is synthetic. Do not place confidential or personally identifying records in public repositories or issue reports.
