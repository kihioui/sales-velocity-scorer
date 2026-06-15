"""Score sales momentum across revenue, units, conversion rate, and AOV.

Each metric's recent rate-of-change is turned into a -100..+100 velocity, the
four are combined into one composite, and the result is labelled from
ACCELERATING to STALLING. A seasonality check tags slowdowns that line up with
low-traffic weekend days, so a normal Saturday dip isn't mistaken for a stall.
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Sequence

import numpy as np

# All sales metrics are "higher is better", so none are inverted.
DEFAULT_WEIGHTS: Dict[str, float] = {
    "revenue": 0.40,
    "units_sold": 0.25,
    "conversion_rate": 0.20,
    "avg_order_value": 0.15,
}

_LABELS = [
    (50, "ACCELERATING", "Momentum is strongly positive — lean into what's working."),
    (15, "GROWING", "Healthy growth — keep current strategy and scale gradually."),
    (-15, "STABLE", "Flat — no significant change in sales momentum."),
    (-50, "SLOWING", "Sales are losing steam — review acquisition and pricing."),
    (-101, "STALLING", "Sharp slowdown — investigate demand, funnel, and inventory now."),
]


def _to_date(value) -> datetime:
    if isinstance(value, datetime):
        return value
    if hasattr(value, "isoformat") and not isinstance(value, str):
        return datetime(value.year, value.month, value.day)
    return datetime.fromisoformat(str(value))


def _metric_velocity(values: np.ndarray, sensitivity: float) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    x = np.arange(n, dtype=float)
    slope = float(np.polyfit(x, values, 1)[0])
    level = float(np.mean(np.abs(values)))
    if level == 0:
        return 0.0
    pct_change = (slope * (n - 1)) / level * 100.0
    return float(100.0 * np.tanh(pct_change / sensitivity))


def _label_for(score: float):
    for threshold, label, recommendation in _LABELS:
        if score >= threshold:
            return label, recommendation
    return _LABELS[-1][1], _LABELS[-1][2]


class SalesVelocityScorer:
    """Score sales momentum from a daily metric time series.

    Parameters
    ----------
    window:
        Most-recent days to measure velocity over (default 7).
    weights:
        Per-metric composite weights (must cover the four sales metrics).
    sensitivity:
        Percent change mapping to ~0.76 of the score range (default 50).
    """

    def __init__(self, window: int = 7, weights: Dict[str, float] | None = None, sensitivity: float = 50.0):
        self.window = max(2, int(window))
        self.weights = dict(weights) if weights else dict(DEFAULT_WEIGHTS)
        self.sensitivity = float(sensitivity)

    def score(self, history: Sequence[Dict]) -> Dict:
        """Score a list of daily dicts with keys ``date``, ``revenue``,
        ``units_sold``, ``conversion_rate``, ``avg_order_value``."""
        if not history:
            raise ValueError("history is empty")

        rows = sorted(history, key=lambda r: _to_date(r["date"]))
        recent = rows[-self.window :]

        per_metric: Dict[str, float] = {}
        for metric in self.weights:
            series = np.array([float(r[metric]) for r in recent], dtype=float)
            per_metric[metric] = round(_metric_velocity(series, self.sensitivity), 2)

        composite = round(float(sum(self.weights[m] * per_metric[m] for m in self.weights)), 2)
        label, recommendation = _label_for(composite)

        seasonality_flag = self._seasonality(rows, recent, composite)
        if seasonality_flag == "WEEKEND_DIP":
            recommendation = (
                "Likely weekend seasonality — this dip lines up with low-traffic "
                "weekend days. Compare week-over-week before reacting."
            )

        return {
            "composite_score": composite,
            "trend": label,
            "per_metric_scores": per_metric,
            "seasonality_flag": seasonality_flag,
            "recommendation": recommendation,
            "window_days": len(recent),
        }

    def _seasonality(self, all_rows, recent, composite) -> str:
        """Flag a slowdown that coincides with weekend low-traffic days."""
        if composite >= -15:  # only relevant when momentum is negative
            return "NONE"
        try:
            dates = [_to_date(r["date"]) for r in all_rows]
        except (ValueError, KeyError):
            return "NONE"

        revenue = np.array([float(r["revenue"]) for r in all_rows], dtype=float)
        weekend = np.array([d.weekday() >= 5 for d in dates])
        if weekend.sum() == 0 or (~weekend).sum() == 0:
            return "NONE"

        # Does this dataset actually sell less on weekends?
        weekend_lower = float(np.mean(revenue[weekend])) < float(np.mean(revenue[~weekend]))
        # Are the most recent (trend-driving) days weekend days?
        recent_dates = [_to_date(r["date"]) for r in recent]
        recent_is_weekend = any(d.weekday() >= 5 for d in recent_dates[-2:])

        return "WEEKEND_DIP" if (weekend_lower and recent_is_weekend) else "NONE"


def score_sales(history: Sequence[Dict], **kwargs) -> Dict:
    """Convenience wrapper around :class:`SalesVelocityScorer`."""
    return SalesVelocityScorer(**kwargs).score(history)
