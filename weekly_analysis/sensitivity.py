#!/usr/bin/env python3
"""Backtest the signals under looser and stricter requirements. Reports every rule set side by side;
nothing is selected or optimized.

    python3 sensitivity.py            # run all rule sets (about a minute each), then summarize
    python3 sensitivity.py --reuse    # summarize saved runs only
"""
import argparse
import os
import sys
from dataclasses import replace
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import backtest as BT  # noqa: E402
from wa import analysis as A  # noqa: E402
from wa import build, data, report  # noqa: E402

D = A.DEFAULT
SURV_LIB = dict(surv_n=25, surv_off=0.03, surv_half=0.01, surv_agree=0.5)
SURV_STR = dict(surv_n=60, surv_off=0.05, surv_half=0.03, surv_agree=0.7)
COND_LIB = dict(cond_n=5, total_n=5, total_top=40)
COND_STR = dict(cond_n=20, total_n=20, total_top=15)
BR_LIB = dict(side_breadth_z=0.25, total_breadth_z=0.5)
BR_STR = dict(side_breadth_z=1.0, total_breadth_z=1.5)

# name, description, params, window
CONFIGS = [
    ("current", "live report settings", D, 4),
    ("all liberal", "every knob loosened", replace(D, **SURV_LIB, **COND_LIB, **BR_LIB), 6),
    ("all strict", "every knob tightened", replace(D, **SURV_STR, **COND_STR, **BR_STR), 3),
    ("survival liberal", "survival test only, loosened", replace(D, **SURV_LIB), 4),
    ("survival strict", "survival test only, tightened", replace(D, **SURV_STR), 4),
    ("min-n liberal", "conditional / total-read n only, loosened", replace(D, **COND_LIB), 4),
    ("min-n strict", "conditional / total-read n only, tightened", replace(D, **COND_STR), 4),
    ("breadth liberal", "breadth |z| cutoff only, loosened", replace(D, **BR_LIB), 4),
    ("breadth strict", "breadth |z| cutoff only, tightened", replace(D, **BR_STR), 4),
    ("window ±6", "rolling window only, wider", D, 6),
    ("window ±3", "rolling window only, narrower (the Week 8 setting)", D, 3),
]


def slug(name):
    return name.replace(" ", "_").replace("±", "pm")


def run_config(name, prm, window, a):
    BT.ARGS = argparse.Namespace(window=window, exclude=a.exclude, params=prm)
    jobs = []
    last = int(BT.GM.season.max())
    for s in a.test:
        wk = BT.GM[(BT.GM.season == s) & BT.GM.total_line.notna() & BT.GM.spread_line.notna()]
        wk = wk[wk.pts.notna()] if s == last else wk
        jobs += [(s, int(w)) for w in sorted(wk.week.unique())]
    with Pool(a.workers) as pool:
        parts = [df for df in pool.imap(BT.run_week, jobs) if df is not None]
    return BT.attach_outcomes(pd.concat(parts, ignore_index=True), BT.TG, BT.GM)


def cells(d):
    w, l, p, pc, z, u = BT.rec(d)
    return [len(d), report.wlp(w, l, p), report.pct(pc), report.sg(z), report.sg(u, 1)]


def summarize(runs, a, doc):
    doc.h1("Sensitivity — looser vs. stricter requirements")
    doc.p(f"Same walk-forward as the backtest: test seasons {', '.join(map(str, a.test))}, "
          f"{', '.join(map(str, a.exclude))} excluded everywhere, closing lines, units at −110. Each rule set is a "
          "full rerun. The one-knob rows change a single group of requirements and leave the rest at the live "
          "settings, so each shows what that knob does on its own. Nothing is selected — every rule set is shown.")
    doc.h2("Rule sets")
    rows = []
    for name, desc, prm, win in CONFIGS:
        rows.append([name, f"{prm.surv_n} / {100 * prm.surv_off:g} / {100 * prm.surv_half:g} / {100 * prm.surv_agree:g}%",
                     f"{prm.cond_n} / {prm.total_n} / {prm.total_top}",
                     f"{prm.side_breadth_z:g} / {prm.total_breadth_z:g}", f"±{win}"])
    doc.table(["Rule set", "Survival: n / pts off 50 / half lean / seasons agree", "Min n: side cond / total combo / "
               "total rows", "Breadth |z|: sides / totals", "Window"], rows, widths=[0.18, 0.3, 0.24, 0.17, 0.11])

    doc.h2("What each rule set feeds the signals")
    rows = []
    for name, *_ in CONFIGS:
        c = runs[name]
        wk = c.drop_duplicates(["season", "week"])
        sd = c[c.kind == "side"]
        td = c[c.kind == "total"]
        rows.append([name, f"{wk.fav_surv.mean():.1f}", f"{wk.over_surv.mean():.1f}",
                     f"{(sd['for'] + sd['against']).mean():.1f}", f"{(td['for'] + td['against']).mean():.1f}",
                     f"{(sd.sweep != 0).mean():.0%}"])
    doc.table(["Rule set", "Surviving fav cuts / week", "Surviving over cuts + pairs / week",
               "Breadth cuts per side", "Breadth rows per total", "Sides with nonzero sweep z"], rows,
              widths=[0.2, 0.16, 0.18, 0.15, 0.15, 0.16])

    for kind, label in (("side", "Sides (ATS)"), ("total", "Totals (O/U)")):
        doc.page()
        doc.h1(label)
        for sig, slab in BT.SIGNALS:
            doc.h3(slab)
            rows = []
            for name, *_ in CONFIGS:
                c = runs[name]
                pk = BT.picks(c[c.res.notna()], kind, sig)
                rows.append([name] + cells(pk))
            doc.table(["Rule set", "Picks", "Record", "Pct", "z vs 50%", "Units"], rows,
                      widths=[0.26, 0.1, 0.22, 0.12, 0.14, 0.16])
        if kind == "side":
            doc.h3("Road dogs picked, by signal")
            rows = []
            for name, *_ in CONFIGS:
                c = runs[name]
                row = [name]
                for sig, _ in BT.SIGNALS:
                    pk = BT.picks(c[c.res.notna()], "side", sig)
                    d = pk[(pk.fav == False) & (pk.site == "road")] if len(pk) else pk  # noqa: E712
                    w, l, p, pc, z, u = BT.rec(d)
                    row.append(f"{report.wlp(w, l, p)} {report.pct(pc)} ({report.sg(u, 1)}u)")
                rows.append(row)
            doc.table(["Rule set"] + [s for _, s in BT.SIGNALS], rows, widths=[0.16, 0.21, 0.21, 0.21, 0.21])
        doc.h3("Low vs. high tercile of the signal gap")
        rows = []
        for name, *_ in CONFIGS:
            c = runs[name]
            row = [name]
            for sig, _ in BT.SIGNALS:
                pk = BT.picks(c[c.res.notna()], kind, sig)
                if len(pk) < 3:
                    row.append("—")
                    continue
                t = pd.qcut(pk.gap.rank(method="first"), 3, labels=["low", "mid", "high"])
                lo, hi = BT.rec(pk[t == "low"]), BT.rec(pk[t == "high"])
                row.append(f"{report.pct(lo[3])} → {report.pct(hi[3])}")
            rows.append(row)
        doc.table(["Rule set"] + [s for _, s in BT.SIGNALS], rows, widths=[0.2, 0.2, 0.2, 0.2, 0.2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seasons", default="2019,2021,2022,2023,2024,2025,2026")
    ap.add_argument("--exclude", default="2020")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--only", default=None, help="comma-separated rule-set names to (re)run")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports", "sensitivity"))
    a = ap.parse_args()
    a.exclude = tuple(int(x) for x in a.exclude.split(",") if x)
    a.test = [int(x) for x in a.seasons.split(",") if int(x) not in a.exclude]
    os.makedirs(a.out, exist_ok=True)

    games = data.load_games()
    last = int(games.season.max())
    stats = data.load_team_game_stats(range(2015, last + 1), last)
    box = data.load_team_week(range(2015, last + 1), last)
    BT.TG = build.build_team_games(games, stats, 2015, box)
    BT.GM = build.build_games(BT.TG)

    only = set(a.only.split(",")) if a.only else None
    runs = {}
    for name, desc, prm, win in CONFIGS:
        path = os.path.join(a.out, f"candidates_{slug(name)}.csv")
        if os.path.exists(path) and (a.reuse or (only and name not in only)):
            runs[name] = pd.read_csv(path)
            continue
        print(f"running {name} ...", flush=True)
        runs[name] = run_config(name, prm, win, a)
        runs[name].to_csv(path, index=False)

    doc = report.Doc()
    summarize(runs, a, doc)
    with open(os.path.join(a.out, "sensitivity.md"), "w") as f:
        f.write(report.to_markdown(doc.blocks))
    pdf = os.path.join(a.out, "sensitivity.pdf")
    report.to_pdf(doc.blocks, pdf, "Sensitivity")
    print(f"Wrote {pdf}")


if __name__ == "__main__":
    main()
