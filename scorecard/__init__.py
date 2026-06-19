"""Credit scorecard scaling: map model log-odds / PD onto scorecard **points**
(base score, base odds, points-to-double-odds) and back, plus per-attribute point
allocation from WOE and logistic coefficients."""

from .scale import (
    ScorecardScale,
    attribute_points,
    total_score_from_model,
)

__all__ = ["ScorecardScale", "attribute_points", "total_score_from_model"]
