#!/usr/bin/env python3
"""Apply the in-sample best rules (reports/search/best_rules_late.csv) to a week's slate.

    python3 picks.py --week 14 --unplayed
    python3 picks.py --week 15 --refresh
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import backtest as BT  # noqa: E402
import search as SR  # noqa: E402
import sensitivity as SE  # noqa: E402
from wa import build, data, report  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def rule_label(r):
    parts = [r["role"], r["band"], r["weeks"], r["agree"]]
    parts = [p for p in parts if p not in ("any side", "either direction", "any line", "any total", "all weeks",
                                            "no agreement needed")]
    gap = "" if float(r["gap_top"]) >= 1 else f", top {int(round(100 * float(r['gap_top'])))}% gap (≥ {float(r['gap_min']):.2f})"
    return f"{r['config']}; {r['weights']}; " + (", ".join(parts) or "no filter") + gap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--unplayed", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--rules", default=os.path.join(HERE, "reports", "search", "best_rules_late.csv"))
    a = ap.parse_args()

    rules = pd.read_csv(a.rules)
    games = data.load_games(refresh=a.refresh)
    slate = games[(games.season == a.season) & (games.week == a.week) & (games.game_type == "REG")]
    if slate.spread_line.isna().any() or slate.total_line.isna().any():
        sys.exit(f"Week {a.week} lines are not all posted in nflverse games.csv yet. Rerun with --refresh later.")
    stats = data.load_team_game_stats(range(2015, a.season + 1), a.season, refresh=a.refresh)
    box = data.load_team_week(range(2015, a.season + 1), a.season, refresh=a.refresh)
    BT.TG = build.build_team_games(games, stats, 2015, box)
    BT.GM = build.build_games(BT.TG)
    cfg = {name: (prm, win) for name, _, prm, win in SE.CONFIGS}

    cands = {}
    for name in rules.config.unique():
        prm, win = cfg[name]
        import argparse as _ap
        BT.ARGS = _ap.Namespace(window=win, exclude=(2020,), params=prm)
        cands[name] = BT.run_week((a.season, a.week))
        cands[name]["res"] = None

    doc = report.Doc()
    doc.h1(f"Week {a.week} {a.season} — best-rule picks (in-sample)")
    doc.p("Rules were chosen as the highest hit rate at each minimum sample size across 1.14M rule combinations, "
          "scored on the same 2019 and 2021–26 games they were chosen on (2020 excluded). Only rules that can fire "
          "in weeks 13–18 are used. Each rule reruns this week under its own settings.")
    rows, hits = [], []
    for _, r in rules.iterrows():
        c = cands[r.config]
        gm = SR.side_games(c, False) if r.kind == "side" else SR.total_games(c, False)
        p = SR.apply_rule(gm, r)
        ids = set(slate[slate.home_score.isna()].game_id) if a.unplayed else set(slate.game_id)
        p = p[p.game_id.isin(ids)]
        rows.append([r.kind, r.floor, rule_label(r), f"{int(r.w)}–{int(r.l)}", f"{100 * r.pct:.1f}%",
                     report.sg(r.units, 1), ", ".join(p.pick) or "—"])
        for x in p.itertuples():
            hits.append((x.pick, r.kind, f"{100 * r.pct:.1f}% ({int(r.w)}–{int(r.l)})", rule_label(r)))
    doc.h2("Rules and this week's picks")
    doc.table(["Kind", "Min n", "Rule", "Record", "Pct", "Units", f"Week {a.week} picks"], rows,
              widths=[0.06, 0.07, 0.42, 0.08, 0.07, 0.07, 0.23])
    doc.h2("By pick")
    if hits:
        h = pd.DataFrame(hits, columns=["pick", "kind", "rec", "rule"])
        agg = h.groupby("pick").agg(kind=("kind", "first"), rules=("rule", "size"), recs=("rec", lambda x: "; ".join(x)))
        agg = agg.sort_values("rules", ascending=False)
        doc.table(["Pick", "Kind", "Rules firing", "Rule records"],
                  [[i, x.kind, x.rules, x.recs] for i, x in agg.iterrows()], widths=[0.2, 0.08, 0.1, 0.62])
    else:
        doc.p("No rule fires on this slate.")

    doc.h2("Each rule by season (in-sample)")
    srows = []
    for _, r in rules.iterrows():
        hist = pd.read_csv(os.path.join(HERE, "reports", "sensitivity", f"candidates_{SE.slug(r.config)}.csv"))
        gm = SR.side_games(hist) if r.kind == "side" else SR.total_games(hist)
        p = SR.apply_rule(gm, r)
        row = [f"{r.kind} · min n {r.floor}"]
        for s in (2019, 2021, 2022, 2023, 2024, 2025, 2026):
            d = p[p.season == s]
            w, l = int((d.res == "W").sum()), int((d.res == "L").sum())
            row.append(f"{w}–{l}" + (f" {100 * w / (w + l):.0f}%" if w + l else ""))
        srows.append(row)
    doc.table(["Rule", "2019", "2021", "2022", "2023", "2024", "2025", "2026"], srows,
              widths=[0.16] + [0.12] * 7)

    out = os.path.join(HERE, "reports", "search")
    tag = f"picks_{a.season}_wk{a.week:02d}" + ("_remaining" if a.unplayed else "")
    with open(os.path.join(out, tag + ".md"), "w") as f:
        f.write(report.to_markdown(doc.blocks))
    report.to_pdf(doc.blocks, os.path.join(out, tag + ".pdf"), f"Week {a.week} best-rule picks")
    print(report.to_markdown(doc.blocks))


if __name__ == "__main__":
    main()
