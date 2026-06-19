"""Scorecard scaling CLI.

    python cli.py --demo
    python cli.py --base-score 600 --base-odds 50 --pdo 20 --pd 0.05
    python cli.py --base-score 660 --base-odds 72 --pdo 40 --score 700
"""
from __future__ import annotations

import argparse

from scorecard import ScorecardScale


def main(argv=None):
    parser = argparse.ArgumentParser(description="Credit scorecard scaling")
    parser.add_argument("--base-score", type=float, default=600)
    parser.add_argument("--base-odds", type=float, default=50)
    parser.add_argument("--pdo", type=float, default=20)
    parser.add_argument("--pd", type=float, help="convert a PD to a score")
    parser.add_argument("--score", type=float, help="convert a score to a PD")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args(argv)

    scale = ScorecardScale(args.base_score, args.base_odds, args.pdo)

    if args.demo:
        print(f"Scale: base {args.base_score:.0f} @ {args.base_odds:.0f}:1 odds, "
              f"PDO {args.pdo:.0f}")
        print(f"  factor {scale.factor:.3f}  offset {scale.offset:.3f}\n")
        print(f"  {'PD':>7} {'score':>7} {'odds(good:bad)':>15}")
        for pd in (0.50, 0.20, 0.10, 0.05, 0.02, 0.01):
            sc = scale.pd_to_score(pd)
            print(f"  {pd:>7.2%} {sc:>7.0f} {scale.score_to_odds(sc):>15.1f}")
        return

    if args.pd is not None:
        print(f"PD {args.pd:.2%} -> score {scale.pd_to_score(args.pd):.1f}")
    if args.score is not None:
        print(f"score {args.score:.0f} -> PD {scale.score_to_pd(args.score):.2%}")
    if args.pd is None and args.score is None:
        parser.print_help()


if __name__ == "__main__":
    main()
