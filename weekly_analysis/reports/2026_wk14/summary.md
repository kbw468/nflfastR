# Week 14 2026 — Full analysis

1. Rankings with method, sides and totals separately. 2. Favorite and over sweeps, weeks 10–18. 3. Game files.

# Week 14 2026 — Rankings, signal strength and breadth

Lines from nflverse games.csv, snapshot Dec 13. Window weeks 10–18, 2015–25, rolling (target week ±4). Equal weight: Score = (Strength + Breadth) ÷ 2; Strength = average of standardized anchor-adjusted situational z and standardized sweep z; Breadth = standardized net cuts for minus against; sides are standardized and ranked against sides, totals against totals; one side and one total direction per game (the higher-scoring of the two). Situational z for a side = sum of anchor-adjusted z over its first-order conditionals (n ≥ 10); for a total = sum of z over the top 25 rows of its total read. Breadth counts cuts at |z| ≥ 0.5 (sides) or ≥ 1 (totals).

## Sides

| # | Play | Score | Strength | Breadth for / against | Situational z | Sweep z |
|---|---|---|---|---|---|---|
| 1 | SEA −9.5 | +1.04 | +1.14 | 23 / 8 | +14.7 | +1.1 |
| 2 | LAC +3.0 | +0.86 | +1.28 | 27 / 18 | +11.2 | +1.6 |
| 3 | SF −4.5 | +0.73 | +0.45 | 26 / 10 | +13.4 | +0.0 |
| 4 | PIT +6.5 | +0.67 | +0.40 | 26 / 11 | +12.2 | +0.0 |
| 5 | GB +2.5 | +0.40 | +0.26 | 17 / 7 | +9.0 | +0.0 |

## Totals

| # | Play | Score | Strength | Breadth for / against | Situational z | Sweep z |
|---|---|---|---|---|---|---|
| 1 | LAC at LV under 43.5 | +1.63 | +1.84 | 22 / 3 | +47.7 | +3.3 |
| 2 | PIT at JAX under 37.5 | +1.08 | +0.90 | 21 / 4 | +29.7 | +1.3 |
| 3 | LA at SF under 46.5 | +0.64 | +0.46 | 18 / 7 | +25.5 | +0.1 |
| 4 | BUF at GB under 51.5 | +0.51 | +0.20 | 18 / 7 | +21.4 | −0.5 |
| 5 | NYG at SEA over 39.5 | +0.20 | +0.17 | 14 / 11 | +10.3 | +0.0 |

# Week 14 2026 — Favorite-only sweep and Over sweep

Window: weeks 10–18, 2015–25 (rolling, 4 weeks either side of week 14, regular season), league-wide. Favorites = line < 0 at any site. Strength: z = (pct − 50%) ÷ √(0.25 ÷ n), the binomial z-score against a coin flip; |z| ≥ 2 is roughly the 5% level, ≥ 3 the 0.3% level. Breadth: the two hold-out halves (2015–20, 2021–25) and the count of seasons in which the cut sat on the same side of 50%. A cut survives when n ≥ 40, full-window pct is at least 4 points off 50%, both halves lean the same way by 2+ points, and at least 60% of seasons agree. Everything else is marked noise regardless of how the full-window number looks.

## 1. Favorites, all cuts

Base population: all favorites, weeks 10–18, 2015–25: ATS 681–692–40 (49.6%, n=1373), z −0.30. Every cut below is read against that base.

### Site, line and venue

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| fav −3.5 to −6.5 | 222–243–3 | 47.7% | −0.97 | 112–129–3 46.5% | 110–114 49.1% | 5/11 | noise |
| fav −7 to −9.5 | 119–108–6 | 52.4% | +0.73 | 62–56–6 52.5% | 57–52 52.3% | 5/11 | noise |
| outdoors | 465–484–31 | 49.0% | −0.62 | 259–257–19 50.2% | 206–227–12 47.6% | 5/11 | noise |
| division game | 295–307–14 | 49.0% | −0.49 | 166–149–9 52.7% | 129–158–5 44.9% | 6/11 | noise |
| home favorite | 403–415–26 | 49.3% | −0.42 | 209–218–15 48.9% | 194–197–11 49.6% | 6/11 | noise |
| dome | 216–208–9 | 50.9% | +0.39 | 99–97–4 50.5% | 117–111–5 51.3% | 4/11 | noise |
| road favorite | 270–272–14 | 49.8% | −0.09 | 146–133–8 52.3% | 124–139–6 47.1% | 6/11 | noise |
| fav −1 to −3 | 232–233–23 | 49.9% | −0.05 | 128–109–12 54.0% | 104–124–11 45.6% | 7/11 | noise |
| fav −10 or more | 108–108–8 | 50.0% | +0.00 | 56–60–2 48.3% | 52–48–6 52.0% | 0/11 | noise |

### Slot

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| Monday night | 35–50–2 | 41.2% | −1.63 | 16–26–2 38.1% | 19–24 44.2% | 6/11 | noise |
| Thursday night | 39–31–5 | 55.7% | +0.96 | 21–13–2 61.8% | 18–18–3 50.0% | 6/11 | noise |
| Sunday late window | 180–171–4 | 51.3% | +0.48 | 95–92–2 50.8% | 85–79–2 51.8% | 7/11 | noise |
| Sunday early window | 333–344–21 | 49.2% | −0.42 | 182–180–12 50.3% | 151–164–9 47.9% | 5/11 | noise |
| Sunday night | 44–46–1 | 48.9% | −0.21 | 22–23–1 48.9% | 22–23 48.9% | 5/11 | noise |
| Saturday | 34–34–5 | 50.0% | +0.00 | 12–15–4 44.4% | 22–19–1 53.7% | 0/11 | noise |

### Last result

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| off a loss | 259–295–15 | 46.8% | −1.53 | 142–145–10 49.5% | 117–150–5 43.8% | 7/11 | noise |
| off an upset win as dog | 108–88–7 | 55.1% | +1.43 | 58–49–3 54.2% | 50–39–4 56.2% | 8/11 | survives |
| off a 1-score loss | 160–184–12 | 46.5% | −1.29 | 88–90–8 49.4% | 72–94–4 43.4% | 5/11 | noise |
| off an ATS miss | 293–323–15 | 47.6% | −1.21 | 151–160–10 48.6% | 142–163–5 46.6% | 6/11 | noise |
| off a win by 20+ | 98–83–6 | 54.1% | +1.11 | 51–40–5 56.0% | 47–43–1 52.2% | 7/11 | survives |
| off a road game | 345–374–21 | 48.0% | −1.08 | 180–197–14 47.7% | 165–177–7 48.2% | 6/11 | noise |
| off a home game | 328–303–19 | 52.0% | +1.00 | 172–150–9 53.4% | 156–153–10 50.5% | 7/11 | noise |
| off a division game | 248–227–14 | 52.2% | +0.96 | 130–126–8 50.8% | 118–101–6 53.9% | 6/11 | noise |
| off a win | 421–395–25 | 51.6% | +0.91 | 215–208–13 50.8% | 206–187–12 52.4% | 8/11 | noise |
| off a cover | 370–349–25 | 51.5% | +0.78 | 197–183–13 51.8% | 173–166–12 51.0% | 6/11 | noise |
| off a loss by 14+ | 67–76–2 | 46.9% | −0.75 | 35–38–2 47.9% | 32–38 45.7% | 7/11 | noise |
| 2nd straight home game | 131–121–9 | 52.0% | +0.63 | 66–65–4 50.4% | 65–56–5 53.7% | 6/11 | noise |
| 2nd straight road game | 77–85–4 | 47.5% | −0.63 | 40–45–3 47.1% | 37–40–1 48.1% | 5/11 | noise |
| off a 1-score win | 212–202–13 | 51.2% | +0.49 | 112–104–5 51.9% | 100–98–8 50.5% | 7/11 | noise |
| off a prime-time game | 183–187–11 | 49.5% | −0.21 | 89–99–6 47.3% | 94–88–5 51.6% | 4/11 | noise |
| off a win by 14+ | 156–153–10 | 50.5% | +0.17 | 81–84–8 49.1% | 75–69–2 52.1% | 6/11 | noise |
| off a loss as favorite | 115–116–8 | 49.8% | −0.07 | 60–53–5 53.1% | 55–63–3 46.6% | 3/11 | noise |

### Last box score

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| scored ≤21 last | 245–286–16 | 46.1% | −1.78 | 132–144–8 47.8% | 113–142–8 44.3% | 8/11 | noise |
| scored ≥30 last | 238–204–14 | 53.8% | +1.62 | 130–97–9 57.3% | 108–107–5 50.2% | 8/11 | noise |
| allowed ≥27 last | 205–224–8 | 47.8% | −0.92 | 111–107–6 50.9% | 94–117–2 44.5% | 8/11 | noise |
| TO ≥3 last | 90–79–6 | 53.3% | +0.85 | 42–45–2 48.3% | 48–34–4 58.5% | 6/11 | noise |
| off yards ≤300 last | 116–129–4 | 47.3% | −0.83 | 64–60–3 51.6% | 52–69–1 43.0% | 5/11 | noise |
| TO ≤1 last | 460–480–29 | 48.9% | −0.65 | 253–238–17 51.5% | 207–242–12 46.1% | 6/11 | noise |
| allowed ≤21 last | 365–354–22 | 50.8% | +0.41 | 188–188–9 50.0% | 177–166–13 51.6% | 7/11 | noise |
| allowed ≥30 last | 153–147–4 | 51.0% | +0.35 | 83–75–3 52.5% | 70–72–1 49.3% | 7/11 | noise |
| off yards ≥400 last | 245–239–16 | 50.6% | +0.27 | 141–131–9 51.8% | 104–108–7 49.1% | 4/11 | noise |
| scored 27–33 last | 166–165–10 | 50.2% | +0.05 | 80–87–7 47.9% | 86–78–3 52.4% | 6/11 | noise |

### Last EPA / success

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| def EPA allowed ≤ −5 last | 241–209–13 | 53.6% | +1.51 | 118–119–9 49.8% | 123–90–4 57.7% | 5/11 | noise |
| won last despite off EPA ≤ −1 | 89–70–5 | 56.0% | +1.51 | 42–39–2 51.9% | 47–31–3 60.3% | 7/11 | noise |
| off EPA ≥ +8 last | 204–220–9 | 48.1% | −0.78 | 113–113–7 50.0% | 91–107–2 46.0% | 7/11 | noise |
| net EPA ≥ +10 last | 223–208–11 | 51.7% | +0.72 | 111–109–8 50.5% | 112–99–3 53.1% | 5/11 | noise |
| def EPA allowed ≥ +10 last | 93–103–2 | 47.4% | −0.71 | 54–50–2 51.9% | 39–53 42.4% | 6/11 | noise |
| success rate ≤ .40 last | 150–161–8 | 48.2% | −0.62 | 82–85–5 49.1% | 68–76–3 47.2% | 5/11 | noise |
| success rate ≥ .50 last | 200–212–9 | 48.5% | −0.59 | 94–92–5 50.5% | 106–120–4 46.9% | 6/11 | noise |
| net EPA ≤ −10 last | 102–109–4 | 48.3% | −0.48 | 53–48–3 52.5% | 49–61–1 44.5% | 5/11 | noise |
| off EPA ≤0 last | 267–270–16 | 49.7% | −0.13 | 136–139–8 49.5% | 131–131–8 50.0% | 6/11 | noise |

### Rest

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| off a bye after a loss | 17–29–1 | 37.0% | −1.77 | 8–12 40.0% | 9–17–1 34.6% | 8/11 | survives |
| rest edge ≥6 days | 32–46–1 | 41.0% | −1.59 | 18–22 45.0% | 14–24–1 36.8% | 7/11 | survives |
| off a bye | 45–60–4 | 42.9% | −1.46 | 22–26–1 45.8% | 23–34–3 40.4% | 7/11 | survives |
| long rest (≥10 days) | 95–115–5 | 45.2% | −1.38 | 41–55–2 42.7% | 54–60–3 47.4% | 6/11 | noise |
| rest edge ≥3 days | 83–101–3 | 45.1% | −1.33 | 36–52–1 40.9% | 47–49–2 49.0% | 6/11 | noise |
| off a bye, opponent not | 38–50–2 | 43.2% | −1.28 | 19–23 45.2% | 19–27–2 41.3% | 6/11 | noise |
| opponent off a bye after a loss | 19–27–2 | 41.3% | −1.18 | 12–12–1 50.0% | 7–15–1 31.8% | 7/11 | noise |
| short week | 51–42–5 | 54.8% | +0.93 | 31–14–2 68.9% | 20–28–3 41.7% | 6/11 | noise |
| opponent off a bye | 41–46–2 | 47.1% | −0.54 | 24–20–1 54.5% | 17–26–1 39.5% | 7/11 | noise |
| opponent off a bye after a win | 22–19 | 53.7% | +0.47 | 12–8 60.0% | 10–11 47.6% | 5/11 | noise |
| rest deficit ≥3 days | 73–77–2 | 48.7% | −0.33 | 44–37–1 54.3% | 29–40–1 42.0% | 6/11 | noise |
| off a bye after a win | 27–29–3 | 48.2% | −0.27 | 13–13–1 50.0% | 14–16–2 46.7% | 3/11 | noise |
| equal rest | 408–415–30 | 49.6% | −0.24 | 222–218–19 50.5% | 186–197–11 48.6% | 6/11 | noise |
| opponent off a bye, team not | 34–36 | 48.6% | −0.24 | 21–17 55.3% | 13–19 40.6% | 6/11 | noise |
| rest deficit ≥6 days | 33–34 | 49.3% | −0.12 | 21–16 56.8% | 12–18 40.0% | 6/11 | noise |

### Travel

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| short trip <200 mi | 22–28 | 44.0% | −0.85 | 13–12 52.0% | 9–16 36.0% | 7/11 | noise |
| 2+ time zones | 73–66–4 | 52.5% | +0.59 | 34–33–2 50.7% | 39–33–2 54.2% | 6/11 | noise |
| 0 time zones | 115–123–3 | 48.3% | −0.52 | 63–63–1 50.0% | 52–60–2 46.4% | 7/11 | noise |
| trip ≥1000 mi | 111–105–8 | 51.4% | +0.41 | 53–56–5 48.6% | 58–49–3 54.2% | 7/11 | noise |
| host of a short-trip visitor (<200 mi) | 32–35–2 | 47.8% | −0.37 | 17–17–1 50.0% | 15–18–1 45.5% | 4/11 | noise |
| trip 200–1000 mi | 143–142–6 | 50.2% | +0.06 | 82–67–3 55.0% | 61–75–3 44.9% | 5/11 | noise |

### Opponent last

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| both off a win | 191–170–10 | 52.9% | +1.11 | 96–92–4 51.1% | 95–78–6 54.9% | 8/11 | noise |
| opponent off a loss by 14+ | 155–173–7 | 47.3% | −0.99 | 76–96–4 44.2% | 79–77–3 50.6% | 6/11 | noise |
| opponent scored ≤13 last | 160–176–8 | 47.6% | −0.87 | 87–83–4 51.2% | 73–93–4 44.0% | 5/11 | noise |
| opponent off an ATS miss | 346–367–21 | 48.5% | −0.79 | 187–189–12 49.7% | 159–178–9 47.2% | 6/11 | noise |
| opponent off a win by 20+ | 38–44–2 | 46.3% | −0.66 | 19–25–1 43.2% | 19–19–1 50.0% | 5/11 | noise |
| opponent TO ≥3 last | 98–105–8 | 48.3% | −0.49 | 54–55–4 49.5% | 44–50–4 46.8% | 6/11 | noise |
| opponent off an upset win as dog | 117–123–7 | 48.8% | −0.39 | 59–62–4 48.8% | 58–61–3 48.7% | 4/11 | noise |
| opponent off a win | 277–285–16 | 49.3% | −0.34 | 145–150–9 49.2% | 132–135–7 49.4% | 7/11 | noise |
| both off a loss | 173–179–9 | 49.1% | −0.32 | 93–88–5 51.4% | 80–91–4 46.8% | 4/11 | noise |
| opponent allowed ≥27 last | 272–268–13 | 50.4% | +0.17 | 135–136–8 49.8% | 137–132–5 50.9% | 6/11 | noise |
| opponent off a loss | 403–405–24 | 49.9% | −0.07 | 213–204–14 51.1% | 190–201–10 48.6% | 5/11 | noise |
| opponent off a cover | 307–308–17 | 49.9% | −0.04 | 153–158–10 49.2% | 154–150–7 50.7% | 5/11 | noise |

### Lookahead

| Cut | ATS | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| opponent bye next week, team not | 17–25–2 | 40.5% | −1.23 | 7–11–1 38.9% | 10–14–1 41.7% | 7/11 | survives |
| next game is division | 267–289–17 | 48.0% | −0.93 | 143–141–10 50.4% | 124–148–7 45.6% | 6/11 | noise |
| next game is home non-division | 156–140–7 | 52.7% | +0.93 | 83–70–3 54.2% | 73–70–4 51.0% | 7/11 | noise |
| bye next week, opponent not | 14–18 | 43.8% | −0.71 | 2–7 22.2% | 12–11 52.2% | 6/10 | noise |
| opponent has bye next week | 24–29–3 | 45.3% | −0.69 | 9–12–2 42.9% | 15–17–1 46.9% | 7/11 | survives |
| next game is prime time | 147–139–8 | 51.4% | +0.47 | 69–74–5 48.3% | 78–65–3 54.5% | 4/11 | noise |
| next game is road non-division | 176–168–13 | 51.2% | +0.43 | 87–91–8 48.9% | 89–77–5 53.6% | 6/11 | noise |
| bye next week | 21–22–1 | 48.8% | −0.15 | 4–8–1 33.3% | 17–14 54.8% | 4/10 | noise |
| next game is home | 276–274–17 | 50.2% | +0.09 | 147–135–10 52.1% | 129–139–7 48.1% | 6/11 | noise |
| next game is road | 322–320–20 | 50.2% | +0.08 | 165–165–11 50.0% | 157–155–9 50.3% | 4/11 | noise |

## 2. Favorite cuts that survive

| Cut | ATS | Pct | z | Leans | Home favs | Road favs |
|---|---|---|---|---|---|---|
| off a bye after a loss | 17–29–1 | 37.0% | −1.77 | against the favorite | 8–17 32.0% | 9–12–1 42.9% |
| rest edge ≥6 days | 32–46–1 | 41.0% | −1.59 | against the favorite | 20–25–1 44.4% | 11–21 34.4% |
| off a bye | 45–60–4 | 42.9% | −1.46 | against the favorite | 25–32–3 43.9% | 19–28–1 40.4% |
| off an upset win as dog | 108–88–7 | 55.1% | +1.43 | for the favorite | 68–55–5 55.3% | 39–32–2 54.9% |
| opponent bye next week, team not | 17–25–2 | 40.5% | −1.23 | against the favorite | 11–9–2 55.0% | 6–16 27.3% |
| off a win by 20+ | 98–83–6 | 54.1% | +1.11 | for the favorite | 50–51–3 49.5% | 47–32–3 59.5% |
| opponent has bye next week | 24–29–3 | 45.3% | −0.69 | against the favorite | 13–11–3 54.2% | 7–17 29.2% |

Survivor count: 7. The split columns show whether the lean holds on both home and road favorites, which is the breadth test the hold-out halves don't cover.

## 3. Week 14 favorites scored on the survivors

Score = sum of z over surviving cuts that are true for this favorite, signed: cuts that lean for the favorite add, cuts that lean against subtract. Noise cuts are not counted even if true.

| Favorite | Spot | Score | Cuts for | Cuts against |
|---|---|---|---|---|
| SEA −9.5 | home vs NYG | +1.11 | 1 | 0 |
| BUF −2.5 | road vs GB | +0.00 | 0 | 0 |
| JAX −6.5 | home vs PIT | +0.00 | 0 | 0 |
| SF −4.5 | home vs LA | +0.00 | 0 | 0 |
| LV −3.0 | home vs LAC | −1.62 | 1 | 2 |

- **SEA −9.5** (+1.11): for — off a win by 20+ (+1.1). Against — none.
- **BUF −2.5** (+0.00): for — none. Against — none.
- **JAX −6.5** (+0.00): for — none. Against — none.
- **SF −4.5** (+0.00): for — none. Against — none.
- **LV −3.0** (−1.62): for — off an upset win as dog (+1.4). Against — rest edge ≥6 days (−1.6), off a bye (−1.5).

## 4. Over sweep, all cuts

Base population: all games, weeks 10–18, 2015–25: O–U 679–721 (48.5% over, n=1400), z −1.12. Verdict column reads the lean in whichever direction the cut sits; the next section keeps only the cuts that lean over.

### Slot

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| Sunday early window | 326–367–7 | 47.0% | −1.56 | 165–207–4 44.4% | 161–160–3 50.2% | 7/11 | noise |
| Thursday night | 32–43 | 42.7% | −1.27 | 14–22 38.9% | 18–21 46.2% | 6/11 | noise |
| Monday night | 38–48–1 | 44.2% | −1.08 | 20–23–1 46.5% | 18–25 41.9% | 7/11 | survives |
| Sunday night | 47–41–3 | 53.4% | +0.64 | 26–19–1 57.8% | 21–22–2 48.8% | 6/11 | noise |
| Sunday late window | 178–173–4 | 50.7% | +0.27 | 85–101–3 45.7% | 93–72–1 56.4% | 5/11 | noise |

### Venue and line

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| line within 3 | 223–261–6 | 46.1% | −1.73 | 119–129–3 48.0% | 104–132–3 44.1% | 8/11 | noise |
| outdoors | 460–509–13 | 47.5% | −1.57 | 245–284–8 46.3% | 215–225–5 48.9% | 7/11 | noise |
| home dog | 260–295–7 | 46.8% | −1.49 | 134–153–3 46.7% | 126–142–4 47.0% | 8/11 | noise |
| non-division | 379–410–10 | 48.0% | −1.10 | 187–221–5 45.8% | 192–189–5 50.4% | 7/11 | noise |
| division game | 300–311–5 | 49.1% | −0.45 | 150–170–4 46.9% | 150–141–1 51.5% | 5/11 | noise |
| dome | 219–212–2 | 50.8% | +0.34 | 92–107–1 46.2% | 127–105–1 54.7% | 6/11 | noise |
| home favorite | 419–424–8 | 49.7% | −0.17 | 203–236–6 46.2% | 216–188–2 53.5% | 6/11 | noise |
| favorite by 7+ | 225–228–4 | 49.7% | −0.14 | 106–133–3 44.4% | 119–95–1 55.6% | 7/11 | noise |
| favorite by 3.5 to 6.5 | 231–232–5 | 49.9% | −0.05 | 112–129–3 46.5% | 119–103–2 53.6% | 6/11 | noise |

### Total band

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| total 43.5–46 | 168–188–6 | 47.2% | −1.06 | 88–107–4 45.1% | 80–81–2 49.7% | 7/11 | noise |
| total 49.5–52 | 62–71–1 | 46.6% | −0.78 | 39–47–1 45.3% | 23–24 48.9% | 7/11 | noise |
| total 46.5–49 | 151–162–5 | 48.2% | −0.62 | 76–94–3 44.7% | 75–68–2 52.4% | 6/11 | noise |
| total ≥52.5 | 37–40 | 48.1% | −0.34 | 24–27 47.1% | 13–13 50.0% | 5/11 | noise |
| total 39.5–43 | 190–189–3 | 50.1% | +0.05 | 82–95–1 46.3% | 108–94–2 53.5% | 6/11 | noise |
| total ≤39 | 71–71 | 50.0% | +0.00 | 28–21 57.1% | 43–50 46.2% | 0/11 | noise |

### Last week totals

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| visitor went over last week | 311–358–8 | 46.5% | −1.82 | 151–185–4 44.9% | 160–173–4 48.0% | 10/11 | noise |
| both teams went over last week | 143–169–4 | 45.8% | −1.47 | 68–83–2 45.0% | 75–86–2 46.6% | 8/11 | survives |
| home went over last week | 321–340–6 | 48.6% | −0.74 | 160–178–3 47.3% | 161–162–3 49.8% | 6/11 | noise |
| split (one over, one under) | 339–352–6 | 49.1% | −0.49 | 171–193–3 47.0% | 168–159–3 51.4% | 5/11 | noise |
| both teams went under last week | 183–184–4 | 49.9% | −0.05 | 92–104–3 46.9% | 91–80–1 53.2% | 6/11 | noise |

### Last week scoring

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| both allowed 27+ last week | 79–104–3 | 43.2% | −1.85 | 39–60–2 39.4% | 40–44–1 47.6% | 8/11 | survives |
| both scored ≤17 last week | 68–85–1 | 44.4% | −1.37 | 38–42–1 47.5% | 30–43 41.1% | 8/11 | survives |
| both allowed ≤17 last week | 72–84–3 | 46.2% | −0.96 | 37–49–2 43.0% | 35–35–1 50.0% | 7/11 | noise |
| both scored 27+ last week | 72–82 | 46.8% | −0.81 | 34–43 44.2% | 38–39 49.4% | 6/11 | noise |
| combined ≤35 in both last games | 36–36–2 | 50.0% | +0.00 | 18–20–2 47.4% | 18–16 52.9% | 0/11 | noise |

### Last week EPA / turnovers

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| visitor TO ≥3 last | 88–111–1 | 44.2% | −1.63 | 44–61 41.9% | 44–50–1 46.8% | 7/11 | survives |
| both TO ≤1 last | 321–292–6 | 52.4% | +1.17 | 159–154–3 50.8% | 162–138–3 54.0% | 7/11 | noise |
| both off EPA ≥ +5 last | 88–74 | 54.3% | +1.10 | 43–41 51.2% | 45–33 57.7% | 7/11 | noise |
| home off EPA ≥ +8 last | 155–166–1 | 48.3% | −0.61 | 83–93 47.2% | 72–73–1 49.7% | 5/11 | noise |
| visitor off EPA ≥ +8 last | 168–157–5 | 51.7% | +0.61 | 83–90–4 48.0% | 85–67–1 55.9% | 7/11 | noise |
| both off EPA ≤ 0 last | 160–170–5 | 48.5% | −0.55 | 75–89–3 45.7% | 85–81–2 51.2% | 6/11 | noise |
| home TO ≥3 last | 90–96–1 | 48.4% | −0.44 | 46–52 46.9% | 44–44–1 50.0% | 5/11 | noise |

### Rest and travel

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| visitor off a bye | 41–60–1 | 40.6% | −1.89 | 24–30–1 44.4% | 17–30 36.2% | 7/11 | survives |
| a team off a bye | 77–100–2 | 43.5% | −1.73 | 39–47–1 45.3% | 38–53–1 41.8% | 9/11 | survives |
| rest gap ≥3 days | 151–182–6 | 45.3% | −1.70 | 75–94–2 44.4% | 76–88–4 46.3% | 8/11 | survives |
| home off a bye | 42–53–1 | 44.2% | −1.13 | 18–21 46.2% | 24–32–1 42.9% | 9/11 | survives |
| visitor ≥1000 mi | 253–272–8 | 48.2% | −0.83 | 132–146–5 47.5% | 121–126–3 49.0% | 6/11 | noise |
| short week for a team | 46–53 | 46.5% | −0.70 | 22–26 45.8% | 24–27 47.1% | 8/11 | noise |
| visitor 200–1000 mi | 368–385–6 | 48.9% | −0.62 | 175–213–4 45.1% | 193–172–2 52.9% | 7/11 | noise |
| equal rest | 415–433–7 | 48.9% | −0.62 | 207–249–5 45.4% | 208–184–2 53.1% | 5/11 | noise |
| visitor <200 mi | 58–64–1 | 47.5% | −0.54 | 30–32 48.4% | 28–32–1 46.7% | 6/11 | noise |
| a team has bye next week | 41–46–1 | 47.1% | −0.54 | 16–16 50.0% | 25–30–1 45.5% | 5/11 | noise |

### Form

| Cut | Over–Under | Pct | z | 2015–20 | 2021–25 | Seasons agree | Verdict |
|---|---|---|---|---|---|---|---|
| both off an ATS miss | 154–182–3 | 45.8% | −1.53 | 80–99–2 44.7% | 74–83–1 47.1% | 8/11 | survives |
| both off a cover | 158–178–5 | 47.0% | −1.09 | 78–99–4 44.1% | 80–79–1 50.3% | 7/11 | noise |
| home off a prime-time game | 150–134–5 | 52.8% | +0.95 | 75–67–2 52.8% | 75–67–3 52.8% | 7/11 | noise |
| both off a loss | 173–188–2 | 47.9% | −0.79 | 87–100–1 46.5% | 86–88–1 49.4% | 8/11 | noise |
| both off a win | 192–177–2 | 52.0% | +0.78 | 95–95–2 50.0% | 97–82 54.2% | 6/11 | noise |

## 5. Cuts that lean over and survive

No single cut leans over and survives the hold-out and season tests.

Surviving under cuts, for the record: Monday night, both teams went over last week, both scored ≤17 last week, both allowed 27+ last week, visitor TO ≥3 last, a team off a bye, home off a bye, visitor off a bye, rest gap ≥3 days, both off an ATS miss.

### Two-way over cuts

Pairs of the cuts above, same tests, n ≥ 40. Only pairs that lean over and survive are listed.

| Cut | O–U | Over pct | z | 2015–20 | 2021–25 | Seasons agree |
|---|---|---|---|---|---|---|
| visitor off EPA ≥ +8 last, both TO ≤1 last | 113–78 | 59.2% | +2.53 | 58–41–2 58.6% | 55–37 59.8% | 8/11 |
| both off EPA ≥ +5 last, visitor ≥1000 mi | 42–24 | 63.6% | +2.22 | 22–17 56.4% | 20–7 74.1% | 7/11 |
| both TO ≤1 last, both off a loss | 58–37 | 61.1% | +2.15 | 28–21–1 57.1% | 30–16 65.2% | 7/11 |
| both off EPA ≥ +5 last, visitor off EPA ≥ +8 last | 65–43 | 60.2% | +2.12 | 32–24 57.1% | 33–19 63.5% | 7/11 |
| home dog, both TO ≤1 last | 121–92 | 56.8% | +1.99 | 61–53–2 53.5% | 60–39–2 60.6% | 7/11 |
| Sunday late window, both off a win | 61–42 | 59.2% | +1.87 | 30–24–1 55.6% | 31–18 63.3% | 8/11 |
| both off EPA ≥ +5 last, both TO ≤1 last | 75–55 | 57.7% | +1.75 | 37–29 56.1% | 38–26 59.4% | 7/11 |
| home dog, both off EPA ≥ +5 last | 39–26 | 60.0% | +1.61 | 20–17 54.1% | 19–9 67.9% | 8/11 |
| favorite by 3.5 to 6.5, both TO ≤1 last | 105–83 | 55.9% | +1.60 | 54–47 53.5% | 51–36–1 58.6% | 7/11 |
| Sunday early window, home off a prime-time game | 83–64 | 56.5% | +1.57 | 40–33–2 54.8% | 43–31–2 58.1% | 7/11 |
| both off EPA ≥ +5 last, equal rest | 58–43 | 57.4% | +1.49 | 28–24 53.8% | 30–19 61.2% | 8/11 |
| visitor ≥1000 mi, both off a win | 82–64 | 56.2% | +1.49 | 46–37–1 55.4% | 36–27 57.1% | 8/11 |
| rest gap ≥3 days, home off a prime-time game | 62–48 | 56.4% | +1.33 | 36–25–1 59.0% | 26–23–2 53.1% | 8/11 |
| total 39.5–43, both TO ≤1 last | 90–73 | 55.2% | +1.33 | 39–32 54.9% | 51–41–1 55.4% | 9/11 |
| both off EPA ≤ 0 last, home off a prime-time game | 36–26 | 58.1% | +1.27 | 16–12–2 57.1% | 20–14–1 58.8% | 7/11 |
| both scored 27+ last week, visitor off EPA ≥ +8 last | 44–33 | 57.1% | +1.25 | 22–16 57.9% | 22–17 56.4% | 8/11 |
| visitor off EPA ≥ +8 last, visitor ≥1000 mi | 64–51 | 55.7% | +1.21 | 36–32–2 52.9% | 28–19 59.6% | 8/11 |
| total ≤39, visitor 200–1000 mi | 49–38 | 56.3% | +1.18 | 18–11 62.1% | 31–27 53.4% | 6/10 |
| visitor went over last week, both off EPA ≥ +5 last | 56–45 | 55.4% | +1.09 | 29–21 58.0% | 27–24 52.9% | 7/11 |
| home dog, both off a win | 72–60 | 54.5% | +1.04 | 38–34 52.8% | 34–26 56.7% | 7/11 |
| outdoors, both off EPA ≥ +5 last | 64–53 | 54.7% | +1.02 | 34–30 53.1% | 30–23 56.6% | 7/11 |
| dome, both off an ATS miss | 51–43 | 54.3% | +0.83 | 24–21 53.3% | 27–22 55.1% | 7/11 |

## 6. Week 14 games scored for the over

Score = sum of z over surviving single cuts (over cuts add, under cuts subtract) plus surviving two-way over cuts that are true for the game.

| Game | Total | Over score | Over cuts | Under cuts |
|---|---|---|---|---|
| BUF at GB | 51.5 | +0.52 | 1 | 1 |
| NYG at SEA | 39.5 | +0.00 | 0 | 0 |
| LA at SF | 46.5 | −0.09 | 1 | 1 |
| PIT at JAX | 37.5 | −1.27 | 1 | 2 |
| LAC at LV | 43.5 | −3.33 | 2 | 4 |

- **BUF at GB 51.5** (+0.52): over — home dog + both TO ≤1 last (+2.0). Under — both teams went over last week (−1.5).
- **NYG at SEA 39.5** (+0.00): over — none. Under — none.
- **LA at SF 46.5** (−0.09): over — favorite by 3.5 to 6.5 + both TO ≤1 last (+1.6). Under — rest gap ≥3 days (−1.7).
- **PIT at JAX 37.5** (−1.27): over — total ≤39 + visitor 200–1000 mi (+1.2). Under — Monday night (−1.1), both scored ≤17 last week (−1.4).
- **LAC at LV 43.5** (−3.33): over — rest gap ≥3 days + home off a prime-time game (+1.3), both off EPA ≤ 0 last + home off a prime-time game (+1.3). Under — both scored ≤17 last week (−1.4), a team off a bye (−1.7), home off a bye (−1.1), rest gap ≥3 days (−1.7).

# Week 14 2026 — SDQL-style reads

Window weeks 10–18, 2015–25, league-wide, n ≥ 10. One file per game.

| Date | Day | Game | Line | Total | File |
|---|---|---|---|---|---|
| 2026-12-13 | Sunday | LAC at LV | LAC +3.0 | 43.5 | 2026_14_LAC_LV.md |
| 2026-12-13 | Sunday | LA at SF | LA +4.5 | 46.5 | 2026_14_LA_SF.md |
| 2026-12-13 | Sunday | NYG at SEA | NYG +9.5 | 39.5 | 2026_14_NYG_SEA.md |
| 2026-12-13 | Sunday | BUF at GB | BUF −2.5 | 51.5 | 2026_14_BUF_GB.md |
| 2026-12-14 | Monday | PIT at JAX | PIT +6.5 | 37.5 | 2026_14_PIT_JAX.md |
