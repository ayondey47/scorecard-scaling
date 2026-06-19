"""Scorecard scaling math.

A scorecard maps the log-odds of being "good" onto a points scale defined by:

* **base_score** -- the score at the **base_odds**,
* **base_odds**  -- the good:bad odds at the base score,
* **pdo**        -- Points to Double the Odds.

    factor = pdo / ln(2)
    offset = base_score - factor * ln(base_odds)
    score  = offset + factor * ln(odds_good_to_bad)

Every `pdo` points the good:bad odds double. Per-attribute points come from the
WOE of the chosen bin and the logistic-regression coefficient (Siddiqi's
allocation), and sum to the total score.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class ScorecardScale:
    base_score: float
    base_odds: float       # good:bad odds at base_score (e.g. 50 means 50:1)
    pdo: float             # points to double the odds

    def __post_init__(self):
        if self.base_odds <= 0:
            raise ValueError("base_odds must be positive")
        if self.pdo == 0:
            raise ValueError("pdo must be non-zero")
        self.factor = self.pdo / math.log(2.0)
        self.offset = self.base_score - self.factor * math.log(self.base_odds)

    def odds_to_score(self, odds: float) -> float:
        if odds <= 0:
            raise ValueError("odds must be positive")
        return self.offset + self.factor * math.log(odds)

    def score_to_odds(self, score: float) -> float:
        return math.exp((score - self.offset) / self.factor)

    def pd_to_score(self, pd: float) -> float:
        """Score from a probability of default (PD = probability of 'bad')."""
        if not 0.0 < pd < 1.0:
            raise ValueError("pd must be in (0, 1)")
        odds_good_to_bad = (1.0 - pd) / pd
        return self.odds_to_score(odds_good_to_bad)

    def score_to_pd(self, score: float) -> float:
        odds = self.score_to_odds(score)
        return 1.0 / (1.0 + odds)


def attribute_points(woe: float, coefficient: float, intercept: float,
                     n_characteristics: int, scale: ScorecardScale) -> float:
    """Points contributed by one characteristic's selected bin (Siddiqi).

        points = -(woe*beta + intercept/n) * factor + offset/n
    """
    if n_characteristics < 1:
        raise ValueError("n_characteristics must be >= 1")
    return (-(woe * coefficient + intercept / n_characteristics) * scale.factor
            + scale.offset / n_characteristics)


def total_score_from_model(woes: list[float], coefficients: list[float],
                           intercept: float, scale: ScorecardScale) -> float:
    """Total scorecard score = sum of per-attribute points across all characteristics."""
    if len(woes) != len(coefficients):
        raise ValueError("woes and coefficients must be the same length")
    n = len(woes)
    return sum(
        attribute_points(w, c, intercept, n, scale)
        for w, c in zip(woes, coefficients)
    )
