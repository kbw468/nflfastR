# Backtest, sides (ATS) — breadth vs. situational z vs. sweep z

Walk-forward, test seasons 2019, 2021, 2022, 2023, 2024, 2025, 2026; 2020 excluded from both the test set and every history pool. Each week is built exactly as the live report: history = all earlier seasons, rolling window target week ±4, same cuts, same survival test (hold-out halves split the available history seasons at the midpoint), same per-week standardization. Lines and results are nflverse closing lines, so this reads the signals against the close, not the Thursday snapshot the live report uses.

Each signal picks on its own: per game, the side with the higher value of that signal. A tie makes no pick — sweep z is 0 on both sides whenever no surviving cut is true, so it picks fewer games. Situational z and breadth are computed separately for each side; sweep z is mirrored (favorite score vs. its negative for the dog). Nothing is filtered, thresholded or tuned. Units assume −110 both ways (52.38% breakeven).

### History behind each test season

| Season | History | Weeks | Surviving favorite cuts / week |
|---|---|---|---|
| 2019 | 2015–18 | 17 | 19.5 |
| 2021 | 2015–19 | 18 | 22.9 |
| 2022 | 2015–21 excl. 2020 | 18 | 20.7 |
| 2023 | 2015–22 excl. 2020 | 18 | 18.3 |
| 2024 | 2015–23 excl. 2020 | 18 | 16.5 |
| 2025 | 2015–24 excl. 2020 | 18 | 12.7 |
| 2026 | 2015–25 excl. 2020 | 14 | 13.5 |

Fewer history seasons make the 60%-of-seasons test easier to pass, so early test years carry more surviving cuts and larger sweep z. Standardization is per week, so this changes how often sweep z picks, not its scale against the other two signals.

## Sides (ATS)

1818 games with a result.

### All picks

| Signal | Games picked | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|
| Situational z | 1818 | 889–879–50 | 50.3% | +0.24 | 1768 | −77.9 | −0.040 |
| Sweep z | 1626 | 811–768–47 | 51.4% | +1.08 | 1579 | −33.8 | −0.019 |
| Breadth | 1784 | 850–884–50 | 49.0% | −0.82 | 1734 | −122.4 | −0.064 |
| Combined score | 1818 | 903–865–50 | 51.1% | +0.90 | 1768 | −48.5 | −0.025 |

### By season

| Season | Situational z | Sweep z | Breadth | Combined score |
|---|---|---|---|---|
| 2019 | 111–135–10 45.1% | 124–109–10 53.2% | 104–137–10 43.2% | 120–126–10 48.8% |
| 2021 | 138–130–4 51.5% | 136–117–3 53.8% | 129–137–4 48.5% | 139–129–4 51.9% |
| 2022 | 140–121–10 53.6% | 127–113–8 52.9% | 136–120–10 53.1% | 141–120–10 54.0% |
| 2023 | 144–114–14 55.8% | 108–111–14 49.3% | 146–110–14 57.0% | 144–114–14 55.8% |
| 2024 | 133–135–4 49.6% | 124–116–4 51.7% | 122–138–4 46.9% | 131–137–4 48.9% |
| 2025 | 136–135–1 50.2% | 112–121–1 48.1% | 132–134–1 49.6% | 138–133–1 50.9% |
| 2026 | 87–109–7 44.4% | 80–81–7 49.7% | 81–108–7 42.9% | 90–106–7 45.9% |

### By size of the signal gap

Gap = picked candidate's standardized value minus the other side's. Terciles are cut separately for each signal over all of its picks (low / mid / high).

| Signal | Tercile | Gap range | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|---|
| Situational z | low | 0.00–0.72 | 291–296–19 | 49.6% | −0.21 | 587 | −34.6 | −0.054 |
| Situational z | mid | 0.72–1.72 | 296–297–13 | 49.9% | −0.04 | 593 | −30.7 | −0.047 |
| Situational z | high | 1.72–6.55 | 302–286–18 | 51.4% | +0.66 | 588 | −12.6 | −0.019 |
| Sweep z | low | 0.00–1.50 | 274–254–14 | 51.9% | +0.87 | 528 | −5.4 | −0.009 |
| Sweep z | mid | 1.50–2.23 | 272–253–17 | 51.8% | +0.83 | 525 | −6.3 | −0.011 |
| Sweep z | high | 2.23–6.62 | 265–261–16 | 50.4% | +0.17 | 526 | −22.1 | −0.038 |
| Breadth | low | 0.05–0.79 | 251–323–21 | 43.7% | −3.01 | 574 | −104.3 | −0.165 |
| Breadth | mid | 0.79–1.73 | 295–288–11 | 50.6% | +0.29 | 583 | −21.8 | −0.034 |
| Breadth | high | 1.73–6.00 | 304–273–18 | 52.7% | +1.29 | 577 | +3.7 | +0.006 |
| Combined score | low | 0.00–0.65 | 302–289–15 | 51.1% | +0.53 | 591 | −15.9 | −0.024 |
| Combined score | mid | 0.65–1.47 | 294–292–20 | 50.2% | +0.08 | 586 | −27.2 | −0.042 |
| Combined score | high | 1.48–4.72 | 307–284–15 | 51.9% | +0.95 | 591 | −5.4 | −0.008 |

### By what was picked

| Signal | Pick | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|
| Situational z | favorite | 398–410–26 | 49.3% | −0.42 | 808 | −53.0 | −0.060 |
| Situational z | dog | 491–469–24 | 51.1% | +0.71 | 960 | −24.9 | −0.024 |
| Situational z | home team | 452–474–25 | 48.8% | −0.72 | 926 | −69.4 | −0.068 |
| Situational z | road team | 419–384–24 | 52.2% | +1.24 | 803 | −3.4 | −0.004 |
| Sweep z | favorite | 315–307–19 | 50.6% | +0.32 | 622 | −22.7 | −0.033 |
| Sweep z | dog | 496–461–28 | 51.8% | +1.13 | 957 | −11.1 | −0.011 |
| Sweep z | home team | 338–348–19 | 49.3% | −0.38 | 686 | −44.8 | −0.059 |
| Sweep z | road team | 448–408–27 | 52.3% | +1.37 | 856 | −0.8 | −0.001 |
| Breadth | favorite | 365–399–23 | 47.8% | −1.23 | 764 | −73.9 | −0.088 |
| Breadth | dog | 485–485–27 | 50.0% | +0.00 | 970 | −48.5 | −0.045 |
| Breadth | home team | 430–470–24 | 47.8% | −1.33 | 900 | −87.0 | −0.088 |
| Breadth | road team | 405–393–25 | 50.8% | +0.42 | 798 | −27.3 | −0.031 |
| Combined score | favorite | 388–386–23 | 50.1% | +0.07 | 774 | −36.6 | −0.043 |
| Combined score | dog | 515–479–27 | 51.8% | +1.14 | 994 | −11.9 | −0.011 |
| Combined score | home team | 439–456–22 | 49.1% | −0.57 | 895 | −62.6 | −0.064 |
| Combined score | road team | 437–397–27 | 52.4% | +1.39 | 834 | +0.3 | +0.000 |

### Agreement between signals

When two signals pick the same side, the record of that shared pick; when they split, the record of each signal's own pick (the two are mirror images, pushes aside). Games where either signal made no pick are left out of that pair.

| Signals | Case | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|
| Situational z + Sweep z | agree | 462–439–22 | 51.3% | +0.77 | 901 | −20.9 | −0.021 |
| Situational z + Sweep z | split: Situational z's pick | 329–349–25 | 48.5% | −0.77 | 678 | −54.9 | −0.074 |
| Situational z + Breadth | agree | 797–809–47 | 49.6% | −0.30 | 1606 | −92.9 | −0.053 |
| Situational z + Breadth | split: Situational z's pick | 75–53–3 | 58.6% | +1.94 | 128 | +16.7 | +0.119 |
| Sweep z + Breadth | agree | 438–431–25 | 50.4% | +0.24 | 869 | −36.1 | −0.038 |
| Sweep z + Breadth | split: Sweep z's pick | 360–316–22 | 53.3% | +1.69 | 676 | +12.4 | +0.017 |
| all three | agree | 419–400–22 | 51.2% | +0.66 | 819 | −21.0 | −0.023 |

### How correlated the signals are

Spearman correlation, across games, of each signal's favorite-minus-dog difference.

|  | Situational z | Sweep z | Breadth |
|---|---|---|---|
| Situational z | +1.00 | +0.19 | +0.97 |
| Sweep z | +0.19 | +1.00 | +0.17 |
| Breadth | +0.97 | +0.17 | +1.00 |
