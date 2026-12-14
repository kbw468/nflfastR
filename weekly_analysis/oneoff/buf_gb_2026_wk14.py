#!/usr/bin/env python3
"""BUF at GB, 2026 week 14: play-by-play splits on a custom (starting-QB) game sample.

Feeds: nflverse play_by_play_2026, ftn_charting_2026, players.csv. nflverse has not published
pbp_participation_2026, so personnel / coverage / routes / pressure / time-to-throw do not exist here.
"""
import json
import os
import sys
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from wa import report  # noqa: E402

CACHE = os.path.join(os.path.dirname(HERE), "cache")
REL = "https://github.com/nflverse/nflverse-data/releases/download/"
SEASON = 2026
CUSTOM_SAMPLE = {
    "BUF": {1: ("HOU", "road"), 2: ("DET", "home"), 3: ("LAC", "home"), 4: ("NE", "home"), 5: ("LA", "road"),
            6: ("LV", "road"), 12: ("KC", "home")},
    "GB": {2: ("NYJ", "road"), 3: ("ATL", "home"), 6: ("DAL", "home"), 7: ("DET", "road"), 8: ("CAR", "home"),
           9: ("NE", "road"), 10: ("MIN", "home"), 12: ("LA", "road")},
}
COMMENTS = {}
if os.path.exists(os.path.join(HERE, "buf_gb_comments.json")):
    COMMENTS = json.load(open(os.path.join(HERE, "buf_gb_comments.json")))


def fetch(rel, name, refresh=False):
    path = os.path.join(CACHE, name)
    if refresh or not os.path.exists(path):
        urllib.request.urlretrieve(REL + rel, path + ".part")
        os.replace(path + ".part", path)
    return path


# ---------- formatting ----------

def star(n):
    return f"{n}*" if n < 20 else f"{n}"


def share(k, n):
    return "—" if n == 0 else f"{100 * k / n:.1f}% (n={star(n)})"


def avg(x, d=2):
    x = pd.Series(x).dropna()
    return "—" if not len(x) else f"{x.mean():.{d}f} (n={star(len(x))})"


def signed_avg(x, d=2):
    x = pd.Series(x).dropna()
    return "—" if not len(x) else f"{x.mean():+.{d}f} (n={star(len(x))})".replace("-", "−")


def box_bucket(b):
    if pd.isna(b) or b == 0:
        return "unknown"
    return "≤6" if b <= 6 else ("7" if b == 7 else "8+")


def score_state(diff):
    if diff > 0:
        return "leading"
    if diff == 0:
        return "tied"
    return "trailing 1–8" if diff >= -8 else "trailing 9+"


# ---------- data ----------

def load(refresh=False):
    games = pd.read_csv(os.path.join(CACHE, "games.csv"))
    pbp = pd.read_csv(fetch(f"pbp/play_by_play_{SEASON}.csv.gz", f"pbp_{SEASON}.csv.gz", refresh), low_memory=False)
    ftn = pd.read_csv(fetch(f"ftn_charting/ftn_charting_{SEASON}.csv", f"ftn_charting_{SEASON}.csv", refresh))
    players = pd.read_csv(fetch("players/players.csv", "players.csv"), usecols=["gsis_id", "position"])
    ftn = ftn.rename(columns={"nflverse_game_id": "game_id", "nflverse_play_id": "play_id"})
    keep = ["game_id", "play_id", "n_defense_box", "is_play_action", "n_blitzers", "n_pass_rushers", "is_screen_pass"]
    d = pbp.merge(ftn[keep], on=["game_id", "play_id"], how="left")
    d["ftn"] = d.n_defense_box.notna()
    pos = dict(zip(players.gsis_id, players.position))
    d["rec_pos"] = d.receiver_player_id.map(pos)
    d["rush_pos"] = d.rusher_player_id.map(pos)
    # scrimmage plays: no kneels, spikes, nullified plays (play_type no_play) or two-point tries
    d = d[d.play_type.isin(["pass", "run"]) & (d.qb_kneel != 1) & (d.qb_spike != 1) &
          (d.two_point_attempt != 1) & (d.season_type == "REG")].copy()
    d["dropback"] = d["pass"] == 1
    d["designed_run"] = (d["rush"] == 1) & (d["pass"] == 0)
    d["box"] = d.n_defense_box.map(box_bucket)
    d["stacked"] = d.n_defense_box >= 8
    d["pa"] = d.is_play_action.astype("boolean")
    gate = d.run_gap.fillna("")
    d["run_lane"] = np.where(d.run_location == "middle", "inside",
                             np.where(gate == "guard", "inside",
                                      np.where(gate.isin(["tackle", "end"]), "outside", "unknown")))
    d["off_state"] = d.score_differential.map(lambda x: score_state(x) if pd.notna(x) else "unknown")

    ids = {}
    for team, wk in CUSTOM_SAMPLE.items():
        g = games[(games.season == SEASON) & (games.game_type == "REG") & games.week.isin(list(wk)) &
                  ((games.home_team == team) | (games.away_team == team))]
        ids[team] = dict(zip(g.week, g.game_id))
    return games, d, ids


def sample_list(games, ids):
    rows = []
    for team, wk in CUSTOM_SAMPLE.items():
        for w, (opp, loc) in wk.items():
            g = games[games.game_id == ids[team].get(w)]
            if not len(g):
                rows.append([team, w, opp, loc, "NOT FOUND", "", ""])
                continue
            g = g.iloc[0]
            home = g.home_team == team
            ok = (g.away_team if home else g.home_team) == opp and ("home" if home else "road") == loc
            rows.append([team, w, opp, loc, g.game_id, f"{int(g.away_score)}–{int(g.home_score)}",
                         (g.away_qb_name if home else g.home_qb_name) + ("" if ok else "  ← MISMATCH")])
    return rows


# ---------- tackles ----------

TACKLE_COLS = (["solo_tackle_1", "solo_tackle_2", "tackle_with_assist_1", "tackle_with_assist_2"] +
               [f"assist_tackle_{i}" for i in range(1, 5)])


def tackles(df, team):
    rows = []
    for c in TACKLE_COLS:
        x = df[[c + "_player_name", c + "_team"]].dropna()
        x = x[x[c + "_team"] == team]
        rows.append(x[c + "_player_name"])
    s = pd.concat(rows) if rows else pd.Series(dtype=object)
    return s.value_counts()


# ---------- report ----------

def main():
    refresh = "--refresh" in sys.argv
    games, d, ids = load(refresh)
    S = {t: d[d.game_id.isin(ids[t].values())] for t in ids}
    BUF_O = S["BUF"][S["BUF"].posteam == "BUF"]
    BUF_D = S["BUF"][S["BUF"].defteam == "BUF"]
    GB_O = S["GB"][S["GB"].posteam == "GB"]
    GB_D = S["GB"][S["GB"].defteam == "GB"]
    doc = report.Doc()
    say = lambda q: doc.p(COMMENTS.get(q, "")) if COMMENTS.get(q) else None  # noqa: E731

    doc.h1("BUF at GB · 2026 Week 14 — play-by-play splits on the custom sample")
    doc.p("Feeds: nflverse play_by_play_2026, FTN charting 2026 (box count, play-action, blitzers, pass rushers), "
          "nflverse players (positions). Excluded everywhere: kneels, spikes, plays wiped out by penalty, two-point "
          "tries. nflverse has not published 2026 participation data, so personnel, coverage, man/zone, routes, "
          "alignment, pressure and time to throw do not exist for this season; every part that needs them is "
          "skipped and listed at the end. Cells under 20 are marked *. Box count: FTN defenders in the box; "
          "plays FTN did not chart are shown as 'unknown', not dropped.")

    doc.h2("Custom sample — games used")
    doc.table(["Team", "Week", "Opponent", "Site", "game_id", "Score (away–home)", "Opponent QB of record (nflverse)"],
              sample_list(games, ids), widths=[0.07, 0.07, 0.1, 0.08, 0.2, 0.15, 0.33])
    doc.p(f"Plays in sample after exclusions: BUF offense {len(BUF_O)}, BUF defense {len(BUF_D)}, "
          f"GB offense {len(GB_O)}, GB defense {len(GB_D)}.")

    # Q1
    doc.h2("Q1. Packers defense by the offense's personnel")
    doc.p("Personnel, one-deep/two-deep and man/zone are not in the 2026 data. Stacked-box share is shown for all "
          "Packers defensive snaps in the sample, then by down with the score within 8, with Detroit separate.")
    rows = []
    def q1row(lab, x):
        ch = x[x.box != "unknown"]
        return [lab, len(x), share(int(ch.stacked.sum()), len(ch)), int((x.box == "unknown").sum())]
    rows.append(q1row("all snaps", GB_D))
    close = GB_D[GB_D.score_differential.abs() <= 8]
    rows.append(q1row("score within 8 · 1st & 2nd down", close[close.down.isin([1, 2])]))
    rows.append(q1row("score within 8 · 3rd down", close[close.down == 3]))
    det = GB_D[GB_D.game_id == ids["GB"][7]]
    rows.append(q1row("week 7 at DET · all snaps", det))
    dc = det[det.score_differential.abs() <= 8]
    rows.append(q1row("week 7 at DET · within 8 · 1st & 2nd", dc[dc.down.isin([1, 2])]))
    rows.append(q1row("week 7 at DET · within 8 · 3rd down", dc[dc.down == 3]))
    doc.table(["Split", "Snaps", "Stacked box (8+), share of charted snaps", "Box not charted"], rows,
              widths=[0.4, 0.12, 0.32, 0.16])
    say("Q1")

    # Q2
    doc.h2("Q2. Bills offense on the road")
    road = BUF_O[BUF_O.game_id.isin([ids["BUF"][w] for w in (1, 5, 6)])]
    doc.p("Weeks 1, 5, 6. Personnel and coverage are not in the data, so the personnel split and the one-deep/"
          "two-deep split are skipped; the totals they would split are shown.")
    db = road[road.dropback]
    pa_known = db[db.pa.notna()]
    doc.table(["Plays", "Run share", "Pass (dropback) share", "Play-action share of dropbacks"],
              [[star(len(road)), share(int(road.designed_run.sum()), len(road)), share(int(road.dropback.sum()), len(road)),
                share(int(pa_known.pa.sum()), len(pa_known))]], widths=[0.2, 0.25, 0.25, 0.3])
    allen = db[(db.passer_player_name == "J.Allen") | (db.rusher_player_name == "J.Allen")]
    doc.table(["Allen dropbacks (road)", "Yards per dropback", "EPA per dropback"],
              [[star(len(allen)), avg(allen.yards_gained), signed_avg(allen.epa, 3)]], widths=[0.34, 0.33, 0.33])
    cook = road[road.designed_run & (road.rusher_player_name == "J.Cook")]
    rows = []
    for b in ("≤6", "7", "8+", "unknown"):
        x = cook[cook.box == b]
        rows.append([b, star(len(x)), avg(x.yards_gained) if len(x) else "—"])
    doc.table(["Box", "Cook carries", "Yards per carry"], rows, widths=[0.3, 0.3, 0.4])
    say("Q2")

    # Q3
    doc.h2("Q3. Kincaid")
    doc.p("Routes, alignment and personnel are not in the data, so routes, alignment and yards per route are "
          "skipped. Targets across the Bills sample:")
    k = BUF_O[BUF_O.receiver_player_name == "D.Kincaid"]
    rows = []
    for w, gid in ids["BUF"].items():
        x = k[k.game_id == gid]
        rows.append([w, CUSTOM_SAMPLE["BUF"][w][0], star(len(x)), int(x.complete_pass.sum()),
                     int(x.yards_gained[x.complete_pass == 1].sum()), int(x.pass_touchdown.sum())])
    rows.append(["all", "", star(len(k)), int(k.complete_pass.sum()), int(k.yards_gained[k.complete_pass == 1].sum()),
                 int(k.pass_touchdown.sum())])
    doc.table(["Week", "Opp", "Targets", "Catches", "Yards", "TD"], rows, widths=[0.12, 0.12, 0.19, 0.19, 0.19, 0.19])
    say("Q3")

    # Q4
    doc.h2("Q4. Bills defense against tight ends")
    doc.p("Coverage shell, man/zone, personnel and routes are not in the data. Blitz rate (FTN: one or more "
          "blitzers) on opponent dropbacks is shown overall and for Las Vegas and Kansas City.")
    def blitz_row(lab, x):
        c = x[x.dropback & x.ftn & (x.n_pass_rushers > 0)]
        return [lab, star(int(x.dropback.sum())), share(int((c.n_blitzers > 0).sum()), len(c)),
                int(x.dropback.sum()) - len(c)]
    doc.table(["Split", "Opponent dropbacks", "Blitz rate (charted dropbacks)", "Dropbacks not charted"],
              [blitz_row("all Bills sample", BUF_D),
               blitz_row("week 6 at LV", BUF_D[BUF_D.game_id == ids["BUF"][6]]),
               blitz_row("week 12 vs KC", BUF_D[BUF_D.game_id == ids["BUF"][12]])],
              widths=[0.3, 0.2, 0.3, 0.2])
    te = BUF_D[BUF_D.rec_pos == "TE"]
    doc.p(f"For reference (targets, not routes): opposing tight ends were targeted {len(te)} times in the Bills "
          f"sample, {int(te.complete_pass.sum())} catches, {int(te.yards_gained[te.complete_pass == 1].sum())} yards.")
    say("Q4")

    # Q5
    doc.h2("Q5. Packers coverage as the game goes on")
    doc.p("One-deep/two-deep is not in the data; stacked-box share by quarter and by the Packers' score state.")
    GB_D = GB_D.assign(def_state=(-GB_D.score_differential).map(score_state))
    rows = []
    for q in (1, 2, 3, 4, 5):
        x = GB_D[GB_D.qtr == q]
        if not len(x):
            continue
        ch = x[x.box != "unknown"]
        rows.append(["OT" if q == 5 else f"Q{q}", star(len(x)), share(int(ch.stacked.sum()), len(ch))])
    doc.table(["Quarter", "Snaps", "Stacked box share"], rows, widths=[0.3, 0.3, 0.4])
    rows = []
    for st in ("leading", "tied", "trailing 1–8", "trailing 9+"):
        x = GB_D[GB_D.def_state == st]
        ch = x[x.box != "unknown"]
        rows.append([f"Packers {st}", star(len(x)), share(int(ch.stacked.sum()), len(ch))])
    doc.table(["Score", "Snaps", "Stacked box share"], rows, widths=[0.3, 0.3, 0.4])
    say("Q5")

    # Q6 / Q7
    doc.h2("Q6. Bills pass rush, road vs home")
    doc.p("Skipped: pressure, time to pressure and pressures by defender are not in the 2026 data.")
    doc.h2("Q7. Packers pass protection at home")
    doc.p("Skipped: pressure allowed (by source or matchup) and time to throw are not in the 2026 data.")

    # Q8
    doc.h2("Q8. Watson and Golden")
    doc.p("Throw depth from air yards. One-deep/two-deep is not in the data, so that split is skipped.")
    home_ids = {ids["GB"][w] for w, (_, loc) in CUSTOM_SAMPLE["GB"].items() if loc == "home"}
    def depth(a):
        if pd.isna(a):
            return "unknown"
        return "behind LOS" if a < 0 else ("0–9" if a < 10 else ("10–19" if a < 20 else "20+"))
    for name, lab in (("C.Watson", "Watson"), ("M.Golden", "Golden")):
        x = GB_O[GB_O.receiver_player_name == name].copy()
        x["site"] = np.where(x.game_id.isin(home_ids), "home", "road")
        x["depth"] = x.air_yards.map(depth)
        doc.h3(lab)
        for split, col, vals in (("Depth", "depth", ["behind LOS", "0–9", "10–19", "20+", "unknown"]),
                                 ("Play-action", "pa", [True, False])):
            rows = []
            for site in ("home", "road"):
                for v in vals:
                    y = x[(x.site == site) & (x[col] == v)]
                    if col == "depth" and v == "unknown" and not len(y):
                        continue
                    rows.append([site, {True: "play-action", False: "no play-action"}.get(v, v), star(len(y)),
                                 int(y.complete_pass.sum()), int(y.yards_gained[y.complete_pass == 1].sum()),
                                 int(y.pass_touchdown.sum())])
            if col == "pa":
                y = x[x.pa.isna()]
                if len(y):
                    rows.append(["both", "not charted", star(len(y)), int(y.complete_pass.sum()),
                                 int(y.yards_gained[y.complete_pass == 1].sum()), int(y.pass_touchdown.sum())])
            doc.table(["Site", split, "Targets", "Catches", "Yards", "TD"], rows,
                      widths=[0.12, 0.24, 0.16, 0.16, 0.16, 0.16])
    say("Q8")

    # Q9
    doc.h2("Q9. How the Packers defend tight ends")
    doc.p("Routes and the defender in coverage are not in the data, so this lists every pass targeting an "
          "opposing tight end (targets only, not all routes); the defender-position summary is skipped.")
    te = GB_D[GB_D.rec_pos == "TE"].sort_values(["week", "play_id"])
    rows = []
    for x in te.itertuples():
        res = "INT" if x.interception == 1 else ("complete" if x.complete_pass == 1 else "incomplete")
        rows.append([x.week, x.posteam, x.receiver_player_name, f"{int(x.down)}&{int(x.ydstogo)}" if pd.notna(x.down) else "",
                     "" if pd.isna(x.air_yards) else f"{x.air_yards:.0f}", x.pass_location if pd.notna(x.pass_location) else "",
                     res, int(x.yards_gained) if x.complete_pass == 1 else 0, "TD" if x.pass_touchdown == 1 else ""])
    doc.table(["Wk", "Opp", "Tight end", "Down", "Air yds", "Location", "Result", "Yards", "TD"], rows,
              widths=[0.06, 0.08, 0.2, 0.1, 0.1, 0.12, 0.14, 0.1, 0.1])
    doc.p(f"Total: {len(te)} targets, {int(te.complete_pass.sum())} catches, "
          f"{int(te.yards_gained[te.complete_pass == 1].sum())} yards, {int(te.pass_touchdown.sum())} TD, "
          f"{int(te.interception.sum())} INT.")
    say("Q9")

    # Q10
    doc.h2("Q10. Packers run game at home")
    doc.p("Run concept is not in the data; running backs by box count. Success = positive EPA.")
    h = GB_O[GB_O.game_id.isin(home_ids) & GB_O.designed_run & (GB_O.rush_pos == "RB")]
    rows = []
    for rb, x in h.groupby("rusher_player_name"):
        for b in ("all", "≤6", "7", "8+", "unknown"):
            y = x if b == "all" else x[x.box == b]
            if not len(y):
                continue
            rows.append([rb, b, star(len(y)), f"{y.yards_gained.mean():.2f}", f"{100 * (y.epa > 0).mean():.1f}%"])
    doc.table(["Back", "Box", "Carries", "Yards per carry", "Success rate"], rows,
              widths=[0.24, 0.14, 0.18, 0.22, 0.22])
    say("Q10")

    # Q11
    doc.h2("Q11. Bills run defense by run direction")
    doc.p("Run concept (counter) is not in the data. Inside = middle or guard gap, outside = tackle or end gap, "
          "from the play-by-play run gap. Designed runs only.")
    r = BUF_D[BUF_D.designed_run]
    rows = []
    for lane in ("inside", "outside", "unknown"):
        x = r[r.run_lane == lane]
        rows.append([lane, star(len(x)), f"{x.yards_gained.mean():.2f}" if len(x) else "—",
                     f"{100 * (x.epa > 0).mean():.1f}%" if len(x) else "—"])
    doc.table(["Run direction", "Carries", "Yards per carry allowed", "Success rate allowed"], rows,
              widths=[0.25, 0.2, 0.3, 0.25])
    for lane in ("inside", "outside"):
        t = tackles(r[r.run_lane == lane], "BUF").head(5)
        doc.p(f"Top tacklers, {lane} runs (solo + assisted involvements): " +
              ", ".join(f"{n} {c}" for n, c in t.items()))
    say("Q11")

    # Q12
    doc.h2("Q12. Game flow by score")
    doc.p("Seconds per play = game-clock seconds from one snap to the next within the same drive. Drives are "
          "grouped by the score when they started. 'Trailing 9+' is shown so no snaps are dropped.")
    for team, O in (("BUF", BUF_O), ("GB", GB_O)):
        O = O.sort_values(["game_id", "play_id"]).copy()
        nxt = O.groupby(["game_id", "fixed_drive"]).game_seconds_remaining.shift(-1)
        O["secs"] = O.game_seconds_remaining - nxt
        first = O.groupby(["game_id", "fixed_drive"]).head(1).set_index(["game_id", "fixed_drive"]).off_state
        drv = O.groupby(["game_id", "fixed_drive"]).size().rename("plays").to_frame().join(first)
        rows = []
        for st in ("leading", "tied", "trailing 1–8", "trailing 9+"):
            e = O[(O.off_state == st) & O.down.isin([1, 2])]
            dd = drv[drv.off_state == st]
            rows.append([st, share(int(e.designed_run.sum()), len(e)), share(int(e.dropback.sum()), len(e)),
                         f"{dd.plays.mean():.2f} (drives={star(len(dd))})" if len(dd) else "—",
                         avg(O[(O.off_state == st)].secs, 1)])
        doc.h3(f"{team} offense")
        doc.table(["Score", "Early-down run share", "Early-down pass share", "Plays per drive", "Seconds per play"],
                  rows, widths=[0.16, 0.21, 0.21, 0.21, 0.21])
    say("Q12")

    # Q13
    doc.h2("Q13. Inside the 10-yard line")
    doc.p("Personnel is not in the data, so personnel used and personnel faced on touchdowns are skipped.")
    for team, O in (("BUF", BUF_O), ("GB", GB_O)):
        x = O[O.yardline_100 <= 10]
        doc.h3(f"{team} offense inside the 10")
        doc.table(["Plays", "Run share", "Pass share"],
                  [[star(len(x)), share(int(x.designed_run.sum()), len(x)), share(int(x.dropback.sum()), len(x))]],
                  widths=[0.3, 0.35, 0.35])
        car = x[x.rush == 1].rusher_player_name.value_counts()
        tg = x[x.receiver_player_name.notna()].receiver_player_name.value_counts()
        doc.p("Carries (incl. QB runs): " + ", ".join(f"{n} {c}" for n, c in car.items()) + ". Targets: " +
              ", ".join(f"{n} {c}" for n, c in tg.items()) + ".")
    for team, D in (("BUF", BUF_D), ("GB", GB_D)):
        x = D[(D.yardline_100 <= 10) & (D.touchdown == 1) & (D.td_team == D.posteam)]
        doc.p(f"{team} defense: {len(x)} offensive touchdowns allowed inside the 10 in the sample "
              f"({int(x.designed_run.sum())} run, {int(x.dropback.sum())} pass); personnel faced not available.")
    say("Q13")

    # Q14
    doc.h2("Q14. Who makes the tackles")
    doc.p("Run concept (gap vs zone) and personnel are not in the data. Packers tackles by run direction "
          "(inside vs outside, from the run gap) on designed runs in the Packers sample:")
    r = GB_D[GB_D.designed_run]
    rows = []
    t_in, t_out = tackles(r[r.run_lane == "inside"], "GB"), tackles(r[r.run_lane == "outside"], "GB")
    tot = (t_in.add(t_out, fill_value=0)).sort_values(ascending=False).head(12)
    for n in tot.index:
        rows.append([n, star(int(t_in.get(n, 0))), star(int(t_out.get(n, 0))), int(tot[n])])
    doc.table(["Packers defender", "Inside runs", "Outside runs", "Total"], rows, widths=[0.4, 0.2, 0.2, 0.2])
    doc.p(f"Designed runs in sample: inside {int((r.run_lane == 'inside').sum())}, outside "
          f"{int((r.run_lane == 'outside').sum())}, direction unknown {int((r.run_lane == 'unknown').sum())}.")
    doc.p("Bills tackles against three-receiver passing plays by catch location: skipped (personnel and receiver "
          "alignment are not in the data).")
    say("Q14")

    doc.h2("Fields that were missing")
    doc.bullets([
        "Offense personnel (11/12/13…) — needs nflverse pbp_participation, not published for 2026: Q1, Q2, Q3, Q4, "
        "Q13, Q14.",
        "Coverage shell (one-deep / two-deep) and man vs zone — participation: Q1, Q2, Q4, Q5, Q8.",
        "Routes run, route type, receiver alignment (inline/slot/wide/backfield), yards per route — participation: "
        "Q3, Q4 (top-TE-route snaps), Q9, Q14.",
        "Pressure, time to pressure, pressures by defender, pass-protection matchups, time to throw — participation "
        "/ NGS: Q6, Q7. (Play-by-play has QB hits and sacks only; not substituted.)",
        "Defender in coverage — not in any nflverse feed: Q9.",
        "Run concept (counter / outside zone / inside zone / power, gap vs zone) — not in any nflverse feed: Q10, "
        "Q11, Q14. Inside vs outside comes from the play-by-play run gap.",
        "League comparisons were not requested by any question, so none are shown.",
    ])

    out = os.path.join(os.path.dirname(HERE), "reports", "oneoff")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "BUF_GB_2026_wk14_splits.md"), "w") as f:
        f.write(report.to_markdown(doc.blocks))
    report.to_pdf(doc.blocks, os.path.join(out, "BUF_GB_2026_wk14_splits.pdf"), "BUF at GB splits")
    print(report.to_markdown(doc.blocks))


if __name__ == "__main__":
    main()
