# Scorecard Scaling

[![tests](https://github.com/ayondey47/scorecard-scaling/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/scorecard-scaling/actions/workflows/tests.yml)

The scaling step of credit **scorecard** development: map a model's log-odds / PD
onto a points scale (base score, base odds, points-to-double-odds) and back, and
allocate **per-attribute points** from WOE and logistic coefficients. Pairs with
[weight-of-evidence-iv](https://github.com/ayondey47/weight-of-evidence-iv). Pure
stdlib.

```
factor = PDO / ln(2)
offset = base_score − factor · ln(base_odds)
score  = offset + factor · ln(odds_good:bad)
```

Every **PDO** points, the good:bad odds double.

## Use it

```bash
python cli.py --demo
python cli.py --base-score 600 --base-odds 50 --pdo 20 --pd 0.05
python cli.py --base-score 600 --base-odds 50 --pdo 20 --score 660
```

```python
from scorecard import ScorecardScale, total_score_from_model

scale = ScorecardScale(base_score=600, base_odds=50, pdo=20)
scale.pd_to_score(0.05)      # PD -> points
scale.score_to_pd(660)       # points -> PD
scale.odds_to_score(100)     # 620 (one PDO above base)

# Build the total score from per-attribute WOE x coefficient:
total_score_from_model(woes=[0.5, -0.3, 0.8],
                       coefficients=[0.6, 0.4, 0.9],
                       intercept=-1.2, scale=scale)
```

## Correctness

The test suite verifies the scaling identities: base odds map to the base score,
doubling the odds adds exactly PDO points, score↔odds and PD↔score round-trip,
and — the key one — the sum of per-attribute points equals `pd_to_score` of the
PD implied by the logistic model. That ties the points allocation back to the
model's probability, which is the whole point of a scorecard.

## Tests

```bash
pytest -q
```

Python 3.10 / 3.11 / 3.12. Stdlib only.

---

*Part of a credit-risk modeling portfolio by
[Ayon Dey](https://github.com/ayondey47). MIT licensed.*
