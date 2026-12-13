# Backtest — breadth vs. situational z vs. sweep z

Walk-forward, test seasons 2019, 2021, 2022, 2023, 2024, 2025, 2026; 2020 excluded from both the test set and every history pool. Each week is built exactly as the live report: history = all earlier seasons, rolling window target week ±4, same cuts, same survival test (hold-out halves split the available history seasons at the midpoint), same per-week standardization. Lines and results are nflverse closing lines, so this reads the signals against the close, not the Thursday snapshot the live report uses.

Each signal picks on its own: per game, the side (or total direction) with the higher value of that signal. A tie makes no pick — sweep z is 0 on both sides whenever no surviving cut is true, so it picks far fewer games. Totals: over and under are exact mirrors on all three signals, so the pick is the sign. Sides: situational z and breadth are computed separately for each side, sweep z is mirrored. Nothing is filtered, thresholded or tuned. Units assume −110 both ways (52.38% breakeven).

### History behind each test season

| Season | History | Weeks | Surviving favorite cuts / week | Surviving over cuts + pairs / week |
|---|---|---|---|---|
| 2019 | 2015–18 | 17 | 19.5 | 45.0 |
| 2021 | 2015–19 | 18 | 22.9 | 50.4 |
| 2022 | 2015–21 excl. 2020 | 18 | 20.7 | 35.5 |
| 2023 | 2015–22 excl. 2020 | 18 | 18.3 | 22.3 |
| 2024 | 2015–23 excl. 2020 | 18 | 16.5 | 27.7 |
| 2025 | 2015–24 excl. 2020 | 18 | 12.7 | 24.3 |
| 2026 | 2015–25 excl. 2020 | 14 | 13.5 | 37.2 |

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

## Totals (O/U)

1818 games with a result.

### All picks

| Signal | Games picked | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|
| Situational z | 1818 | 880–926–12 | 48.7% | −1.08 | 1806 | −138.6 | −0.070 |
| Sweep z | 1731 | 858–862–11 | 49.9% | −0.10 | 1720 | −90.2 | −0.048 |
| Breadth | 1818 | 882–924–12 | 48.8% | −0.99 | 1806 | −134.4 | −0.068 |
| Combined score | 1818 | 902–904–12 | 49.9% | −0.05 | 1806 | −92.4 | −0.047 |

### By season

| Season | Situational z | Sweep z | Breadth | Combined score |
|---|---|---|---|---|
| 2019 | 116–139–1 45.5% | 119–135–1 46.9% | 117–138–1 45.9% | 117–138–1 45.9% |
| 2021 | 127–142–3 47.2% | 132–136–3 49.3% | 128–141–3 47.6% | 128–141–3 47.6% |
| 2022 | 140–128–3 52.2% | 122–139–3 46.7% | 139–129–3 51.9% | 139–129–3 51.9% |
| 2023 | 141–129–2 52.2% | 133–121–2 52.4% | 142–128–2 52.6% | 140–130–2 51.9% |
| 2024 | 138–131–3 51.3% | 135–125–2 51.9% | 137–132–3 50.9% | 145–124–3 53.9% |
| 2025 | 134–138 49.3% | 123–112 52.3% | 133–139 48.9% | 140–132 51.5% |
| 2026 | 84–119 41.4% | 94–94 50.0% | 86–117 42.4% | 93–110 45.8% |

### By size of the signal gap

Gap = picked candidate's standardized value minus the other side's. Terciles are cut separately for each signal over all of its picks (low / mid / high).

| Signal | Tercile | Gap range | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|---|
| Situational z | low | 0.00–1.45 | 279–323–4 | 46.3% | −1.79 | 602 | −76.3 | −0.115 |
| Situational z | mid | 1.45–2.26 | 307–293–6 | 51.2% | +0.57 | 600 | −15.3 | −0.023 |
| Situational z | high | 2.26–4.59 | 294–310–2 | 48.7% | −0.65 | 604 | −47.0 | −0.071 |
| Sweep z | low | 0.00–1.00 | 290–282–5 | 50.7% | +0.33 | 572 | −20.2 | −0.032 |
| Sweep z | mid | 1.00–2.12 | 278–295–4 | 48.5% | −0.71 | 573 | −46.5 | −0.074 |
| Sweep z | high | 2.12–6.37 | 290–285–2 | 50.4% | +0.21 | 575 | −23.5 | −0.037 |
| Breadth | low | 0.09–1.55 | 281–321–4 | 46.7% | −1.63 | 602 | −72.1 | −0.109 |
| Breadth | mid | 1.55–2.27 | 305–296–5 | 50.7% | +0.37 | 601 | −20.6 | −0.031 |
| Breadth | high | 2.27–4.35 | 296–307–3 | 49.1% | −0.45 | 603 | −41.7 | −0.063 |
| Combined score | low | 0.00–1.30 | 299–303–4 | 49.7% | −0.16 | 602 | −34.3 | −0.052 |
| Combined score | mid | 1.30–2.08 | 322–281–3 | 53.4% | +1.67 | 603 | +12.9 | +0.019 |
| Combined score | high | 2.08–3.88 | 281–320–5 | 46.8% | −1.59 | 601 | −71.0 | −0.107 |

### By direction picked

| Signal | Pick | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|
| Situational z | over | 199–234–4 | 46.0% | −1.68 | 433 | −58.4 | −0.123 |
| Situational z | under | 681–692–8 | 49.6% | −0.30 | 1373 | −80.2 | −0.053 |
| Sweep z | over | 422–434–4 | 49.3% | −0.41 | 856 | −55.4 | −0.059 |
| Sweep z | under | 436–428–7 | 50.5% | +0.27 | 864 | −34.8 | −0.037 |
| Breadth | over | 197–230–4 | 46.1% | −1.60 | 427 | −56.0 | −0.119 |
| Breadth | under | 685–694–8 | 49.7% | −0.24 | 1379 | −78.4 | −0.052 |
| Combined score | over | 244–257–4 | 48.7% | −0.58 | 501 | −38.7 | −0.070 |
| Combined score | under | 658–647–8 | 50.4% | +0.30 | 1305 | −53.7 | −0.037 |

### Agreement between signals

When two signals pick the same side, the record of that shared pick; when they split, the record of each signal's own pick (the two are mirror images, pushes aside). Games where either signal made no pick are left out of that pair.

| Signals | Case | Record | Pct | z vs 50% | n | Units at −110 | ROI |
|---|---|---|---|---|---|---|---|
| Situational z + Sweep z | agree | 626–649–9 | 49.1% | −0.64 | 1275 | −87.9 | −0.063 |
| Situational z + Sweep z | split: Situational z's pick | 213–232–2 | 47.9% | −0.90 | 445 | −42.2 | −0.086 |
| Situational z + Breadth | agree | 876–920–12 | 48.8% | −1.04 | 1796 | −136.0 | −0.069 |
| Situational z + Breadth | split: Situational z's pick | 4–6 | 40.0% | −0.63 | 10 | −2.6 | −0.236 |
| Sweep z + Breadth | agree | 626–647–9 | 49.2% | −0.59 | 1273 | −85.7 | −0.061 |
| Sweep z + Breadth | split: Sweep z's pick | 232–215–2 | 51.9% | +0.80 | 447 | −4.5 | −0.009 |
| all three | agree | 625–644–9 | 49.3% | −0.53 | 1269 | −83.4 | −0.060 |

### How correlated the signals are

Spearman correlation, across games, of each signal's over-minus-under difference.

|  | Situational z | Sweep z | Breadth |
|---|---|---|---|
| Situational z | +1.00 | +0.68 | +0.97 |
| Sweep z | +0.68 | +1.00 | +0.67 |
| Breadth | +0.97 | +0.67 | +1.00 |
