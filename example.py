"""Two scenarios: a store with accelerating sales, and a weekend dip that the
seasonality check correctly excuses."""

from sales_velocity_scorer import SalesVelocityScorer

scorer = SalesVelocityScorer(window=7)

# Scenario 1: revenue, units, conversion, and AOV all climbing.
accelerating = [
    {"date": "2026-06-01", "revenue": 4200.0, "units_sold": 140, "conversion_rate": 2.1, "avg_order_value": 30.0},
    {"date": "2026-06-02", "revenue": 4500.0, "units_sold": 148, "conversion_rate": 2.2, "avg_order_value": 30.4},
    {"date": "2026-06-03", "revenue": 4900.0, "units_sold": 158, "conversion_rate": 2.3, "avg_order_value": 31.0},
    {"date": "2026-06-04", "revenue": 5300.0, "units_sold": 168, "conversion_rate": 2.45, "avg_order_value": 31.5},
    {"date": "2026-06-05", "revenue": 5800.0, "units_sold": 180, "conversion_rate": 2.6, "avg_order_value": 32.2},
    {"date": "2026-06-08", "revenue": 6300.0, "units_sold": 193, "conversion_rate": 2.75, "avg_order_value": 32.6},
    {"date": "2026-06-09", "revenue": 6900.0, "units_sold": 207, "conversion_rate": 2.9, "avg_order_value": 33.3},
]

# Scenario 2: strong weekdays, low weekend — the last two days are Sat/Sun.
weekend_dip = [
    {"date": "2026-06-08", "revenue": 5000.0, "units_sold": 165, "conversion_rate": 2.6, "avg_order_value": 30.3},
    {"date": "2026-06-09", "revenue": 5200.0, "units_sold": 170, "conversion_rate": 2.65, "avg_order_value": 30.6},
    {"date": "2026-06-10", "revenue": 5100.0, "units_sold": 168, "conversion_rate": 2.6, "avg_order_value": 30.4},
    {"date": "2026-06-11", "revenue": 5300.0, "units_sold": 174, "conversion_rate": 2.7, "avg_order_value": 30.5},
    {"date": "2026-06-12", "revenue": 5250.0, "units_sold": 172, "conversion_rate": 2.68, "avg_order_value": 30.5},
    {"date": "2026-06-13", "revenue": 3200.0, "units_sold": 104, "conversion_rate": 1.9, "avg_order_value": 30.8},  # Sat
    {"date": "2026-06-14", "revenue": 2900.0, "units_sold": 95, "conversion_rate": 1.8, "avg_order_value": 30.5},   # Sun
]

for label, data in [("Accelerating store", accelerating), ("Weekend dip", weekend_dip)]:
    r = scorer.score(data)
    print(f"\n{label}:")
    print(f"  composite_score  : {r['composite_score']}")
    print(f"  trend            : {r['trend']}")
    print(f"  per_metric_scores: {r['per_metric_scores']}")
    print(f"  seasonality_flag : {r['seasonality_flag']}")
    print(f"  recommendation   : {r['recommendation']}")
