#!/usr/bin/env python3
"""Weekly situational report: combined ranking, favorite/over sweeps, per-game reads.

    python3 run.py --week 14 --unplayed          # remaining games of week 14
    python3 run.py --week 15 --refresh           # pull fresh lines/pbp, full week-15 slate
"""
import argparse
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from wa import analysis as A  # noqa: E402
from wa import build, data, report  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--window", type=int, default=4, help="rolling window: target week ± this many weeks")
    ap.add_argument("--first-season", type=int, default=2015)
    ap.add_argument("--unplayed", action="store_true", help="only games without a final score")
    ap.add_argument("--refresh", action="store_true", help="re-download games.csv and current-season pbp")
    ap.add_argument("--out", default=None, help="output folder (default reports/<season>_wk<week>)")
    a = ap.parse_args()

    games = data.load_games(refresh=a.refresh)
    slate = games[(games.season == a.season) & (games.week == a.week) & (games.game_type == "REG")]
    if a.unplayed:
        slate = slate[slate.home_score.isna()]
    missing = slate[slate.spread_line.isna() | slate.total_line.isna()]
    if not len(slate):
        sys.exit(f"No games for week {a.week} {a.season}" + (" left to play." if a.unplayed else "."))
    if len(missing):
        sys.exit(f"{len(missing)} of {len(slate)} week-{a.week} games have no spread/total in nflverse games.csv yet. "
                 "Rerun with --refresh once lines are posted.")

    stats = data.load_team_game_stats(range(a.first_season, a.season + 1), a.season, refresh=a.refresh)
    box = data.load_team_week(range(a.first_season, a.season + 1), a.season, refresh=a.refresh)
    tg = build.build_team_games(games, stats, a.first_season, box)
    gm = build.build_games(tg)
    ctx = A.Context(tg, gm, a.season, a.week, a.window, a.unplayed)

    fav_base, fav_cuts = ctx.favorite_sweep()
    fav_scores = ctx.score_favorites(fav_cuts)
    over_base, over_cuts, pairs = ctx.over_sweep()
    over_scores = ctx.score_overs(over_cuts, pairs)
    side_reads = {i: ctx.side_read(i) for i in ctx.cur.index}
    total_reads = {j: ctx.total_read(j) for j in ctx.gcur.index}
    ranking = ctx.rank(side_reads, fav_scores, over_scores, total_reads)

    snap = date.today().strftime("%b %-d")
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports", f"{a.season}_wk{a.week:02d}")
    os.makedirs(os.path.join(out, "games"), exist_ok=True)

    summary = report.Doc()
    report.build_summary(summary, ctx, fav_base, fav_cuts, fav_scores, over_base, over_cuts, pairs, over_scores,
                         ranking, snap)
    index = report.Doc()
    report.build_index(index, ctx)
    full = summary.blocks + index.blocks
    for j, g in ctx.gcur.iterrows():
        d = report.Doc()
        report.build_game_file(d, ctx, g, side_reads, total_reads[j], snap)
        with open(os.path.join(out, "games", report.game_file_name(ctx, g)), "w") as f:
            f.write(report.to_markdown(d.blocks))
        full += d.blocks
    with open(os.path.join(out, "summary.md"), "w") as f:
        f.write(report.to_markdown(summary.blocks + index.blocks))
    for kind, name in (("side", "ranking_sides.csv"), ("total", "ranking_totals.csv")):
        ranking[ranking.kind == kind].to_csv(os.path.join(out, name), index=False)
    tag = f"Week{a.week}_{a.season}" + ("_remaining" if a.unplayed else "")
    pdf = os.path.join(out, f"{tag}_full_analysis.pdf")
    report.to_pdf(full, pdf, f"Week {a.week} {a.season} — Full analysis")
    print(f"{len(ctx.gcur)} games. Window weeks {ctx.lo}–{ctx.hi}, {ctx.hist_label}.")
    print(f"Wrote {pdf}")


if __name__ == "__main__":
    main()
