# sales-velocity-scorer

**Turns your daily sales metrics into one momentum score that tells you whether the business is accelerating or stalling — and won't panic over a normal weekend dip.**

```python
from sales_velocity_scorer import SalesVelocityScorer

history = [
    {"date": "2026-06-01", "revenue": 4200.0, "units_sold": 140, "conversion_rate": 2.1, "avg_order_value": 30.0},
    {"date": "2026-06-02", "revenue": 4500.0, "units_sold": 148, "conversion_rate": 2.2, "avg_order_value": 30.4},
    {"date": "2026-06-03", "revenue": 4900.0, "units_sold": 158, "conversion_rate": 2.3, "avg_order_value": 31.0},
    {"date": "2026-06-04", "revenue": 5300.0, "units_sold": 168, "conversion_rate": 2.45, "avg_order_value": 31.5},
    {"date": "2026-06-05", "revenue": 5800.0, "units_sold": 180, "conversion_rate": 2.6, "avg_order_value": 32.2},
    {"date": "2026-06-08", "revenue": 6300.0, "units_sold": 193, "conversion_rate": 2.75, "avg_order_value": 32.6},
    {"date": "2026-06-09", "revenue": 6900.0, "units_sold": 207, "conversion_rate": 2.9, "avg_order_value": 33.3},
]

print(SalesVelocityScorer().score(history))
```

## Sample output

```text
Accelerating store:
  composite_score  : 61.5
  trend            : ACCELERATING
  per_metric_scores: {'revenue': 76.05, 'units_sold': 65.64, 'conversion_rate': 57.77, 'avg_order_value': 20.74}
  seasonality_flag : NONE
  recommendation   : Momentum is strongly positive — lean into what's working.

Weekend dip:
  composite_score  : -59.9
  trend            : STALLING
  seasonality_flag : WEEKEND_DIP
  recommendation   : Likely weekend seasonality — this dip lines up with low-traffic weekend days. Compare week-over-week before reacting.
```

## How it works

1. **Per-metric velocity.** For each of `revenue`, `units_sold`, `conversion_rate`, and `avg_order_value`, a linear-regression slope is fit over the recent `window` (default 7 days) and expressed as a fraction of that metric's average level — so a 10% move in revenue and a 10% move in conversion rate count the same.
2. **Squash.** Each velocity is passed through `tanh` into a clean `-100..+100` score, so one runaway day can't dominate.
3. **Weighted composite.** Combined with weights `revenue=0.40, units_sold=0.25, conversion_rate=0.20, avg_order_value=0.15` into the headline score, which maps to a trend label.
4. **Seasonality awareness.** If the composite is negative *and* the most recent days are weekend days *and* this dataset genuinely sells less on weekends, the slowdown is tagged `WEEKEND_DIP` and the recommendation switches to "compare week-over-week before reacting" — so predictable Saturday softness doesn't trigger a false alarm.

## Interpreting the score

| Composite score | Trend | Meaning | Action |
|----------------:|-------|---------|--------|
| `+50 … +100` | **ACCELERATING** | Strong broad-based growth | Lean in, scale spend |
| `+15 … +50`  | **GROWING** | Healthy upward momentum | Keep strategy, scale gradually |
| `-15 … +15`  | **STABLE** | Flat | Hold and watch |
| `-50 … -15`  | **SLOWING** | Losing steam | Review acquisition & pricing |
| `-100 … -50` | **STALLING** | Sharp slowdown | Investigate demand/funnel/inventory |

| `seasonality_flag` | Meaning |
|--------------------|---------|
| **NONE** | No seasonal explanation for the trend |
| **WEEKEND_DIP** | The slowdown lines up with low-traffic weekend days — likely not a real decline |

## Install & run

```bash
pip install -r requirements.txt
PYTHONPATH=. python example.py
```

---

Built by Otmane Kihi — [github.com/kihioui](https://github.com/kihioui)
