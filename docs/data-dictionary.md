# Example data dictionary

The two checked-in CSVs are synthetic. They contain 12 rows each and share the same three feature columns.

| Column | Type | Example meaning |
| --- | --- | --- |
| `monthly_spend` | Numeric | Synthetic monthly customer spend units. |
| `visits` | Numeric | Synthetic count of visits in a sample period. |
| `region` | Categorical | Synthetic region label. The current snapshot adds `East`. |

`monthly_spend` shifts upward and `region` changes mix in the current file. `visits` is intentionally unchanged, so the example shows a stable as well as drifted feature. Values are invented for demonstration and are not real customer or financial records.
