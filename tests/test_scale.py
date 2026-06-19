import math

import pytest

from scorecard import ScorecardScale, attribute_points, total_score_from_model


@pytest.fixture
def scale():
    # 600 points at 50:1 good:bad odds, doubling every 20 points.
    return ScorecardScale(base_score=600, base_odds=50, pdo=20)


def test_base_odds_maps_to_base_score(scale):
    assert scale.odds_to_score(50) == pytest.approx(600)


def test_doubling_odds_adds_pdo(scale):
    assert scale.odds_to_score(100) == pytest.approx(620)   # 50 -> 100 doubles
    assert scale.odds_to_score(25) == pytest.approx(580)    # halving subtracts pdo


def test_factor_and_offset():
    s = ScorecardScale(600, 50, 20)
    assert s.factor == pytest.approx(20 / math.log(2))
    assert s.offset == pytest.approx(600 - s.factor * math.log(50))


def test_score_odds_roundtrip(scale):
    for odds in (5, 50, 200, 1000):
        assert scale.score_to_odds(scale.odds_to_score(odds)) == pytest.approx(odds)


def test_pd_to_score_roundtrip(scale):
    for pd in (0.01, 0.05, 0.2, 0.5):
        score = scale.pd_to_score(pd)
        assert scale.score_to_pd(score) == pytest.approx(pd)


def test_higher_pd_lower_score(scale):
    assert scale.pd_to_score(0.02) > scale.pd_to_score(0.2)


def test_attribute_points_sum_to_total(scale):
    woes = [0.5, -0.3, 0.8]
    coefs = [0.6, 0.4, 0.9]
    intercept = -1.2
    total = total_score_from_model(woes, coefs, intercept, scale)
    # Identity: total = offset - factor*(intercept + sum(woe*coef))
    expected = scale.offset - scale.factor * (intercept + sum(w * c for w, c in zip(woes, coefs)))
    assert total == pytest.approx(expected)


def test_total_score_matches_model_pd(scale):
    # If the logistic model predicts log-odds(bad) = intercept + sum(beta*woe),
    # the scorecard total must equal pd_to_score of the model's PD.
    woes = [0.5, -0.3, 0.8]
    coefs = [0.6, 0.4, 0.9]
    intercept = -1.2
    log_odds_bad = intercept + sum(w * c for w, c in zip(woes, coefs))
    pd = 1.0 / (1.0 + math.exp(-log_odds_bad))
    total = total_score_from_model(woes, coefs, intercept, scale)
    assert total == pytest.approx(scale.pd_to_score(pd))


def test_validation():
    with pytest.raises(ValueError):
        ScorecardScale(600, -1, 20)
    with pytest.raises(ValueError):
        ScorecardScale(600, 50, 0)
    s = ScorecardScale(600, 50, 20)
    with pytest.raises(ValueError):
        s.pd_to_score(1.5)
    with pytest.raises(ValueError):
        s.odds_to_score(0)
    with pytest.raises(ValueError):
        total_score_from_model([0.1], [0.2, 0.3], -1, s)
