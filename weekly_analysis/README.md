# Weekly situational report

Rebuilds the Week 8 2026 "Full analysis" for any week. It produces a combined ranking, the favorite-only and over sweeps with hold-out survival tests, and one SDQL-style file per game.

Python 3 with pandas, numpy and reportlab. Data comes from nflverse: `games.csv`, `play_by_play_<season>`, and `stats_team_week_<season>`. Files cache to `cache/`, which git ignores.

```bash
python3 run.py --week 14 --unplayed          # games without a final score only
python3 run.py --week 15 --refresh           # re-pull current-season lines, pbp, box stats; full slate
python3 run.py --week 15 --window 3          # target ±3 instead of the default ±4
```

Output goes to `reports/<season>_wk<NN>/`:
- `Week<N>_<season>_full_analysis.pdf`: the combined report.
- `summary.md`: the ranking, sweeps and the game index.
- `games/<season>_<wk>_<AWAY>_<HOME>.md`: one read per game.
- `ranking_sides.csv` and `ranking_totals.csv`

If the target week has no spread or total in `games.csv` yet, the run stops with a message. Rerun with `--refresh` once lines post.

## Method
- **Window:** target week ±`window` (default 4, capped at 1–18), regular season, history from 2015 through last season. Hold-out halves are 2015–20 and 2021–last.
- **Survival test:** n ≥ 40, |pct − 50%| ≥ 4 points, both halves lean the same way by 2+ points, and at least 60% of seasons agree.
- **Favorite score:** signed sum of z over the surviving favorite cuts that are true for that favorite. **Over score:** sum of z over the surviving single cuts plus the surviving two-way over pairs.
- **Side read:** spot anchors (role, slot + role, site + line bucket, slot + line bucket), then first-, second- and third-order conditionals on those anchors. It also includes the prior-game chain (A with the line bucket, B without it), drop-one, total read, checklist, and a greedy stack with n ≥ 10.
- **Ranking:** Score = (Strength + Breadth) / 2.
  - Strength = mean of the standardized situational z and the standardized sweep z.
  - Breadth = standardized net count of cuts for minus cuts against.
  - Sides are standardized against sides and totals against totals. Each game keeps one side and one total direction.

## Data definitions
- **Box score:** off yards = passing + rushing yards. TO = interceptions + sack, rush and receiving fumbles lost.
- **EPA:** from play-by-play, over pass and run plays. SR is the success rate on those same plays.
- **Travel:** great-circle miles from the team's home stadium to the game site, using the built-in stadium table.

## Backtest

```bash
python3 backtest.py              # 2019 and 2021-2026, 2020 excluded from tests and history
python3 backtest.py --reuse      # re-summarize reports/backtest/candidates.csv
```

This writes `reports/backtest/backtest_sides.pdf` and `backtest_totals.pdf`. Each walk-forward week uses only earlier seasons as history.
