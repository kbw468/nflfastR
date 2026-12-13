#!/usr/bin/env python3
"""Walk-forward backtest of the three ranking signals: situational z, sweep z, breadth.

Each test week is run through the live pipeline using only seasons before it (minus excluded
seasons) as history, the same rolling window, and nflverse closing lines. Every signal picks one
side and one total direction per game on its own; nothing is tuned or filtered.

    python3 backtest.py                       # 2019, 2021-2026, 2020 excluded everywhere
    python3 backtest.py --reuse               # re-summarize saved candidates without recomputing
"""
import argparse
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from wa import analysis as A  # noqa: E402
from wa import build, data, report  # noqa: E402

TG = GM = None
ARGS = None

SIGNALS = [("sit", "Situational z"), ("sweep", "Sweep z"), ("net", "Breadth"), ("score", "Combined score")]


def run_week(sw):
    season, week = sw
    ctx = A.Context(TG, GM, season, week, ARGS.window, False, exclude=ARGS.exclude,
                    params=getattr(ARGS, "params", None))
    if not len(ctx.gcur):
        return None
    _, fav_cuts = ctx.favorite_sweep()
    fav_scores = ctx.score_favorites(fav_cuts)
    _, over_cuts, pairs = ctx.over_sweep()
    over_scores = ctx.score_overs(over_cuts, pairs)
    side_reads = {i: ctx.side_read(i, full=False) for i in ctx.cur.index}
    total_reads = {j: ctx.total_read(j) for j in ctx.gcur.index}
    out = []
    for df in ctx.candidates(side_reads, fav_scores, over_scores, total_reads):
        df = df.copy()
        df["season"], df["week"] = season, week
        df["fav_surv"], df["over_surv"] = int(fav_cuts.survives.sum()), int(over_cuts.survives.sum()) + len(pairs)
        df["hist"] = ctx.hist_label
        out.append(df)
    return pd.concat(out, ignore_index=True)


def attach_outcomes(c, tg, gm):
    ats = tg.set_index(["game_id", "team"]).ats
    ou = gm.set_index("game_id").ou
    side = c.kind == "side"
    res = pd.Series(None, index=c.index, dtype=object)
    res[side] = pd.Series([ats.get((g, t)) for g, t in zip(c.game_id[side], c.team[side])],
                          index=c.index[side]).map({"cover": "W", "miss": "L", "push": "P"})
    o = c.game_id[~side].map(ou)
    res[~side] = np.where(o.isna(), None, np.where(o == "push", "P", np.where(o == c.dir[~side], "W", "L")))
    c["res"] = res
    return c


# ---------- summary ----------

def picks(c, kind, sig):
    """One pick per game: the candidate with the higher signal value. Ties make no pick."""
    col = sig + "_s" if sig != "score" else "score"
    d = c[(c.kind == kind)].copy()
    rows = []
    for gid, g in d.groupby("game_id", sort=False):
        if len(g) != 2:
            continue
        g = g.sort_values(col, ascending=False)
        top, bot = g.iloc[0], g.iloc[1]
        gap = top[col] - bot[col]
        if gap <= 1e-9:
            continue
        rows.append({"game_id": gid, "season": top.season, "week": top.week, "pick": top.play, "res": top.res,
                     "gap": gap, "fav": top.get("fav"), "site": top.get("site"), "dir": top.get("dir")})
    return pd.DataFrame(rows)


def rec(df):
    w, l, p = int((df.res == "W").sum()), int((df.res == "L").sum()), int((df.res == "P").sum())
    n = w + l
    pc = w / n if n else np.nan
    z = (pc - 0.5) / math.sqrt(0.25 / n) if n else np.nan
    units = w * 1.0 - l * 1.1
    return w, l, p, pc, z, units


def rec_cells(df):
    w, l, p, pc, z, u = rec(df)
    return [report.wlp(w, l, p), report.pct(pc), report.sg(z), w + l, report.sg(u, 1),
            report.sg(u / (1.1 * (w + l)) if w + l else np.nan, 3).replace("+", "+") if w + l else "—"]


REC_HEAD = ["Record", "Pct", "z vs 50%", "n", "Units at −110", "ROI"]


def summarize(c, a, doc, kinds):
    played = c[c.res.notna()]
    seasons = sorted(played.season.unique())
    title = {"side": "sides (ATS)", "total": "totals (O/U)"}[kinds[0][0]]
    doc.h1(f"Backtest, {title} — breadth vs. situational z vs. sweep z")
    doc.p(f"Walk-forward, test seasons {', '.join(map(str, seasons))}; {', '.join(map(str, a.exclude)) or 'none'} "
          "excluded from both the test set and every history pool. Each week is built exactly as the live report: "
          f"history = all earlier seasons, rolling window target week ±{a.window}, same cuts, same survival test "
          "(hold-out halves split the available history seasons at the midpoint), same per-week standardization. "
          "Lines and results are nflverse closing lines, so this reads the signals against the close, not the "
          "Thursday snapshot the live report uses.")
    how = ("Situational z and breadth are computed separately for each side; sweep z is mirrored (favorite score "
           "vs. its negative for the dog)." if kinds[0][0] == "side" else
           "Over and under are exact mirrors on all three signals, so each signal's pick is its sign.")
    doc.p("Each signal picks on its own: per game, the " + ("side" if kinds[0][0] == "side" else "total direction") +
          " with the higher value of that signal. A tie makes no pick — sweep z is 0 on both sides whenever no "
          f"surviving cut is true, so it picks fewer games. {how} Nothing is filtered, thresholded or tuned. "
          "Units assume −110 both ways (52.38% breakeven).")

    doc.h3("History behind each test season")
    wk = played.drop_duplicates(["season", "week"])
    scol, slab = (("fav_surv", "Surviving favorite cuts / week") if kinds[0][0] == "side"
                  else ("over_surv", "Surviving over cuts + pairs / week"))
    doc.table(["Season", "History", "Weeks", slab],
              [[s, wk[wk.season == s]["hist"].iat[0], int((wk.season == s).sum()),
                f"{wk[wk.season == s][scol].mean():.1f}"] for s in seasons], widths=[0.15, 0.4, 0.15, 0.3])
    doc.p("Fewer history seasons make the 60%-of-seasons test easier to pass, so early test years carry more "
          "surviving cuts and larger sweep z. Standardization is per week, so this changes how often sweep z picks, "
          "not its scale against the other two signals.")

    for kind, label in kinds:
        doc.h2(label)
        P = {sig: picks(played, kind, sig) for sig, _ in SIGNALS}
        games = played[played.kind == kind].game_id.nunique()
        doc.p(f"{games} games with a result.")
        doc.h3("All picks")
        doc.table(["Signal", "Games picked"] + REC_HEAD,
                  [[lab, len(P[sig])] + rec_cells(P[sig]) for sig, lab in SIGNALS],
                  widths=[0.18, 0.1, 0.16, 0.09, 0.1, 0.07, 0.14, 0.1])

        doc.h3("By season")
        rows = []
        for s in seasons:
            row = [s]
            for sig, _ in SIGNALS:
                d = P[sig]
                d = d[d.season == s] if len(d) else d
                w, l, p, pc, z, u = rec(d) if len(d) else (0, 0, 0, np.nan, np.nan, 0)
                row.append(f"{report.wlp(w, l, p)} {report.pct(pc)}")
            rows.append(row)
        doc.table(["Season"] + [lab for _, lab in SIGNALS], rows, widths=[0.1, 0.225, 0.225, 0.225, 0.225])

        doc.h3("By size of the signal gap")
        doc.p("Gap = picked candidate's standardized value minus the other side's. Terciles are cut separately for "
              "each signal over all of its picks (low / mid / high).")
        rows = []
        for sig, lab in SIGNALS:
            d = P[sig]
            if len(d) < 3:
                continue
            d = d.assign(t=pd.qcut(d.gap.rank(method="first"), 3, labels=["low", "mid", "high"]))
            for t in ("low", "mid", "high"):
                dd = d[d.t == t]
                rows.append([lab, t, f"{dd.gap.min():.2f}–{dd.gap.max():.2f}"] + rec_cells(dd))
        doc.table(["Signal", "Tercile", "Gap range"] + REC_HEAD, rows,
                  widths=[0.17, 0.08, 0.12, 0.17, 0.09, 0.1, 0.07, 0.12, 0.08])

        if kind == "side":
            doc.h3("By what was picked")
            rows = []
            for sig, lab in SIGNALS:
                d = P[sig]
                if not len(d):
                    continue
                for name, m in (("favorite", d.fav == True), ("dog", d.fav == False),  # noqa: E712
                                ("home team", d.site == "home"), ("road team", d.site == "road")):
                    rows.append([lab, name] + rec_cells(d[m]))
            doc.table(["Signal", "Pick"] + REC_HEAD, rows, widths=[0.2, 0.13, 0.19, 0.09, 0.1, 0.07, 0.12, 0.1])

            roles = ["road dog", "home favorite", "home dog", "road favorite", "neutral-site favorite",
                     "neutral-site dog"]

            def role_of(df):
                return np.where(df.fav == True, df.site.str.replace("neutral", "neutral-site") + " favorite",  # noqa: E712
                                df.site.str.replace("neutral", "neutral-site") + " dog")

            base = played[(played.kind == "side") & (played.line != 0)].copy()
            base["role"] = role_of(base)
            for sig in P:
                if len(P[sig]):
                    P[sig] = P[sig][P[sig].fav.notna()]
                    P[sig]["role"] = role_of(P[sig])
            doc.h3("By role of the pick")
            doc.p("Base rate = every team in that role in the test sample, picked or not. A signal's record in a role "
                  "reads against that base, not against 50%.")
            rows = []
            for rl in roles:
                b_ = base[base.role == rl]
                if not len(b_):
                    continue
                rows.append([rl, "base rate (all games)"] + rec_cells(b_))
                for sig, lab in SIGNALS:
                    d = P[sig]
                    rows.append(["", lab] + rec_cells(d[d.role == rl] if len(d) else d))
            doc.table(["Role", "Signal"] + REC_HEAD, rows, widths=[0.17, 0.19, 0.17, 0.08, 0.1, 0.07, 0.12, 0.1])

            doc.h3("Role of the pick by season, combined score")
            d = P["score"]
            rows = []
            for rl in roles[:4]:
                row = [rl]
                for s_ in seasons:
                    w, l, p_, pc, _, _ = rec(d[(d.role == rl) & (d.season == s_)])
                    row.append(f"{report.wlp(w, l, p_)} {report.pct(pc)}")
                rows.append(row)
            doc.table(["Role"] + [str(s_) for s_ in seasons], rows,
                      widths=[0.16] + [0.84 / len(seasons)] * len(seasons))
        else:
            doc.h3("By direction picked")
            rows = []
            for sig, lab in SIGNALS:
                d = P[sig]
                for name in ("over", "under"):
                    rows.append([lab, name] + rec_cells(d[d.dir == name] if len(d) else d))
            doc.table(["Signal", "Pick"] + REC_HEAD, rows, widths=[0.2, 0.13, 0.19, 0.09, 0.1, 0.07, 0.12, 0.1])

        doc.h3("Agreement between signals")
        doc.p("When two signals pick the same side, the record of that shared pick; when they split, the record of "
              "each signal's own pick (the two are mirror images, pushes aside). Games where either signal made no "
              "pick are left out of that pair.")
        base = [s for s, _ in SIGNALS if s != "score"]
        rows = []
        lab = dict(SIGNALS)
        for i in range(len(base)):
            for j in range(i + 1, len(base)):
                x, y = P[base[i]], P[base[j]]
                if not len(x) or not len(y):
                    continue
                m = x.merge(y[["game_id", "pick"]], on="game_id", suffixes=("", "_y"))
                agree, split = m[m.pick == m.pick_y], m[m.pick != m.pick_y]
                rows.append([f"{lab[base[i]]} + {lab[base[j]]}", "agree"] + rec_cells(agree))
                rows.append([f"{lab[base[i]]} + {lab[base[j]]}", f"split: {lab[base[i]]}'s pick"] + rec_cells(split))
        x, y, z_ = P["sit"], P["sweep"], P["net"]
        if len(x) and len(y) and len(z_):
            m = x.merge(y[["game_id", "pick"]], on="game_id", suffixes=("", "_y")).merge(
                z_[["game_id", "pick"]].rename(columns={"pick": "pick_z"}), on="game_id")
            rows.append(["all three", "agree"] + rec_cells(m[(m.pick == m.pick_y) & (m.pick == m.pick_z)]))
        doc.table(["Signals", "Case"] + REC_HEAD, rows, widths=[0.27, 0.2, 0.15, 0.08, 0.08, 0.06, 0.1, 0.06])

        doc.h3("How correlated the signals are")
        d = played[played.kind == kind]
        key = d.fav if kind == "side" else (d.dir == "over")
        ref = d[key == True]  # noqa: E712
        oth = d[key == False].set_index("game_id")  # noqa: E712
        ref = ref[ref.game_id.isin(oth.index)].set_index("game_id")
        diffs = pd.DataFrame({lab_: ref[s + "_s"] - oth.loc[ref.index, s + "_s"] for s, lab_ in SIGNALS if s != "score"})
        corr = diffs.corr(method="spearman")
        doc.p("Spearman correlation, across games, of each signal's " +
              ("favorite-minus-dog" if kind == "side" else "over-minus-under") + " difference.")
        doc.table([""] + list(corr.columns), [[r] + [f"{v:+.2f}" for v in corr.loc[r]] for r in corr.index],
                  widths=[0.25, 0.25, 0.25, 0.25])
        doc.page()


def main():
    global TG, GM, ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--seasons", default="2019,2021,2022,2023,2024,2025,2026")
    ap.add_argument("--exclude", default="2020")
    ap.add_argument("--window", type=int, default=4)
    ap.add_argument("--first-season", type=int, default=2015)
    ap.add_argument("--current-week", type=int, default=None, help="last week to test in the current season")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports", "backtest"))
    a = ap.parse_args()
    a.exclude = tuple(int(x) for x in a.exclude.split(",") if x)
    test = [int(x) for x in a.seasons.split(",") if int(x) not in a.exclude]
    ARGS = a
    os.makedirs(a.out, exist_ok=True)
    cpath = os.path.join(a.out, "candidates.csv")

    games = data.load_games()
    last = int(games.season.max())
    stats = data.load_team_game_stats(range(a.first_season, last + 1), last)
    box = data.load_team_week(range(a.first_season, last + 1), last)
    TG = build.build_team_games(games, stats, a.first_season, box)
    GM = build.build_games(TG)

    if a.reuse and os.path.exists(cpath):
        c = pd.read_csv(cpath)
    else:
        jobs = []
        for s in test:
            wk = GM[(GM.season == s) & GM.total_line.notna() & GM.spread_line.notna()]
            if a.current_week and s == last:
                wk = wk[wk.week <= a.current_week]
            wk = wk[wk.pts.notna()] if s == last else wk
            jobs += [(s, int(w)) for w in sorted(wk.week.unique())]
        print(f"{len(jobs)} weeks to run on {a.workers} workers", flush=True)
        with Pool(a.workers) as pool:
            parts = []
            for k, df in enumerate(pool.imap(run_week, jobs), 1):
                if df is not None:
                    parts.append(df)
                if k % 10 == 0:
                    print(f"  {k}/{len(jobs)}", flush=True)
        c = attach_outcomes(pd.concat(parts, ignore_index=True), TG, GM)
        c.to_csv(cpath, index=False)

    for kind, label, name in (("side", "Sides (ATS)", "backtest_sides"), ("total", "Totals (O/U)", "backtest_totals")):
        doc = report.Doc()
        summarize(c, a, doc, [(kind, label)])
        with open(os.path.join(a.out, name + ".md"), "w") as f:
            f.write(report.to_markdown(doc.blocks))
        pdf = os.path.join(a.out, name + ".pdf")
        report.to_pdf(doc.blocks, pdf, f"Signal backtest — {label}")
        print(f"Wrote {pdf}")


if __name__ == "__main__":
    main()
