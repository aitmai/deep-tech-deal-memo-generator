"""Pure helpers for sector-weighted deep-tech risk scoring."""

import math
from collections.abc import Mapping


def calculate_composite_risk(risk_scores, weights):
    """Return a normalized weighted risk score on the 1–5 scale.

    Missing or malformed dimension scores use the existing neutral default (3),
    while valid numeric scores are clamped to the documented 1–5 range.
    Weights are normalized by their total so sector configurations do not
    accidentally change the scale of the composite result.
    """
    if not isinstance(weights, Mapping) or not weights:
        raise ValueError("weights must be a non-empty mapping")

    normalized_weights = {}
    for dimension, raw_weight in weights.items():
        if isinstance(raw_weight, bool):
            raise ValueError(f"weight for {dimension!r} must be a positive finite number")
        try:
            weight = float(raw_weight)
        except (TypeError, ValueError):
            raise ValueError(f"weight for {dimension!r} must be a positive finite number")
        if not math.isfinite(weight) or weight < 0:
            raise ValueError(f"weight for {dimension!r} must be a positive finite number")
        normalized_weights[dimension] = weight

    total_weight = sum(normalized_weights.values())
    if not math.isfinite(total_weight) or total_weight <= 0:
        raise ValueError("the sum of weights must be greater than zero")

    scores = risk_scores if isinstance(risk_scores, Mapping) else {}
    weighted_total = 0.0

    for dimension, weight in normalized_weights.items():
        raw_entry = scores.get(dimension, {})
        raw_score = raw_entry.get("score", 3) if isinstance(raw_entry, Mapping) else 3

        try:
            if isinstance(raw_score, bool):
                raise ValueError
            score = float(raw_score)
            if not math.isfinite(score):
                raise ValueError
        except (TypeError, ValueError):
            score = 3.0

        score = max(1.0, min(5.0, score))
        weighted_total += score * weight

    return weighted_total / total_weight
