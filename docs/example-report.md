# ShiftWatch drift report

- Generated: `2026-12-12T11:25:36+00:00`
- Reference rows: **12**
- Current rows: **12**
- Features: **3**
- Warnings: **0** · Critical: **2**

| Feature | Type | PSI | KS / TVD | Missing rate change | Status |
| --- | --- | ---: | ---: | ---: | --- |
| `monthly_spend` | numeric | 10.906 | 0.750 | 0.000 | **critical** |
| `visits` | numeric | 0.000 | 0.000 | 0.000 | **stable** |
| `region` | categorical | 8.290 | 0.500 | 0.000 | **critical** |

## Feature details

### monthly_spend

- Type: numeric
- PSI: 10.906
- KS distance: 0.750
- Missing rate: 0.000 → 0.000 (change 0.000)
- Status: **critical**
- Alerts: `psi_critical`, `ks_warning`

### visits

- Type: numeric
- PSI: 0.000
- KS distance: 0.000
- Missing rate: 0.000 → 0.000 (change 0.000)
- Status: **stable**

### region

- Type: categorical
- PSI: 8.290
- Total variation distance: 0.500
- Missing rate: 0.000 → 0.000 (change 0.000)
- Status: **critical**
- Alerts: `psi_critical`, `tvd_warning`

Largest category share changes:

| Category | Reference | Current | Change |
| --- | ---: | ---: | ---: |
| (other/rare) | 0.000 | 0.500 | 0.500 |
| North | 0.333 | 0.083 | -0.250 |
| West | 0.333 | 0.167 | -0.167 |
| South | 0.333 | 0.250 | -0.083 |

## Interpretation

Alerts indicate distribution differences that may deserve investigation. They do not establish model quality, causation, or the need to retrain. Review data collection changes and model performance before taking action.
