#!/usr/bin/env python3
"""BUF at GB, 2026 week 14: custom-sample splits with Sumer as the primary source.

Precedence: Sumer (team-week and player-week tables) wins wherever it has the field. FTN charting and
nflverse play-by-play only fill fields Sumer does not carry (play-level splits: quarter, score, down & distance,
throw depth, field position inside the 10, run direction, per-target lists).

Sumer tables are weekly aggregates, so the custom sample is applied by week. Weekly rates are combined with
weights taken from Sumer's own counts (dropbacks for coverage/pressure/blitz, plays for box share,
attempts/routes for player rates).

    python3 oneoff/buf_gb_sumer_wk14.py --sumer /path/to/sumer_wk14_package_dec09

The Sumer package is not committed (public repo); neither is the report built from it.
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import buf_gb_2026_wk14 as base  # noqa: E402
from wa import report  # noqa: E402

CS = base.CUSTOM_SAMPLE
star = base.star
LV_WK, KC_WK, DET_WK = 6, 12, 7


def site_weeks(team, loc):
    return [w for w, (_, l) in CS[team].items() if l == loc]


def opp(team, w):
    return CS[team][w][0]


# ---------- formatting ----------

def pct(v, n):
    if n is None or n == 0 or v is None or (isinstance(v, float) and np.isnan(v)):
        return "—"
    return f"{v:.1f}% (n={star(int(round(n)))})"


def num(v, n, d=2, sign=False):
    if n is None or n == 0 or v is None or (isinstance(v, float) and np.isnan(v)):
        return "—"
    s = f"{v:+.{d}f}" if sign else f"{v:.{d}f}"
    return f"{s.replace('-', '−')} (n={star(int(round(n)))})"


def resid(x):
    """Leftover share after the named buckets; Sumer's own rounding leaves ±0.1, which is zero."""
    return 0.0 if abs(x) < 0.5 else x


def wavg(v, w):
    v, w = pd.Series(v, dtype=float).reset_index(drop=True), pd.Series(w, dtype=float).reset_index(drop=True)
    m = v.notna() & w.notna() & (w > 0)
    return (v[m] * w[m]).sum() / w[m].sum() if w[m].sum() > 0 else np.nan, w[m].sum()


# ---------- Sumer ----------

class Sumer:
    def __init__(self, root):
        self.root = root
        self._c = {}

    def read(self, rel):
        if rel not in self._c:
            x = pd.read_csv(os.path.join(self.root, rel), low_memory=False)
            x = x[x.period == "week"].copy()
            x["week"] = x.week.astype(int)
            self._c[rel] = x
        return self._c[rel]

    def team(self, side, early=False):
        return self.read(f"1_teams/sumer_2026_{side}{'_early_downs' if early else ''}_wk1-13_season.csv")

    def page(self, name):
        return self.read(f"2_player_pages/sumer_2026_{name}_wk1-13_season.csv")

    def ref(self, name):
        return self.read(f"3_weekly_refinements/sumer_2026_{name}_wk1-13_season.csv")

    def dfn(self, name):
        return self.read(f"5_defense/sumer_2026_{name}_wk1-13_season.csv")

    def rows(self, df, team, weeks):
        return df[(df.team == team) & df.week.isin(list(weeks))]

    def opp_rows(self, df, team, weeks):
        """Rows for the opponent of `team` in each of `weeks` (opponent's players in that game)."""
        return pd.concat([df[(df.team == opp(team, w)) & (df.week == w)] for w in weeks])

    def dropbacks(self):
        q = self.page("quarterback")
        return q.groupby(["team", "week"]).DB.sum()

    def team_game(self, team, side, early=False):
        """One row per sample game for `team` on `side` ('defense'/'offense'), with Sumer dropbacks and run counts."""
        t = self.team(side, early)
        off = self.team("offense", early)
        rush = self.page("rushing")
        r6, r7, r8 = (self.ref(f"rushing_{k}") for k in ("6_or_fewer_defenders_in_box", "7_defenders_in_box",
                                                          "8plus_defenders_in_box"))
        rows = []
        for w, (o, loc) in CS[team].items():
            me = t[(t.team == team) & (t.week == w)]
            if not len(me):
                continue
            me = me.iloc[0].to_dict()
            ball = o if side == "defense" else team          # the offense on the field
            orow = off[(off.team == ball) & (off.week == w)]
            orow = orow.iloc[0] if len(orow) else None
            me.update(week=w, opp=o, site=loc,
                      db=None if orow is None else round(orow.Plays * orow["Pass %"] / 100),
                      runs=None if orow is None else round(orow.Plays * orow["Run %"] / 100),
                      **{f"pers{k}": (np.nan if orow is None else orow[f"{k} Pers %"]) for k in (11, 12, 13, 21)},
                      rall=rush[(rush.team == ball) & (rush.week == w)]["Rush Att"].sum(),
                      r6=r6[(r6.team == ball) & (r6.week == w)]["Rush Att"].sum(),
                      r7=r7[(r7.team == ball) & (r7.week == w)]["Rush Att"].sum(),
                      r8=r8[(r8.team == ball) & (r8.week == w)]["Rush Att"].sum())
            rows.append(me)
        return pd.DataFrame(rows)


# ---------- table builders ----------

COV_HDR = ["Game / split", "Dropbacks", "One-high", "Two-high", "Other/unknown", "Man", "Zone", "Other/unknown"]
COV_W = [0.22, 0.1, 0.12, 0.12, 0.11, 0.11, 0.11, 0.11]


def cov_row(lab, g, extra=()):
    n = g.db.sum()
    one, _ = wavg(g["1-High %"], g.db)
    two, _ = wavg(g["2-High %"], g.db)
    man, _ = wavg(g["Man %"], g.db)
    zone, _ = wavg(g["Zone %"], g.db)
    row = [lab, star(int(round(n))), pct(one, n), pct(two, n), pct(resid(100 - one - two), n),
           pct(man, n), pct(zone, n), pct(resid(100 - man - zone), n)]
    for col in extra:
        v, _ = wavg(g[col], g.db)
        row.append(pct(v, n))
    return row


def box_row(lab, g):
    hv, n = wavg(g["Heavy Box %"], g.Plays)
    lt, _ = wavg(g["Light Box %"], g.Plays)
    ra = g.rall.sum()
    unc = ra - g.r6.sum() - g.r7.sum() - g.r8.sum()
    return [lab, star(int(n)), pct(lt, n), pct(hv, n), star(int(ra)), pct(100 * g.r6.sum() / ra if ra else np.nan, ra),
            pct(100 * g.r7.sum() / ra if ra else np.nan, ra), pct(100 * g.r8.sum() / ra if ra else np.nan, ra),
            star(int(unc))]


BOX_HDR = ["Game / split", "Plays", "Light box (Sumer)", "Heavy box (Sumer)", "Runs", "Runs vs ≤6", "Runs vs 7",
           "Runs vs 8+", "Runs box n/a"]
BOX_W = [0.2, 0.07, 0.12, 0.12, 0.07, 0.11, 0.11, 0.11, 0.09]


def game_label(g):
    return f"wk{g.week} {'vs' if g.site == 'home' else 'at'} {g.opp}"


def player_sum(df, cols):
    return {c: df[c].sum() for c in cols}


def rush_line(lab, x):
    a = x["Rush Att"].sum()
    return [lab, star(int(a)), num(x["Rush Yds"].sum() / a if a else np.nan, a),
            pct(wavg(x["Rush Success %"], x["Rush Att"])[0], a), num(x["Total Rush EPA"].sum() / a if a else np.nan, a, 3, True)]


RUSH_HDR = ["Split", "Carries", "Yards per carry", "Success rate (Sumer)", "EPA per carry"]
RUSH_W = [0.28, 0.12, 0.2, 0.2, 0.2]


def recv_line(lab, x):
    r = x.Routes.sum()
    return [lab, star(int(r)), star(int(x.TGT.sum())), int(x.Rec.sum()), int(x["Rec Yds"].sum()), int(x["Rec TD"].sum()),
            num(x["Rec Yds"].sum() / r if r else np.nan, r)]


RECV_HDR = ["Split", "Routes", "Targets", "Catches", "Yards", "TD", "Yards per route"]
RECV_W = [0.28, 0.11, 0.11, 0.11, 0.11, 0.08, 0.2]


def align(x):
    r = x.Routes.sum()
    out = []
    for c in ("% Routes Inline", "% Routes Slot", "% Routes Outside", "% Routes Backfield"):
        v, _ = wavg(x[c], x.Routes)
        out.append(pct(v, r))
    return out


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sumer", required=True)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    S = Sumer(a.sumer)
    games, d, ids = base.load(a.refresh)
    V = {t: d[d.game_id.isin(ids[t].values())] for t in ids}
    BUF_O = V["BUF"][V["BUF"].posteam == "BUF"]
    BUF_D = V["BUF"][V["BUF"].defteam == "BUF"]
    GB_O = V["GB"][V["GB"].posteam == "GB"]
    GB_D = V["GB"][V["GB"].defteam == "GB"]
    cpath = os.path.join(HERE, "buf_gb_sumer_comments.json")
    COMMENTS = json.load(open(cpath)) if os.path.exists(cpath) else {}
    doc = report.Doc()
    say = lambda q: doc.p(COMMENTS[q]) if COMMENTS.get(q) else None  # noqa: E731
    readme = open(os.path.join(a.sumer, "README.md")).read().splitlines()
    stamp = next((l for l in readme if l.startswith("Sumer Last Updated")), "")

    gb_def, buf_def = S.team_game("GB", "defense"), S.team_game("BUF", "defense")
    gb_off, buf_off = S.team_game("GB", "offense"), S.team_game("BUF", "offense")

    doc.h1("BUF at GB · 2026 Week 14 — custom-sample splits (Sumer primary)")
    doc.p("Sources, in order of precedence: (1) Sumer team-week and player-week tables, data through Week 13 "
          f"({stamp.replace('Sumer Last Updated during this run: ', 'Sumer last updated ')}); (2) FTN charting and "
          "(3) nflverse play-by-play, used only for fields Sumer does not carry. Each table says which source it uses. "
          "Sumer is weekly totals, not play by play, so the custom sample is applied by week, and anything that "
          "needs a play-level split (quarter, score, down, field position, run direction, throw depth) comes from "
          "nflverse/FTN. Weekly Sumer rates are combined using Sumer's own counts as weights: dropbacks for "
          "coverage, pressure and blitz; plays for box share; carries or routes for player rates. n = the count "
          "behind each cell; * = under 20. Excluded everywhere: kneels, spikes, plays wiped out by penalty.")

    # ---------- sample ----------
    doc.h2("Custom sample — games used")
    rows = base.sample_list(games, ids)
    for r in rows:
        t, w = r[0], r[1]
        so = S.rows(S.team("offense"), t, [w])
        sd = S.rows(S.team("defense"), t, [w])
        r.append(f"{int(so.Plays.iat[0]) if len(so) else '—'} / {int(sd.Plays.iat[0]) if len(sd) else '—'}")
    doc.table(["Team", "Week", "Opp", "Site", "game_id", "Score (A–H)", "Opp QB (nflverse)", "Sumer plays O / D"],
              rows, widths=[0.06, 0.06, 0.07, 0.07, 0.19, 0.11, 0.28, 0.16])

    # ---------- Q1 ----------
    doc.h2("Q1. Packers defense by the offense's personnel")
    doc.p("Sumer does not split coverage, box or man/zone by the offense's personnel, and has no third-down or "
          "score filter, so those splits are skipped. What Sumer has: shell, man/zone and box for every Packers game "
          "in the sample, the same for early downs (1st and 2nd), and the personnel the Packers faced. Sumer puts "
          "every coverage snap in one-high or two-high; 'other/unknown' is what is left over (zero when Sumer "
          "classified everything).")
    doc.h3("All downs — coverage (Sumer, n = opponent dropbacks)")
    rows = [cov_row(game_label(g) + (" ← Detroit" if g.week == DET_WK else ""), gb_def[gb_def.week == g.week])
            for g in gb_def.itertuples()]
    rows.append(cov_row("Packers sample, all 8", gb_def))
    rows.append(cov_row("Packers sample without DET", gb_def[gb_def.week != DET_WK]))
    doc.table(COV_HDR, rows, widths=COV_W)
    doc.h3("All downs — box (Sumer)")
    doc.p("'Light box' and 'heavy box' are Sumer's labels, as a share of all plays; Sumer does not publish the "
          "cutoffs. The runs-by-box columns use Sumer's 6-or-fewer / 7 / 8+ defenders-in-box filters, so 'runs vs 8+' "
          "is the stacked-box definition you gave (runs only — Sumer has no 8+ filter for passes).")
    rows = [box_row(game_label(g), gb_def[gb_def.week == g.week]) for g in gb_def.itertuples()]
    rows.append(box_row("Packers sample, all 8", gb_def))
    rows.append(box_row("Packers sample without DET", gb_def[gb_def.week != DET_WK]))
    doc.table(BOX_HDR, rows, widths=BOX_W)
    doc.h3("Early downs (1st & 2nd) — coverage and heavy box (Sumer early-downs table)")
    ed = S.team_game("GB", "defense", early=True)
    rows = [cov_row(game_label(g), ed[ed.week == g.week]) for g in ed.itertuples()]
    rows.append(cov_row("Packers sample, all 8", ed))
    rows.append(cov_row("week 7 at DET", ed[ed.week == DET_WK]))
    doc.table(COV_HDR, rows, widths=COV_W)
    hv, n = wavg(ed["Heavy Box %"], ed.Plays)
    hvd, nd = wavg(ed[ed.week == DET_WK]["Heavy Box %"], ed[ed.week == DET_WK].Plays)
    doc.p(f"Early-down heavy box (Sumer): sample {pct(hv, n)}; week 7 at DET {pct(hvd, nd)}.")
    doc.h3("Personnel the Packers faced (Sumer, opponent offense, n = plays)")
    rows = []
    for lab, g in [(game_label(g), gb_def[gb_def.week == g.week]) for g in gb_def.itertuples()] + \
                  [("Packers sample, all 8", gb_def), ("without DET", gb_def[gb_def.week != DET_WK])]:
        vals = [wavg(g[f"pers{k}"], g.Plays)[0] for k in (11, 12, 13, 21)]
        n = g.Plays.sum()
        rows.append([lab, star(int(n))] + [pct(v, n) for v in vals] + [pct(resid(100 - sum(vals)), n)])
    doc.table(["Game / split", "Plays", "11", "12", "13", "21", "Other"], rows,
              widths=[0.24, 0.1, 0.13, 0.13, 0.13, 0.13, 0.14])
    doc.h3("Opponent runs against the Packers by personnel (Sumer rushing filters)")
    rows = []
    for k in (11, 12, 13, 21, 22):
        x = S.opp_rows(S.ref(f"rushing_{k}_personnel_offense"), "GB", CS["GB"])
        rows.append(rush_line(f"{k} personnel", x))
    doc.table(RUSH_HDR, rows, widths=RUSH_W)
    say("Q1")

    # ---------- Q2 ----------
    doc.h2("Q2. Bills offense on the road (weeks 1, 5, 6)")
    road = site_weeks("BUF", "road")
    doc.p("Sumer gives personnel mix, run/pass and play-action by game but not crossed with each other, so the "
          "'by personnel' run/pass and play-action split is skipped; the game totals and the Bills' carries by "
          "personnel are shown.")
    rows = []
    for g in buf_off[buf_off.week.isin(road)].itertuples():
        x = buf_off[buf_off.week == g.week]
        rows.append([game_label(g), star(int(g.Plays)), pct(x["Run %"].iat[0], g.Plays),
                     pct(x["PA %"].iat[0], x.db.iat[0])] +
                    [pct(x[f"pers{k}"].iat[0], g.Plays) for k in (11, 12, 13)])
    x = buf_off[buf_off.week.isin(road)]
    rows.append(["Bills road, 3 games", star(int(x.Plays.sum())), pct(wavg(x["Run %"], x.Plays)[0], x.Plays.sum()),
                 pct(wavg(x["PA %"], x.db)[0], x.db.sum())] +
                [pct(wavg(x[f"pers{k}"], x.Plays)[0], x.Plays.sum()) for k in (11, 12, 13)])
    doc.table(["Game", "Plays", "Run share", "Play-action (of dropbacks)", "11", "12", "13"], rows,
              widths=[0.18, 0.09, 0.14, 0.17, 0.14, 0.14, 0.14])
    doc.h3("Bills carries by personnel, road (Sumer)")
    rows = [rush_line(f"{k} personnel", S.rows(S.ref(f"rushing_{k}_personnel_offense"), "BUF", road))
            for k in (11, 12, 13, 21, 22)]
    doc.table(RUSH_HDR, rows, widths=RUSH_W)
    doc.h3("Allen on the road by coverage (Sumer)")
    doc.p("Sumer does not publish per-dropback yards or EPA. Shown as Sumer defines them: yards per attempt, and "
          "EPA per pass play (dropbacks minus scrambles). Dropbacks Sumer did not put in one-high or two-high are "
          "the 'other/unknown' line.")
    rows = []
    tot = S.rows(S.page("quarterback"), "BUF", road)
    tot = tot[tot.player == "Josh Allen"]
    for lab, x in (("one-high", S.rows(S.ref("quarterback_single_high"), "BUF", road)),
                   ("two-high", S.rows(S.ref("quarterback_two_high"), "BUF", road)), ("all coverages", None)):
        x = tot if x is None else x[x.player == "Josh Allen"]
        pp = (x.DB - x.Scrambles.fillna(0)).sum()
        rows.append([lab, star(int(x.DB.sum())), num(x["Pass Yds"].sum() / x.Att.sum() if x.Att.sum() else np.nan, x.Att.sum()),
                     num(x["Pass EPA"].sum() / pp if pp else np.nan, pp, 3, True)])
    known = sum(int(r[1].rstrip("*")) for r in rows[:2])
    rows.insert(2, ["other/unknown", star(int(tot.DB.sum()) - known), "—", "—"])
    doc.table(["Coverage", "Dropbacks", "Yards per attempt", "EPA per pass play"], rows, widths=[0.25, 0.2, 0.27, 0.28])
    doc.h3("Cook on the road by box (Sumer)")
    rows = []
    allc = S.rows(S.page("rushing"), "BUF", road)
    allc = allc[allc.player == "James Cook"]
    used = 0
    for lab, k in (("6 or fewer", "6_or_fewer_defenders_in_box"), ("7", "7_defenders_in_box"),
                   ("8+ (stacked)", "8plus_defenders_in_box")):
        x = S.rows(S.ref(f"rushing_{k}"), "BUF", road)
        x = x[x.player == "James Cook"]
        used += x["Rush Att"].sum()
        rows.append(rush_line(lab, x))
    rows.append(["box not classified", star(int(allc["Rush Att"].sum() - used)), "—", "—", "—"])
    rows.append(rush_line("all carries", allc))
    doc.table(RUSH_HDR, rows, widths=RUSH_W)
    say("Q2")

    # ---------- Q3 ----------
    doc.h2("Q3. Kincaid by personnel (Bills sample, Sumer)")
    rows = []
    for k in (11, 12, 13, 21, 22):
        x = S.rows(S.ref(f"receiving_{k}_personnel_offense"), "BUF", CS["BUF"])
        x = x[x.player == "Dalton Kincaid"]
        rows.append(recv_line(f"{k} personnel", x)[:3] + align(x) + [num(x["Rec Yds"].sum() / x.Routes.sum() if x.Routes.sum() else np.nan, x.Routes.sum())])
    allk = S.rows(S.page("receiving"), "BUF", CS["BUF"])
    allk = allk[allk.player == "Dalton Kincaid"]
    rows.append(recv_line("all", allk)[:3] + align(allk) + [num(allk["Rec Yds"].sum() / allk.Routes.sum(), allk.Routes.sum())])
    doc.table(["Personnel", "Routes", "Targets", "Inline", "Slot", "Wide", "Backfield", "Yards per route"], rows,
              widths=[0.14, 0.08, 0.09, 0.14, 0.14, 0.14, 0.13, 0.14])
    doc.p(f"Kincaid played {allk.GP.sum()} of the 7 sample games in Sumer's tables (weeks "
          f"{', '.join(str(w) for w in sorted(allk.week))}).")
    rows = []
    for lab, k in (("one-high", "single_high"), ("two-high", "two_high")):
        x = S.rows(S.ref(f"receiving_{k}"), "BUF", CS["BUF"])
        rows.append(recv_line(lab, x[x.player == "Dalton Kincaid"]))
    rows.append(recv_line("all", allk))
    doc.table(RECV_HDR, rows, widths=RECV_W)
    say("Q3")

    # ---------- Q4 ----------
    doc.h2("Q4. Bills defense against tight ends (Sumer)")
    doc.p("Sumer does not split the Bills' coverage or blitz by the offense's personnel, and has no 'top tight end "
          "on a route' filter, so both of those splits are skipped. Shell, man/zone and blitz rate by game:")
    rows = [cov_row(game_label(g) + (" ← LV" if g.week == LV_WK else " ← KC" if g.week == KC_WK else ""),
                    buf_def[buf_def.week == g.week], extra=["Blitz %"]) for g in buf_def.itertuples()]
    rows.append(cov_row("Bills sample, all 7", buf_def, extra=["Blitz %"]))
    rows.append(cov_row("without LV and KC", buf_def[~buf_def.week.isin([LV_WK, KC_WK])], extra=["Blitz %"]))
    doc.table(COV_HDR + ["Blitz"], rows, widths=[0.2, 0.09, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.11])
    doc.h3("Opposing tight ends against the Bills (Sumer tight-end page)")
    te = S.opp_rows(S.page("tight_end"), "BUF", CS["BUF"])
    rows = []
    for w in CS["BUF"]:
        x = te[te.week == w].sort_values("Routes", ascending=False)
        for _, r in x.iterrows():
            rows.append([f"wk{w} {opp('BUF', w)}", r.player, star(int(r.Routes)), int(r.TGT), int(r.Rec),
                         int(r["Rec Yds"]), int(r["Rec TD"])])
    doc.table(["Game", "Tight end", "Routes", "Targets", "Catches", "Yards", "TD"], rows,
              widths=[0.12, 0.28, 0.12, 0.12, 0.12, 0.12, 0.12])
    doc.p("Totals: " + ", ".join(f"{lab} {recv_line('', x)[1]} routes, {int(x.TGT.sum())} targets, "
                                 f"{int(x['Rec Yds'].sum())} yards, {num(x['Rec Yds'].sum() / x.Routes.sum(), x.Routes.sum())} per route"
                                 for lab, x in (("all 7 games", te), ("LV", te[te.week == LV_WK]), ("KC", te[te.week == KC_WK]))) + ".")
    keys = set(S.page("tight_end").player_key.dropna())
    rows = []
    for lab, k in (("vs man", "receiving_vs_man_coverage"), ("vs zone", "receiving_vs_zone_coverage"),
                   ("vs blitz", "receiving_blitz")):
        x = S.opp_rows(S.ref(k), "BUF", CS["BUF"])
        rows.append(recv_line(lab, x[x.player_key.isin(keys)]))
    doc.table(RECV_HDR, rows, widths=RECV_W)
    say("Q4")

    # ---------- Q5 ----------
    doc.h2("Q5. Packers coverage as the game goes on")
    doc.p("Sumer has no quarter or score filter for team defense, and nothing else in the data has coverage shell, "
          "so one-deep/two-deep by quarter and score is skipped. Box share by quarter and score is filled from FTN "
          "(play-level). FTN's box count runs far lighter than Sumer's: FTN has the Packers in an 8+ box on "
          f"{100 * GB_D[GB_D.box != 'unknown'].stacked.mean():.1f}% of charted snaps, while Sumer has "
          f"{100 * gb_def.r8.sum() / gb_def.rall.sum():.1f}% of opponent runs against 8+. Read the FTN table only "
          "within itself — the pattern across quarters and score — not against Sumer's level.")
    G = GB_D.assign(def_state=(-GB_D.score_differential).map(base.score_state))
    rows = []
    for q in (1, 2, 3, 4, 5):
        x = G[G.qtr == q]
        if len(x):
            ch = x[x.box != "unknown"]
            rows.append(["OT" if q == 5 else f"Q{q}", star(len(x)), base.share(int(ch.stacked.sum()), len(ch))])
    for st in ("leading", "tied", "trailing 1–8", "trailing 9+"):
        x = G[G.def_state == st]
        ch = x[x.box != "unknown"]
        rows.append([f"Packers {st}", star(len(x)), base.share(int(ch.stacked.sum()), len(ch))])
    doc.table(["Split (FTN)", "Snaps", "Stacked box (8+), share of charted snaps"], rows, widths=[0.3, 0.2, 0.5])
    say("Q5")

    # ---------- Q6 ----------
    doc.h2("Q6. Bills pass rush, road vs home (Sumer)")
    doc.p("Sumer does not split pressure by number of rushers except blitz/no-blitz (no-blitz covers both three- and "
          "four-man rushes), so 'pressure rate when rushing exactly four' is skipped. Shown: overall pressure rate, "
          "how often they rushed four, the opponent quarterbacks' pressure rate when the Bills did not blitz, and "
          "time to pressure (weighted by pressures).")
    nb = S.opp_rows(S.ref("quarterback_no_blitz"), "BUF", CS["BUF"])
    rows = []
    for loc in ("road", "home"):
        g = buf_def[buf_def.site == loc]
        pr, n = wavg(g["Pressure %"], g.db)
        pressures = g["Pressure %"] * g.db / 100
        x = nb[nb.week.isin(g.week)]
        rows.append([f"{loc} ({', '.join(str(w) for w in g.week)})", star(int(n)), pct(pr, n),
                     pct(wavg(g["Rush-4 %"], g.db)[0], n), pct(wavg(g["Blitz %"], g.db)[0], n),
                     pct(100 * x["Pressured DB"].sum() / x.DB.sum(), x.DB.sum()),
                     num(wavg(g.TTP, pressures)[0], pressures.sum(), 2)])
    doc.table(["Site", "Opp dropbacks", "Pressure rate", "Rushed four", "Blitz", "Pressure rate, no blitz",
               "Time to pressure (s)"], rows, widths=[0.18, 0.1, 0.14, 0.13, 0.13, 0.16, 0.16])
    doc.h3("Pressures by defender (Sumer pass-rush page)")
    edge_k = set(S.page("edge_rusher").player_key)
    int_k = set(S.page("defensive_interior").player_key) - edge_k
    pr = S.rows(S.dfn("pass_rush"), "BUF", CS["BUF"]).copy()
    pr["grp"] = np.where(pr.player_key.isin(edge_k), "edge", np.where(pr.player_key.isin(int_k), "interior", "off-ball/DB"))
    pr["site"] = pr.week.map(lambda w: CS["BUF"][w][1])
    rows = []
    for (pl, grp), x in sorted(pr.groupby(["player", "grp"]), key=lambda kv: -kv[1].Pressures.sum()):
        if x.Pressures.sum() == 0:
            continue
        cells = [pl, grp]
        for loc in ("road", "home"):
            y = x[x.site == loc]
            cells += [star(int(y.Snaps.sum())), int(y.Pressures.sum())]
        cells.append(pct(100 * x.Pressures.sum() / x.Snaps.sum(), x.Snaps.sum()))
        rows.append(cells)
    doc.table(["Defender", "Group", "Road rush snaps", "Road pressures", "Home rush snaps", "Home pressures",
               "Pressure rate, all"], rows, widths=[0.22, 0.12, 0.13, 0.12, 0.13, 0.12, 0.16])
    rows = []
    for grp in ("edge", "interior", "off-ball/DB"):
        x = pr[pr.grp == grp]
        cells = [grp]
        for loc in ("road", "home"):
            y = x[x.site == loc]
            cells += [star(int(y.Snaps.sum())), int(y.Pressures.sum()),
                      pct(100 * y.Pressures.sum() / y.Snaps.sum() if y.Snaps.sum() else np.nan, y.Snaps.sum())]
        rows.append(cells)
    doc.table(["Group", "Road rush snaps", "Road pressures", "Road rate", "Home rush snaps", "Home pressures",
               "Home rate"], rows, widths=[0.16, 0.14, 0.13, 0.14, 0.14, 0.13, 0.16])
    doc.p("Rousseau and Landon Jackson are inactive tonight; their rows show what leaves the lineup.")
    say("Q6")

    # ---------- Q7 ----------
    doc.h2("Q7. Packers pass protection at home (weeks 3, 6, 8, 10; Sumer)")
    home = site_weeks("GB", "home")
    doc.p("Sumer charges each pressure to the blocker who allowed it; there is no defender-vs-blocker matchup "
          "field, so that part is skipped. 'Edge' = pressures allowed by the tackles; 'interior' = guards and "
          "center; tight ends and backs are listed separately. A pressure can be charged to more than one blocker.")
    ol = S.rows(S.page("offensive_line"), "GB", home).copy()
    spots = ["LT Snaps", "LG Snaps", "C Snaps", "RG Snaps", "RT Snaps"]
    ol["spot"] = ol[spots].idxmax(axis=1).str.replace(" Snaps", "")
    ol["grp"] = np.where(ol.spot.isin(["LT", "RT"]), "edge (tackles)", "interior (G/C)")
    rows = []
    for (pl, grp), x in sorted(ol.groupby(["player", "grp"]), key=lambda kv: -kv[1]["PB Snaps"].sum()):
        n = x["PB Snaps"].sum()
        rows.append([pl, "/".join(sorted(set(x.spot))), star(int(n)), int(x.Pressure.sum()), int(x.Sack.sum()),
                     pct(100 * x.Pressure.sum() / n if n else np.nan, n)])
    bl = S.rows(S.page("blocking"), "GB", home)
    bl = bl[~bl.player_key.isin(set(ol.player_key)) & (bl.Pressures > 0)]
    for pl, x in bl.groupby("player"):
        n = x["PB Snaps"].sum()
        rows.append([pl, "TE/RB", star(int(n)), int(x.Pressures.sum()), int(x.Sack.sum()),
                     pct(100 * x.Pressures.sum() / n if n else np.nan, n)])
    doc.table(["Blocker", "Spot", "Pass-block snaps", "Pressures allowed", "Sacks allowed", "Rate"], rows,
              widths=[0.24, 0.12, 0.16, 0.16, 0.14, 0.18])
    tot = [["edge (tackles)", int(ol[ol.grp == "edge (tackles)"].Pressure.sum())],
           ["interior (G/C)", int(ol[ol.grp == "interior (G/C)"].Pressure.sum())], ["TE/RB", int(bl.Pressures.sum())]]
    hg = gb_off[gb_off.week.isin(home)]
    pdb = (hg["Pressure %"] * hg.db / 100).sum()
    doc.p("Pressures charged: " + ", ".join(f"{a} {b}" for a, b in tot) +
          f". Team: pressured on {pct(100 * pdb / hg.db.sum(), hg.db.sum())} of home dropbacks "
          f"({pdb:.0f} pressured dropbacks).")
    q = S.rows(S.page("quarterback"), "GB", home)
    q = q[q.player == "Jordan Love"]
    rows = []
    for _, r in q.sort_values("week").iterrows():
        rows.append([f"wk{r.week} vs {opp('GB', r.week)}", star(int(r.DB)), f"{r.TTT:.2f}", pct(r["Pressured %"], r.DB),
                     f"{r.TTP:.2f}"])
    rows.append(["home, 4 games", star(int(q.DB.sum())), num(wavg(q.TTT, q.DB)[0], q.DB.sum()),
                 pct(wavg(q["Pressured %"], q.DB)[0], q.DB.sum()), num(wavg(q.TTP, q["Pressured DB"])[0], q["Pressured DB"].sum())])
    doc.table(["Love", "Dropbacks", "Time to throw (s)", "Pressured", "Time to pressure (s)"], rows,
              widths=[0.24, 0.16, 0.2, 0.2, 0.2])
    say("Q7")

    # ---------- Q8 ----------
    doc.h2("Q8. Watson and Golden")
    home_ids = {ids["GB"][w] for w in home}
    doc.p("Throw depth by bucket is not in Sumer at receiver level, so the depth table is filled from nflverse air "
          "yards (targets only). Coverage and play-action splits are Sumer. Not-play-action = Sumer total minus "
          "Sumer play-action.")
    for full, short in (("Christian Watson", "C.Watson"), ("Matthew Golden", "M.Golden")):
        doc.h3(full)
        x = GB_O[GB_O.receiver_player_name == short].copy()
        x["site"] = np.where(x.game_id.isin(home_ids), "home", "road")
        x["depth"] = x.air_yards.map(lambda v: "unknown" if pd.isna(v) else "behind LOS" if v < 0 else
                                     "0–9" if v < 10 else "10–19" if v < 20 else "20+")
        rows = []
        for site in ("home", "road"):
            for dpt in ("behind LOS", "0–9", "10–19", "20+", "unknown"):
                y = x[(x.site == site) & (x.depth == dpt)]
                if dpt == "unknown" and not len(y):
                    continue
                rows.append([site, dpt, star(len(y)), int(y.complete_pass.sum()),
                             int(y.yards_gained[y.complete_pass == 1].sum()), int(y.pass_touchdown.sum())])
        doc.table(["Site", "Depth (nflverse)", "Targets", "Catches", "Yards", "TD"], rows,
                  widths=[0.12, 0.24, 0.16, 0.16, 0.16, 0.16])
        rows = []
        tot_all = S.rows(S.page("receiving"), "GB", CS["GB"])
        tot_all = tot_all[tot_all.player == full]
        pa_all = S.rows(S.ref("receiving_play_action"), "GB", CS["GB"])
        pa_all = pa_all[pa_all.player == full]
        for site in ("home", "road"):
            wk = site_weeks("GB", site)
            for lab, k in (("one-high", "receiving_single_high"), ("two-high", "receiving_two_high")):
                y = S.rows(S.ref(k), "GB", wk)
                rows.append([site] + recv_line(lab, y[y.player == full]))
            pa, tt = pa_all[pa_all.week.isin(wk)], tot_all[tot_all.week.isin(wk)]
            rows.append([site] + recv_line("play-action", pa))
            npa = {c: tt[c].sum() - pa[c].sum() for c in ("Routes", "TGT", "Rec", "Rec Yds", "Rec TD")}
            rows.append([site, "not play-action", star(int(npa["Routes"])), star(int(npa["TGT"])), int(npa["Rec"]),
                         int(npa["Rec Yds"]), int(npa["Rec TD"]),
                         num(npa["Rec Yds"] / npa["Routes"] if npa["Routes"] else np.nan, npa["Routes"])])
            rows.append([site] + recv_line("all", tt))
        doc.table(["Site"] + RECV_HDR, rows, widths=[0.09, 0.2, 0.1, 0.1, 0.1, 0.1, 0.08, 0.23])
    say("Q8")

    # ---------- Q9 ----------
    doc.h2("Q9. How the Packers defend tight ends")
    doc.p("No source has the defender in coverage on a given route or the route type, so those parts and the "
          "summary by defender position are skipped. Sumer: every opposing tight end's routes and production "
          "against the Packers. nflverse: the list of targets with result (fills the per-target detail Sumer does "
          "not have).")
    te = S.opp_rows(S.page("tight_end"), "GB", CS["GB"])
    rows = []
    for w in CS["GB"]:
        x = te[te.week == w].sort_values("Routes", ascending=False)
        for i, r in x.iterrows():
            rows.append([f"wk{w} {opp('GB', w)}", r.player, star(int(r.Routes)), int(r.TGT), int(r.Rec),
                         int(r["Rec Yds"]), int(r["Rec TD"]), f"{r['% Routes Inline']:.0f}/{r['% Routes Slot']:.0f}/{r['% Routes Outside']:.0f}"])
    doc.table(["Game", "Tight end", "Routes", "Targets", "Catches", "Yards", "TD", "% inline/slot/wide"], rows,
              widths=[0.11, 0.24, 0.1, 0.1, 0.1, 0.1, 0.07, 0.18])
    doc.p(f"Sumer totals: {recv_line('', te)[1]} routes, {int(te.TGT.sum())} targets, {int(te.Rec.sum())} catches, "
          f"{int(te['Rec Yds'].sum())} yards, {int(te['Rec TD'].sum())} TD, "
          f"{num(te['Rec Yds'].sum() / te.Routes.sum(), te.Routes.sum())} yards per route.")
    t = GB_D[GB_D.rec_pos == "TE"].sort_values(["week", "play_id"])
    rows = []
    for _, r in t.iterrows():
        res = "INT" if r.interception == 1 else ("complete" if r.complete_pass == 1 else "incomplete")
        rows.append([r.week, r.posteam, r.receiver_player_name,
                     f"{int(r.down)}&{int(r.ydstogo)}" if pd.notna(r.down) else "",
                     "" if pd.isna(r.air_yards) else f"{r.air_yards:.0f}", res,
                     int(r.yards_gained) if r.complete_pass == 1 else 0, "TD" if r.pass_touchdown == 1 else ""])
    doc.table(["Wk", "Opp", "Tight end (nflverse)", "Down", "Air yds", "Result", "Yards", "TD"], rows,
              widths=[0.06, 0.08, 0.24, 0.1, 0.1, 0.16, 0.12, 0.1])
    say("Q9")

    # ---------- Q10 ----------
    doc.h2("Q10. Packers run game at home (weeks 3, 6, 8, 10; Sumer)")
    doc.p("Sumer gives the share of runs by concept for each game and zone/gap carries by back, but not yards or "
          "success by concept, so concept results are skipped. Concept mix (n = team runs):")
    hg = gb_off[gb_off.week.isin(home)]
    rows = []
    for lab, g in [(game_label(r), hg[hg.week == r.week]) for r in hg.itertuples()] + [("home, 4 games", hg)]:
        n = g.runs.sum()
        vals = [wavg(g[c], g.runs)[0] for c in ("Counter %", "OZ %", "IZ %", "Power %")]
        rows.append([lab, star(int(round(n)))] + [pct(v, n) for v in vals] + [pct(100 - sum(vals), n)])
    doc.table(["Game", "Runs", "Counter", "Outside zone", "Inside zone", "Power", "Other"], rows,
              widths=[0.18, 0.08, 0.14, 0.15, 0.15, 0.14, 0.16])
    rb = S.rows(S.page("running_back"), "GB", home)
    rows = []
    for pl, x in sorted(rb.groupby("player"), key=lambda kv: -kv[1]["Rush Att"].sum()):
        a = x["Rush Att"].sum()
        if not a:
            continue
        rows.append([pl, star(int(a)), int(x["Zone Att"].sum()), int(x["Gap Att"].sum()),
                     num(x["Rush Yds"].sum() / a, a), pct(wavg(x["Rush Success %"], x["Rush Att"])[0], a)])
    doc.table(["Back", "Carries", "Zone carries", "Gap carries", "Yards per carry", "Success rate"], rows,
              widths=[0.24, 0.12, 0.14, 0.14, 0.18, 0.18])
    rows = []
    for lab, k in (("7", "7_defenders_in_box"), ("8+ (stacked)", "8plus_defenders_in_box"),
                   ("6 or fewer", "6_or_fewer_defenders_in_box")):
        x = S.rows(S.ref(f"rushing_{k}"), "GB", home)
        x = x[x.player.isin(rb.player)]
        for pl, y in x.groupby("player"):
            rows.append(rush_line(f"{pl} · box {lab}", y))
    doc.table(RUSH_HDR, rows, widths=RUSH_W)
    say("Q10")

    # ---------- Q11 ----------
    doc.h2("Q11. Bills run defense by run type")
    doc.p("Sumer has no run-concept split for defenses, and nothing else has run concept, so counter vs outside vs "
          "inside by concept is skipped. Filled from nflverse: inside (middle or guard gap) vs outside (tackle or "
          "end gap) from the play-by-play run gap, designed runs only. Tackle leaders overall are Sumer.")
    r = BUF_D[BUF_D.designed_run]
    rows = []
    for lane in ("inside", "outside", "unknown"):
        x = r[r.run_lane == lane]
        rows.append([lane, star(len(x)), f"{x.yards_gained.mean():.2f}" if len(x) else "—",
                     f"{100 * (x.epa > 0).mean():.1f}%" if len(x) else "—"])
    doc.table(["Run direction (nflverse)", "Carries", "Yards per carry allowed", "Success rate allowed"], rows,
              widths=[0.28, 0.18, 0.28, 0.26])
    for lane in ("inside", "outside"):
        tk = base.tackles(r[r.run_lane == lane], "BUF").head(5)
        doc.p(f"Top tacklers, {lane} runs (nflverse tackle credits): " + ", ".join(f"{n} {c}" for n, c in tk.items()))
    rd = S.rows(S.dfn("run_defense"), "BUF", CS["BUF"])
    g = rd.groupby("player").agg(snaps=("Run Snaps", "sum"), tk=("Tackles", "sum"), stops=("Run Stops", "sum"),
                                  stuffs=("Stuffed Runs", "sum")).sort_values("tk", ascending=False).head(10)
    doc.table(["Bills defender (Sumer run defense)", "Run snaps", "Run tackles", "Run stops", "Stuffs"],
              [[i, star(int(x.snaps)), int(x.tk), int(x.stops), int(x.stuffs)] for i, x in g.iterrows()],
              widths=[0.36, 0.16, 0.16, 0.16, 0.16])
    say("Q11")

    # ---------- Q12 ----------
    doc.h2("Q12. Game flow by score")
    doc.p("Sumer's early-down table has run/pass share by game but no score split; the Sumer line is shown for all "
          "scores, then the score split, plays per drive and seconds per play are filled from nflverse.")
    rows = []
    for team in ("BUF", "GB"):
        e = S.team_game(team, "offense", early=True)
        n = e.Plays.sum()
        rows.append([team, star(int(n)), pct(wavg(e["Run %"], e.Plays)[0], n), pct(wavg(e["Pass %"], e.Plays)[0], n)])
    doc.table(["Offense", "Early-down plays (Sumer)", "Run share", "Pass share"], rows, widths=[0.2, 0.26, 0.27, 0.27])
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
            rows.append([st, base.share(int(e.designed_run.sum()), len(e)), base.share(int(e.dropback.sum()), len(e)),
                         f"{dd.plays.mean():.2f} (drives={star(len(dd))})" if len(dd) else "—",
                         base.avg(O[O.off_state == st].secs, 1)])
        doc.h3(f"{team} offense (nflverse)")
        doc.table(["Score", "Early-down run share", "Early-down pass share", "Plays per drive", "Seconds per play"],
                  rows, widths=[0.16, 0.21, 0.21, 0.21, 0.21])
    say("Q12")

    # ---------- Q13 ----------
    doc.h2("Q13. Inside the 10-yard line")
    doc.p("Sumer's field-position filter is the red zone (inside the 20), not inside the 10, and personnel isn't "
          "crossed with it, so inside-10 personnel and personnel faced on touchdowns are skipped. Inside-10 run/pass "
          "and carries/targets are nflverse.")
    for team, O in (("BUF", BUF_O), ("GB", GB_O)):
        x = O[O.yardline_100 <= 10]
        doc.h3(f"{team} offense inside the 10 (nflverse)")
        doc.table(["Plays", "Run share", "Pass share"],
                  [[star(len(x)), base.share(int(x.designed_run.sum()), len(x)), base.share(int(x.dropback.sum()), len(x))]],
                  widths=[0.3, 0.35, 0.35])
        car = x[x.rush == 1].rusher_player_name.value_counts()
        tg = x[x.receiver_player_name.notna()].receiver_player_name.value_counts()
        doc.p("Carries (incl. QB runs): " + ", ".join(f"{n} {c}" for n, c in car.items()) + ". Targets: " +
              ", ".join(f"{n} {c}" for n, c in tg.items()) + ".")
    for team, D in (("BUF", BUF_D), ("GB", GB_D)):
        x = D[(D.yardline_100 <= 10) & (D.touchdown == 1) & (D.td_team == D.posteam)]
        doc.p(f"{team} defense: {len(x)} offensive touchdowns allowed inside the 10 "
              f"({int(x.designed_run.sum())} run, {int(x.dropback.sum())} pass); personnel faced not available.")
    say("Q13")

    # ---------- Q14 ----------
    doc.h2("Q14. Who makes the tackles")
    doc.p("Packers run tackles by the offense's personnel are Sumer (12, 13 and 21 filters; '11/other' = all runs "
          "minus those three). Sumer has no gap/zone split for defenders; inside vs outside is filled from nflverse "
          "run gap and nflverse tackle credits.")
    base_rd = S.rows(S.dfn("run_defense"), "GB", CS["GB"]).groupby("player").Tackles.sum()
    per = {k: S.rows(S.ref(f"run_defense_{k}_personnel_offense"), "GB", CS["GB"]).groupby("player").Tackles.sum()
           for k in (12, 13, 21)}
    r = GB_D[GB_D.designed_run]
    t_in, t_out = base.tackles(r[r.run_lane == "inside"], "GB"), base.tackles(r[r.run_lane == "outside"], "GB")
    rows = []
    for pl, tot in base_rd.sort_values(ascending=False).head(12).items():
        p12, p13, p21 = (int(per[k].get(pl, 0)) for k in (12, 13, 21))
        ab = pl[0] + "." + pl.split(" ", 1)[1]
        rows.append([pl, star(int(tot)), int(tot) - p12 - p13 - p21, p12, p13, p21,
                     int(t_in.get(ab, 0)), int(t_out.get(ab, 0))])
    doc.table(["Packers defender", "Run tackles (Sumer)", "11/other", "12", "13", "21", "Inside (nflverse)",
               "Outside (nflverse)"], rows, widths=[0.22, 0.12, 0.1, 0.08, 0.08, 0.08, 0.16, 0.16])
    doc.p("Bills tackles against three-receiver passing plays by catch location: skipped. Sumer has no tackle "
          "split by personnel on passes or by where the catch was made.")
    say("Q14")

    # ---------- missing ----------
    doc.h2("Fields that were missing")
    doc.bullets([
        "Coverage shell, man/zone and box crossed with the offense's personnel (Q1, Q4) — Sumer reports them per game, "
        "not by personnel; no other source has coverage.",
        "Third-down and score-within-8 filters on Packers coverage (Q1); coverage by quarter and score (Q5) — Sumer "
        "has no down/score/quarter filter for team defense. Box by quarter/score is FTN.",
        "Run/pass and play-action by personnel (Q2) — not crossed in Sumer.",
        "Per-dropback yards and EPA for Allen (Q2) — Sumer publishes yards per attempt and EPA per pass play.",
        "Bills coverage on snaps when the top tight end runs a route (Q4) — no such filter anywhere.",
        "Pressure rate on exactly four rushers (Q6) — Sumer splits by blitz/no blitz and 5 / 6+ rushers only.",
        "Pass-protection matchup by defender (Q7) — Sumer charges pressures to blockers only.",
        "Throw-depth buckets at receiver level (Q8) — filled from nflverse air yards.",
        "Defender in coverage, route type, and the position summary for tight-end routes (Q9) — not in any source.",
        "Yards/success by run concept (Q10, Q11) and gap vs zone for defenders (Q14) — Sumer has concept mix and "
        "back-level zone/gap carries only.",
        "Inside-the-10 personnel and personnel on touchdowns allowed (Q13) — Sumer's filter is inside the 20.",
        "Bills tackles vs three-receiver passes by catch location (Q14) — not in any source.",
        "Source conflict: FTN's 8+ box rate is far below Sumer's; Sumer is used wherever it has box data.",
    ])

    out = os.path.join(os.path.dirname(HERE), "reports", "oneoff")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "BUF_GB_2026_wk14_sumer.md"), "w") as f:
        f.write(report.to_markdown(doc.blocks))
    report.to_pdf(doc.blocks, os.path.join(out, "BUF_GB_2026_wk14_sumer.pdf"), "BUF at GB splits (Sumer)")
    print(report.to_markdown(doc.blocks))


if __name__ == "__main__":
    main()
