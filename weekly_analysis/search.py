#!/usr/bin/env python3
"""In-sample search for the highest-hitting rule. Deliberately overfit: every rule is scored on the same
games it was chosen on. Reads the sensitivity runs in reports/sensitivity/.

    python3 search.py
"""
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sensitivity as SE  # noqa: E402
from wa import data  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SENS = os.path.join(HERE, "reports", "sensitivity")
OUT = os.path.join(HERE, "reports", "search")
W = [0.0, 0.5, 1.0, 2.0]
WEIGHTS = [w for w in itertools.product(W, W, W) if any(w)]
GAPQ = [1.0, 0.5, 0.33, 0.2, 0.1]
WEEKS = {"all weeks": (1, 18), "weeks 1–6": (1, 6), "weeks 7–12": (7, 12), "weeks 13–18": (13, 18),
         "weeks 4–18": (4, 18)}
FLOORS = [600, 400, 250, 150, 100, 60, 40]


def side_games(c, played_only=True):
    s = c[(c.kind == "side") & (c.res.notna() if played_only else True)].copy()
    s["is_home"] = s.site.eq("home")
    # neutral games: first team alphabetically plays the "home" slot
    neu = s.site.eq("neutral")
    if neu.any():
        s.loc[neu, "is_home"] = s[neu].groupby("game_id").team.transform(lambda t: t == t.min()).astype(bool)
    h = s[s.is_home].set_index("game_id")
    a = s[~s.is_home].set_index("game_id")
    idx = h.index.intersection(a.index)
    h, a = h.loc[idx], a.loc[idx]
    g = pd.DataFrame({"season": h.season, "week": h.week, "home_line": h.line, "neutral": h.site.eq("neutral"),
                      "home_team": h.team, "away_team": a.team})
    for k in ("sit", "sweep", "net"):
        g[k] = (h[k + "_s"] - a[k + "_s"]).values
    g["home_res"] = h.res.values
    return g.reset_index()


def total_games(c, played_only=True):
    t = c[(c.kind == "total") & (c.res.notna() if played_only else True) & (c.dir == "over")].set_index("game_id")
    g = pd.DataFrame({"season": t.season, "week": t.week, "total_line": t.total_line, "play": t.play})
    for k in ("sit", "sweep", "net"):
        g[k] = t[k + "_s"]  # over minus under is 2x this; sign and ranking are what matter
    g["over_res"] = t.res.values
    return g.reset_index()


def parse_weights(s):
    return tuple(float(x.split()[-1]) for x in s.split(" / "))


def apply_rule(gm, rule):
    """Picks a rule makes on a game table: DataFrame of game_id, season, week, pick, gap, res."""
    kind = rule["kind"]
    comp = gm[["sit", "sweep", "net"]].values
    v = comp @ np.array(parse_weights(rule["weights"]))
    pick_home = v > 0
    sgn = np.where(pick_home, 1, -1)
    m = v != 0
    lo, hi = WEEKS[rule["weeks"]]
    m &= (gm.week.values >= lo) & (gm.week.values <= hi)
    if rule["agree"] == "sweep z agrees":
        m &= (np.sign(comp[:, 1]) * sgn) > 0
    elif rule["agree"] == "all three agree":
        m &= np.all((np.sign(comp) * sgn[:, None]) > 0, axis=1)
    if float(rule["gap_top"]) < 1:
        m &= np.abs(v) >= float(rule["gap_min"])
    if kind == "side":
        pl = np.where(pick_home, gm.home_line.values, -gm.home_line.values)
        neutral = gm.neutral.values
        home, road = pick_home & ~neutral, ~pick_home & ~neutral
        role = {"any side": m, "favorite": pl < 0, "dog": pl > 0, "home team": home, "road team": road,
                "road dog": road & (pl > 0), "home dog": home & (pl > 0), "road favorite": road & (pl < 0),
                "home favorite": home & (pl < 0)}[rule["role"]]
        al = np.abs(pl)
        band = {"any line": m, "line ≤3": al <= 3, "line 3.5–6.5": (al >= 3.5) & (al <= 6.5),
                "line ≥7": al >= 7}[rule["band"]]
        team = np.where(pick_home, gm.home_team.values, gm.away_team.values)
        play = [f"{t} {'+' if x > 0 else '−'}{abs(x):.1f}" for t, x in zip(team, pl)]
        res = gm.home_res.values
        res = np.where(pick_home, res, pd.Series(res).map({"W": "L", "L": "W", "P": "P"}).values)
    else:
        role = {"either direction": m, "over": pick_home, "under": ~pick_home}[rule["role"]]
        tl = gm.total_line.values
        band = {"any total": m, "total ≤41": tl <= 41, "total 41.5–46.5": (tl >= 41.5) & (tl <= 46.5),
                "total ≥47": tl >= 47}[rule["band"]]
        play = [p.rsplit(" over ", 1)[0] + (" over " if ph else " under ") + p.rsplit(" over ", 1)[1]
                for p, ph in zip(gm.play.values, pick_home)]
        res = gm.over_res.values
        res = np.where(pick_home, res, pd.Series(res).map({"W": "L", "L": "W", "P": "P"}).values)
    m = m & role & band
    out = pd.DataFrame({"game_id": gm.game_id.values, "season": gm.season.values, "week": gm.week.values,
                        "pick": play, "gap": np.abs(v), "res": res})
    return out[m].reset_index(drop=True)


def evaluate(gm, kind, cfg, rows):
    comp = gm[["sit", "sweep", "net"]].values
    wk = gm.week.values
    if kind == "side":
        win_home = (gm.home_res == "W").values
        lose_home = (gm.home_res == "L").values
        hl = gm.home_line.values
        neutral = gm.neutral.values
    else:
        win_home = (gm.over_res == "W").values
        lose_home = (gm.over_res == "L").values
        tl = gm.total_line.values
    for wts in WEIGHTS:
        v = comp @ np.array(wts)
        pick_home = v > 0
        valid = v != 0
        gap = np.abs(v)
        win = np.where(pick_home, win_home, lose_home) & valid
        loss = np.where(pick_home, lose_home, win_home) & valid
        sgn = np.where(pick_home, 1, -1)
        agree_all = np.all((np.sign(comp) * sgn[:, None]) > 0, axis=1)
        agree_sweep = (np.sign(comp[:, 1]) * sgn) > 0
        if kind == "side":
            pl = np.where(pick_home, hl, -hl)
            fav, dog = pl < 0, pl > 0
            home = pick_home & ~neutral
            road = ~pick_home & ~neutral
            roles = {"any side": valid, "favorite": fav, "dog": dog, "home team": home, "road team": road,
                     "road dog": road & dog, "home dog": home & dog, "road favorite": road & fav,
                     "home favorite": home & fav}
            al = np.abs(pl)
            bands = {"any line": valid, "line ≤3": al <= 3, "line 3.5–6.5": (al >= 3.5) & (al <= 6.5),
                     "line ≥7": al >= 7}
        else:
            roles = {"either direction": valid, "over": pick_home, "under": ~pick_home}
            bands = {"any total": valid, "total ≤41": tl <= 41, "total 41.5–46.5": (tl >= 41.5) & (tl <= 46.5),
                     "total ≥47": tl >= 47}
        agrees = {"no agreement needed": valid, "sweep z agrees": agree_sweep, "all three agree": agree_all}
        weeks = {k: (wk >= lo) & (wk <= hi) for k, (lo, hi) in WEEKS.items()}
        for (rn, rm), (bn, bm), (wn, wm), (an, am) in itertools.product(
                roles.items(), bands.items(), weeks.items(), agrees.items()):
            m = valid & rm & bm & wm & am
            if m.sum() < 40:
                continue
            g = gap[m]
            ww, ll = win[m], loss[m]
            order = np.argsort(-g)
            cw, cl = np.cumsum(ww[order]), np.cumsum(ll[order])
            n_all = len(g)
            for q in GAPQ:
                k = max(1, int(round(q * n_all)))
                w_, l_ = int(cw[k - 1]), int(cl[k - 1])
                n = w_ + l_
                if n < 40:
                    continue
                thr = float(g[order][k - 1])
                rows.append((kind, cfg, wts, rn, bn, wn, an, q, thr, w_, l_, n, w_ / n))


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for name, *_ in SE.CONFIGS:
        c = pd.read_csv(os.path.join(SENS, f"candidates_{SE.slug(name)}.csv"))
        evaluate(side_games(c), "side", name, rows)
        evaluate(total_games(c), "total", name, rows)
        print(f"{name}: {len(rows)} rules so far", flush=True)
    r = pd.DataFrame(rows, columns=["kind", "config", "weights", "role", "band", "weeks", "agree", "gap_top",
                                    "gap_min", "w", "l", "n", "pct"])
    r["units"] = r.w - 1.1 * r.l
    r["weights"] = r.weights.map(lambda t: f"sit {t[0]:g} / sweep {t[1]:g} / breadth {t[2]:g}")
    r.to_csv(os.path.join(OUT, "all_rules.csv.gz"), index=False)

    best = []
    for kind in ("side", "total"):
        k = r[r.kind == kind]
        for f in FLOORS:
            kk = k[k.n >= f].sort_values(["pct", "n"], ascending=[False, False])
            if len(kk):
                best.append({"floor": f, **kk.iloc[0].to_dict()})
        top_units = k.sort_values("units", ascending=False).iloc[0].to_dict()
        best.append({"floor": "max units", **top_units})
    b = pd.DataFrame(best)
    # Rules that can fire late in the season (no early-week-only filter).
    late = r[r.weeks.isin(["all weeks", "weeks 13–18", "weeks 4–18"])]
    lb = []
    for kind in ("side", "total"):
        k = late[late.kind == kind]
        for f in FLOORS[1:]:
            kk = k[k.n >= f].sort_values(["pct", "n"], ascending=[False, False])
            if len(kk):
                lb.append({"floor": f, **kk.iloc[0].to_dict()})
        lb.append({"floor": "max units", **k.sort_values("units", ascending=False).iloc[0].to_dict()})
    pd.DataFrame(lb).to_csv(os.path.join(OUT, "best_rules_late.csv"), index=False)
    b.to_csv(os.path.join(OUT, "best_rules.csv"), index=False)
    with open(os.path.join(OUT, "best_rules.json"), "w") as f:
        json.dump(b.to_dict(orient="records"), f, indent=1, default=str)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 40)
    print(b[["kind", "floor", "config", "weights", "role", "band", "weeks", "agree", "gap_top", "w", "l", "pct",
             "units"]].to_string())


if __name__ == "__main__":
    main()
