"""Assemble the report as blocks, then render to Markdown files and one PDF."""
import os

import numpy as np
import pandas as pd

from . import traits as TR
from .analysis import fmt_line

MINUS = "−"


# ---------- formatting ----------

def sg(x, d=2):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    if abs(x) < 0.5 * 10 ** -d:
        x = 0.0
    s = f"{x:+.{d}f}"
    return s.replace("-", MINUS)


def pct(x):
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.1f}%"


def wlp(w, l, p=0):
    return f"{w}–{l}" + (f"–{p}" if p else "")


def half(h, p=None, short=False):
    w, l, pu = h
    if w + l == 0:
        return "—"
    return f"{wlp(w, l, pu)} {100 * w / (w + l):.{0 if short else 1}f}%"


def verdict(s):
    return "survives" if s["survives"] else "noise"


def team_spot(r):
    if r.site == "home":
        return f"H vs {r.opp}"
    if r.site == "road":
        return f"A at {r.opp}"
    return f"N vs {r.opp}"


def result_word(m):
    if pd.isna(m):
        return "n/a"
    m = int(m)
    return f"won by {m}" if m > 0 else (f"lost by {-m}" if m < 0 else "tied")


# ---------- block builders ----------

class Doc:
    def __init__(self):
        self.blocks = []

    def h1(self, t): self.blocks.append(("h1", t))
    def h2(self, t): self.blocks.append(("h2", t))
    def h3(self, t): self.blocks.append(("h3", t))
    def p(self, t): self.blocks.append(("p", t))
    def bullets(self, items): self.blocks.append(("ul", list(items)))
    def page(self): self.blocks.append(("page", None))

    def table(self, head, rows, widths=None, bold_col=None):
        self.blocks.append(("table", (head, rows, widths, bold_col)))


def cut_table(doc, df, ctx, label="ATS"):
    h1, h2 = ctx.halves
    head = ["Cut", label, "Pct", "z", h1, h2, "Seasons agree", "Verdict"]
    rows = []
    for _, s in df.iterrows():
        rows.append([s.cut, wlp(s.w, s.l, s.p), pct(s.pct), sg(s.z), half(s.h1), half(s.h2),
                     f"{s.agree}/{s.seasons}", verdict(s)])
    doc.table(head, rows, widths=[0.30, 0.12, 0.08, 0.07, 0.13, 0.13, 0.09, 0.08], bold_col=7)


def build_summary(doc, ctx, fav_base, fav_cuts, fav_scores, over_base, over_cuts, pairs, over_scores, ranking, snapshot):
    S, W = ctx.season, ctx.week
    win = f"weeks {ctx.lo}–{ctx.hi}, {ctx.hist_label}"
    doc.h1(f"Week {W} {S} — Full analysis")
    doc.p(f"1. Rankings with method, sides and totals separately. 2. Favorite and over sweeps, {win.split(',')[0]}. 3. Game files.")
    doc.page()

    doc.h1(f"Week {W} {S} — Rankings, signal strength and breadth")
    doc.p(f"Lines from nflverse games.csv, snapshot {snapshot}. Window {win}, rolling (target week ±{ctx.window}). "
          "Equal weight: Score = (Strength + Breadth) ÷ 2; Strength = average of standardized anchor-adjusted "
          "situational z and standardized sweep z; Breadth = standardized net cuts for minus against; sides "
          "are standardized and ranked against sides, totals against totals; one side and one total direction per "
          "game (the higher-scoring of the two). Situational z for a side = sum of anchor-adjusted z over its "
          "first-order conditionals (n ≥ 10); for a total = sum of z over the top 25 rows of its total read. "
          "Breadth counts cuts at |z| ≥ 0.5 (sides) or ≥ 1 (totals).")
    for kind, label in (("side", "Sides"), ("total", "Totals")):
        sub = ranking[ranking.kind == kind]
        doc.h2(label)
        if not len(sub):
            doc.p("None.")
            continue
        rows = []
        for k, (_, r) in enumerate(sub.iterrows(), 1):
            rows.append([k, r.play, sg(r.score), sg(r.strength), f"{r['for']} / {r.against}", sg(r.sit, 1),
                         sg(r.sweep, 1)])
        doc.table(["#", "Play", "Score", "Strength", "Breadth for / against", "Situational z", "Sweep z"], rows,
                  widths=[0.05, 0.30, 0.10, 0.11, 0.17, 0.14, 0.13])
    doc.page()

    # ---- favorite sweep ----
    doc.h1(f"Week {W} {S} — Favorite-only sweep and Over sweep")
    doc.p(f"Window: {win} (rolling, {ctx.window} weeks either side of week {W}, regular season), league-wide. "
          "Favorites = line < 0 at any site. Strength: z = (pct − 50%) ÷ √(0.25 ÷ n), the binomial z-score against "
          "a coin flip; |z| ≥ 2 is roughly the 5% level, ≥ 3 the 0.3% level. Breadth: the two hold-out halves "
          f"({ctx.halves[0]}, {ctx.halves[1]}) and the count of seasons in which the cut sat on the same side of 50%. "
          "A cut survives when n ≥ 40, full-window pct is at least 4 points off 50%, both halves lean the same way "
          "by 2+ points, and at least 60% of seasons agree. Everything else is marked noise regardless of how the "
          "full-window number looks.")
    doc.h2("1. Favorites, all cuts")
    doc.p(f"Base population: all favorites, {win}: ATS {wlp(fav_base['w'], fav_base['l'], fav_base['p'])} "
          f"({pct(fav_base['pct'])}, n={fav_base['n']}), z {sg(fav_base['z'])}. Every cut below is read against that base.")
    for grp in dict.fromkeys(g for _, g, _ in TR.SIDE_ALL):
        sub = fav_cuts[fav_cuts.group == grp]
        if not len(sub):
            continue
        doc.h3(grp)
        cut_table(doc, sub.reindex(sub.z.abs().sort_values(ascending=False).index), ctx)

    doc.h2("2. Favorite cuts that survive")
    surv = fav_cuts[fav_cuts.survives]
    if len(surv):
        rows = []
        for _, s in surv.reindex(surv.z.abs().sort_values(ascending=False).index).iterrows():
            hm = ctx.H.fav.values & ctx.HT[s.cut].values
            home = ctx.P.stats(hm & (ctx.H.site.values == "home"))
            road = ctx.P.stats(hm & (ctx.H.site.values == "road"))
            rows.append([s.cut, wlp(s.w, s.l, s.p), pct(s.pct), sg(s.z),
                         "for the favorite" if s.z > 0 else "against the favorite",
                         f"{wlp(home['w'], home['l'], home['p'])} {pct(home['pct'])}",
                         f"{wlp(road['w'], road['l'], road['p'])} {pct(road['pct'])}"])
        doc.table(["Cut", "ATS", "Pct", "z", "Leans", "Home favs", "Road favs"], rows,
                  widths=[0.26, 0.12, 0.08, 0.07, 0.17, 0.15, 0.15])
    doc.p(f"Survivor count: {len(surv)}. The split columns show whether the lean holds on both home and road "
          "favorites, which is the breadth test the hold-out halves don't cover.")

    doc.h2(f"3. Week {W} favorites scored on the survivors")
    doc.p("Score = sum of z over surviving cuts that are true for this favorite, signed: cuts that lean for the "
          "favorite add, cuts that lean against subtract. Noise cuts are not counted even if true.")
    if len(fav_scores):
        fsorted = fav_scores.sort_values("score", ascending=False)
        doc.table(["Favorite", "Spot", "Score", "Cuts for", "Cuts against"],
                  [[f"{r.team} {fmt_line(r.line)}", f"{r.site} vs {r.opp}", sg(r.score), len(r['for']), len(r.against)]
                   for _, r in fsorted.iterrows()],
                  widths=[0.2, 0.25, 0.15, 0.2, 0.2])
        doc.bullets([f"**{r.team} {fmt_line(r.line)}** ({sg(r.score)}): for — "
                     f"{', '.join(f'{c} ({sg(z, 1)})' for c, z in r['for']) or 'none'}. Against — "
                     f"{', '.join(f'{c} ({sg(z, 1)})' for c, z in r.against) or 'none'}."
                     for _, r in fsorted.iterrows()])
    else:
        doc.p("No favorites on the slate.")

    # ---- over sweep ----
    doc.h2("4. Over sweep, all cuts")
    doc.p(f"Base population: all games, {win}: O–U {wlp(over_base['w'], over_base['l'])} ({pct(over_base['pct'])} over, "
          f"n={over_base['n']}), z {sg(over_base['z'])}. Verdict column reads the lean in whichever direction the cut "
          "sits; the next section keeps only the cuts that lean over.")
    for grp in dict.fromkeys(g for _, g, _ in TR.GAME_LIB):
        sub = over_cuts[over_cuts.group == grp]
        if not len(sub):
            continue
        doc.h3(grp)
        cut_table(doc, sub.reindex(sub.z.abs().sort_values(ascending=False).index), ctx, label="Over–Under")

    doc.h2("5. Cuts that lean over and survive")
    so = over_cuts[over_cuts.survives & (over_cuts.z > 0)]
    su = over_cuts[over_cuts.survives & (over_cuts.z < 0)]
    if len(so):
        cut_table(doc, so.sort_values("z", ascending=False), ctx, label="Over–Under")
    else:
        doc.p("No single cut leans over and survives the hold-out and season tests.")
    doc.p("Surviving under cuts, for the record: " + (", ".join(su.cut) if len(su) else "none") + ".")
    doc.h3("Two-way over cuts")
    doc.p("Pairs of the cuts above, same tests, n ≥ 40. Only pairs that lean over and survive are listed.")
    if len(pairs):
        doc.table(["Cut", "O–U", "Over pct", "z", ctx.halves[0], ctx.halves[1], "Seasons agree"],
                  [[s.cut, wlp(s.w, s.l), pct(s.pct), sg(s.z), half(s.h1), half(s.h2), f"{s.agree}/{s.seasons}"]
                   for _, s in pairs.iterrows()], widths=[0.38, 0.1, 0.09, 0.07, 0.13, 0.13, 0.1])
    else:
        doc.p("None.")

    doc.h2(f"6. Week {W} games scored for the over")
    doc.p("Score = sum of z over surviving single cuts (over cuts add, under cuts subtract) plus surviving two-way "
          "over cuts that are true for the game.")
    g = ctx.gcur.set_index("game_id")
    osr = over_scores.sort_values("score", ascending=False)
    doc.table(["Game", "Total", "Over score", "Over cuts", "Under cuts"],
              [[f"{g.at[r.game_id, 'away']} at {g.at[r.game_id, 'home']}", f"{g.at[r.game_id, 'total_line']:g}",
                sg(r.score), len(r.over), len(r.under)] for r in osr.itertuples()],
              widths=[0.3, 0.15, 0.2, 0.15, 0.2])
    doc.bullets([f"**{g.at[r.game_id, 'away']} at {g.at[r.game_id, 'home']} {g.at[r.game_id, 'total_line']:g}** "
                 f"({sg(r.score)}): over — {', '.join(f'{c} ({sg(z, 1)})' for c, z in r.over) or 'none'}. "
                 f"Under — {', '.join(f'{c} ({sg(z, 1)})' for c, z in r.under) or 'none'}."
                 for r in osr.itertuples()])
    doc.page()


def game_file_name(ctx, g):
    return f"{ctx.season}_{ctx.week:02d}_{g.away}_{g.home}.md"


def build_index(doc, ctx):
    doc.h1(f"Week {ctx.week} {ctx.season} — SDQL-style reads")
    doc.p(f"Window weeks {ctx.lo}–{ctx.hi}, {ctx.hist_label}, league-wide, n ≥ 10. One file per game.")
    rows = []
    for g in ctx.gcur.itertuples():
        away_line = g.spread_line  # away team's line = spread_line
        rows.append([g.gameday, g.weekday, f"{g.away} at {g.home}", f"{g.away} {fmt_line(away_line)}",
                     f"{g.total_line:g}", game_file_name(ctx, g)])
    doc.table(["Date", "Day", "Game", "Line", "Total", "File"], rows, widths=[0.14, 0.12, 0.16, 0.14, 0.08, 0.36])
    doc.page()


def side_section(doc, ctx, num, rd):
    r = rd["row"]
    doc.h2(f"{num}. Sides — {r.team} {fmt_line(r.line)}")
    doc.p(f"{r.team} ({TR.role(r)})")
    doc.p("Spot anchors (nested — the same games appear in more than one row; identical populations are collapsed):")
    doc.table(["Cut", "ATS", "Pct", "n"], [[a["cut"], wlp(a["w"], a["l"], a["p"]), pct(a["pct"]), a["n"]]
                                          for a in rd["anchors"]], widths=[0.55, 0.2, 0.13, 0.12])
    c = rd["conds"]
    doc.p("Conditionals on those anchors, ranked by distance from 50% scaled by n (z); adj z is measured against "
          "the anchor's own pct:")
    if len(c):
        doc.table(["Cut", "ATS", "Pct", "n", "z", "adj z"],
                  [[s.cut, wlp(s.w, s.l, s.p), pct(s.pct), s.n, sg(s.z), sg(s.zadj)] for s in c.head(30).itertuples()],
                  widths=[0.52, 0.14, 0.09, 0.07, 0.09, 0.09])
        wide = c[c.n >= 300]
        if len(wide):
            doc.p("Wide populations (n ≥ 300): " + "; ".join(wide.cut) + ". They describe the spot, they do not "
                  "select this game.")
    else:
        doc.p("None with n ≥ 10.")
    pr = rd["pairs"]
    doc.p("Second-order cuts (two traits on an anchor), ranked by distance from the anchor's own pct scaled by n; "
          "halves must both sit on the same side of the anchor for a 'yes':")
    if len(pr):
        doc.table(["Cut", "ATS", "Pct", "n", ctx.halves[0], ctx.halves[1], "Halves agree"],
                  [[s.cut, wlp(s.w, s.l, s.p), pct(s.pct), s.n, half(s.h1, short=True), half(s.h2, short=True),
                    "yes" if s.agree else "no"] for s in pr.head(18).itertuples()],
                  widths=[0.44, 0.11, 0.08, 0.06, 0.12, 0.12, 0.07])
    else:
        doc.p("None with n ≥ 20.")
    tr = rd["triples"]
    doc.p("Third-order cuts (a top pair plus one more trait), n ≥ 15:")
    if len(tr):
        doc.table(["Cut", "ATS", "Pct", "n", ctx.halves[0], ctx.halves[1], "Halves agree"],
                  [[s.cut, wlp(s.w, s.l, s.p), pct(s.pct), s.n, half(s.h1, short=True), half(s.h2, short=True),
                    "yes" if s.agree else "no"] for s in tr.head(10).itertuples()],
                  widths=[0.44, 0.11, 0.08, 0.06, 0.12, 0.12, 0.07])
    else:
        doc.p("None.")
    ch = rd["chains"]
    if ch:
        doc.p(f"Prior-game chain for {r.team}, all weeks {ctx.hist_label}, peeled in a fixed order (nothing selected). "
              f"Anchor A carries this week's line bucket, anchor B does not. The weeks {ctx.lo}–{ctx.hi} column is the "
              "same cut inside the report window.")
        for key in ("A", "B"):
            doc.table(["Layer", "Cut", "ATS", "Pct", "n", ctx.halves[0], ctx.halves[1], "Halves agree",
                       f"Weeks {ctx.lo}–{ctx.hi}"],
                      [[f"chain {key} {x['layer']}", x["cut"], wlp(x["w"], x["l"], x["p"]),
                        pct(x["pct"]) if x["n"] >= 5 else "—", x["n"],
                        half(x["h1"], short=True) if x["n"] >= 5 else "—", half(x["h2"], short=True) if x["n"] >= 5 else "—",
                        ("yes" if x["agree_halves"] else "no") if x["n"] >= 5 else "—",
                        (wlp(*x["win"][:3]) + (f" {100 * x['win'][3]:.0f}%" if not np.isnan(x["win"][3]) else ""))
                        if x["n"] >= 5 else "—"] for x in ch[key]],
                      widths=[0.09, 0.25, 0.1, 0.07, 0.05, 0.12, 0.12, 0.08, 0.12])
            if key == "A":
                doc.p("Drop-one on chain A through L6 (which layer is doing the work):")
                doc.table(["Cut", "ATS", "Pct", "n", ctx.halves[0], ctx.halves[1], "Halves agree"],
                          [[x["cut"], wlp(x["w"], x["l"], x["p"]), pct(x["pct"]), x["n"], half(x["h1"], short=True),
                            half(x["h2"], short=True), "yes" if x["agree_halves"] else "no"] for x in ch["drops"]],
                          widths=[0.38, 0.12, 0.08, 0.06, 0.13, 0.13, 0.1])


def build_game_file(doc, ctx, g, reads, total_rows, snapshot):
    S, W = ctx.season, ctx.week
    cur = ctx.cur[ctx.cur.game_id == g.game_id]
    home = cur[cur.is_home == 1].iloc[0]
    away = cur[cur.is_home == 0].iloc[0]
    doc.h1(f"{g.away} at {g.home} · {g.weekday} {g.gameday} {g.gametime} ET · Week {W} {S}")
    doc.p(f"League-wide only. Window: weeks {ctx.lo}–{ctx.hi}, {ctx.hist_label} (rolling, {ctx.window} weeks either "
          f"side of week {W}). n ≥ 10. No team streaks. No half-EPA. Lines from nflverse games.csv (snapshot "
          f"{snapshot}). Scores and team-week stats through Week {W - 1}; EPA from play-by-play.")
    tz = int(away.tz) if not pd.isna(away.tz) else 0
    tzw = "" if tz == 0 else (" east" if away.tz_dir > 0 else " west")
    roof = "outdoors" if not g.dome else "dome/closed"
    doc.p(f"Line: {away.team} {fmt_line(away.line)} / {home.team} {fmt_line(home.line)}, total {g.total_line:g}. "
          f"Trip: {away.team}→{home.team if g.site != 'neutral' else 'neutral site'} {away.trip:.0f} mi, {tz} time "
          f"zone{'s' if tz != 1 else ''}{tzw}. Rest: {away.team} {int(away.rest)} days, {home.team} {int(home.rest)} days. "
          f"Roof: {roof}.")

    # 1. season boxes
    doc.h2("1. Season boxes")
    rows = []
    for t in (away.team, home.team):
        b = ctx.tg[(ctx.tg.season == S) & (ctx.tg.team == t) & (ctx.tg.week < W) & ctx.tg.played].sort_values("week")
        for x in b.itertuples():
            rows.append([x.week, t, team_spot(x), f"{int(x.pts)}–{int(x.opp_pts)}", fmt_line(x.line), x.ats or "—",
                         "—" if pd.isna(x.off_yds) else f"{x.off_yds:.0f}", "—" if pd.isna(x.rush_yds) else f"{x.rush_yds:.0f}",
                         sg(x.pass_epa, 1), sg(x.off_epa, 1), sg(x.def_epa, 1),
                         "—" if pd.isna(x.sr) else f"{x.sr:.2f}", "—" if pd.isna(x.to) else f"{x.to:.0f}"])
    doc.table(["Wk", "Team", "Spot", "Score", "Line", "ATS", "Off yds", "Rush", "Pass EPA", "Off EPA",
               "Def EPA allowed", "SR", "TO"], rows,
              widths=[0.04, 0.06, 0.1, 0.08, 0.07, 0.07, 0.07, 0.06, 0.09, 0.09, 0.12, 0.06, 0.05])
    parts, recs = [], []
    for x in (away, home):
        if x.has_last:
            parts.append(f"{x.team} off {sg(x.last_off_epa, 1)}, def allowed {sg(x.last_def_epa, 1)}, net "
                         f"{sg(x.last_net_epa, 1)}, SR {x.last_sr:.2f}" if not pd.isna(x.last_sr) else f"{x.team} n/a")
        recs.append((x.team, f"{int(x.wins_in)}–{int(x.losses_in)}" + (
            f"–{int(x.games_in - x.wins_in - x.losses_in)}" if x.games_in - x.wins_in - x.losses_in else ""),
                     wlp(int(x.ats_w_in), int(x.ats_l_in), int(x.ats_p_in))))
    doc.p("Last game EPA (PBP): " + "; ".join(parts) + ". Records: " + ", ".join(f"{t} {r}" for t, r, _ in recs) +
          ". ATS: " + ", ".join(f"{t} {a}" for t, _, a in recs) + ".")
    mv = []
    for x in (away, home):
        if not x.has_last or pd.isna(x.last_line):
            continue
        role = f"{x.last_site} {'favorite' if x.last_line < 0 else 'dog'}"
        div = " (division)" if x.last_div == True else ""  # noqa: E712
        d = x.line - x.last_line
        mv.append(f"{x.team} was a {fmt_line(x.last_line)} {role} vs {x.last_opp}{div} and {result_word(x.last_margin)}; "
                  f"now {fmt_line(x.line)}, a move of {sg(d, 1)}.")
    if mv:
        doc.p("Prior-week line: " + " ".join(mv))

    # 2. lookahead
    doc.h2("2. Lookahead and rest")
    la = []
    for x in (away, home):
        last = (f"last played week {int(x.last_week)} ({x.last_site}, {result_word(x.last_margin)})"
                if x.has_last else "no prior game this season")
        if x.bye_next:
            nxt = f"Bye in week {W + 1}" + (f"; week {int(x.next_week)}: {x.next_site} vs {x.next_opp}" if not pd.isna(x.next_week) else "")
        elif pd.isna(x.next_week):
            nxt = "No further regular-season game"
        else:
            nxt = (f"Week {int(x.next_week)}: {x.next_site} {'at' if x.next_site == 'road' else 'vs'} {x.next_opp}, "
                   f"{'division' if x.next_div == True else 'non-division'}, {x.next_slot}")  # noqa: E712
        off = ", off a bye" if x.off_bye else ""
        la.append(f"{x.team}: {last}{off}. {int(x.rest)} days rest. {nxt}.")
    doc.bullets(la)

    # 3/4 sides: favorite first
    ra, rh = reads[away.name], reads[home.name]
    first, second = (rh, ra) if home.line <= away.line else (ra, rh)
    side_section(doc, ctx, 3, first)
    side_section(doc, ctx, 4, second)

    # 5. total
    doc.h2(f"5. Total {g.total_line:g}")
    if len(total_rows):
        doc.table(["Cut", "Over–Under", "Over pct", "n", "z"],
                  [[s.cut, wlp(s.w, s.l), pct(s.pct), s.n, sg(s.z)] for s in total_rows.head(25).itertuples()],
                  widths=[0.6, 0.13, 0.1, 0.08, 0.09])
    else:
        doc.p("No combination with n ≥ 10.")

    # 6. checklist
    doc.h2("6. What does not apply")
    items = []
    for name in TR.CHECKLIST:
        who = []
        for x in (away, home):
            if name in TR.EXTRA:
                hit = bool(TR.T(TR.EXTRA[name](cur.loc[[x.name]])).iat[0])
            else:
                hit = bool(ctx.curT.at[x.name, name])
            if hit:
                who.append(x.team)
        items.append(f"{name}: " + (f"applies to {' and '.join(who)}" if who else "no"))
    doc.bullets(items)

    # 7. stack
    doc.h2("7. Stack, without double-counting")
    st = []
    for rd in (first, second):
        s = rd["stack"]
        x = rd["row"]
        ss = s["stats"]
        na = s["not_added"][:9]
        st.append(f"{x.team} {fmt_line(x.line)} — one population: {'; '.join([s['anchor']] + s['traits'])}. "
                  f"ATS {wlp(ss['w'], ss['l'], ss['p'])} ({pct(ss['pct'])}, n={ss['n']}). Not added (n would fall under "
                  f"10, or the trait does not narrow the population): {', '.join(na) or 'none'}"
                  f"{'…' if len(s['not_added']) > 9 else ''}.")
    doc.bullets(st)
    doc.p(f"Feeds: nflverse games.csv (lines, scores, rest), play_by_play {ctx.first_hist}–{S} (yards, pass EPA, TO, "
          "off/def EPA, success rate), built-in stadium table (miles, zones).")
    doc.page()


# ---------- renderers ----------

def to_markdown(blocks):
    out = []
    for kind, val in blocks:
        if kind == "h1":
            out.append(f"# {val}\n")
        elif kind == "h2":
            out.append(f"## {val}\n")
        elif kind == "h3":
            out.append(f"### {val}\n")
        elif kind == "p":
            out.append(f"{val}\n")
        elif kind == "ul":
            out.append("\n".join(f"- {x}" for x in val) + "\n")
        elif kind == "table":
            head, rows, _, _ = val
            esc = lambda v: str(v).replace("|", "\\|")  # noqa: E731
            out.append("| " + " | ".join(map(esc, head)) + " |")
            out.append("|" + "|".join("---" for _ in head) + "|")
            for r in rows:
                out.append("| " + " | ".join(map(esc, r)) + " |")
            out.append("")
    return "\n".join(out)


def _font():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    cands = [("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
             ("/Library/Fonts/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf"),
             ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf")]
    for reg, bold in cands:
        if os.path.exists(reg):
            pdfmetrics.registerFont(TTFont("Body", reg))
            pdfmetrics.registerFont(TTFont("Body-Bold", bold if os.path.exists(bold) else reg))
            from reportlab.pdfbase.pdfmetrics import registerFontFamily
            registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body", boldItalic="Body-Bold")
            return "Body", "Body-Bold"
    return "Helvetica", "Helvetica-Bold"


def to_pdf(blocks, path, title):
    import re
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import (KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate,
                                    Spacer, Table, TableStyle)
    from reportlab.platypus.flowables import HRFlowable

    reg, bold = _font()
    BLUE = colors.HexColor("#2a5fa8")
    ORANGE = colors.HexColor("#d9730d")
    HEAD_BG = colors.HexColor("#e6ecf6")
    st = {
        "h1": ParagraphStyle("h1", fontName=bold, fontSize=15, leading=19, spaceBefore=6, spaceAfter=3),
        "h2": ParagraphStyle("h2", fontName=bold, fontSize=12, leading=15, textColor=BLUE, spaceBefore=10, spaceAfter=4),
        "h3": ParagraphStyle("h3", fontName=bold, fontSize=10.5, leading=13, spaceBefore=8, spaceAfter=3),
        "p": ParagraphStyle("p", fontName=reg, fontSize=8.6, leading=11.2, spaceAfter=4),
        "cell": ParagraphStyle("cell", fontName=reg, fontSize=7.2, leading=8.8),
        "cellb": ParagraphStyle("cellb", fontName=bold, fontSize=7.2, leading=8.8),
    }
    W = letter[0] - 1.3 * inch

    def esc(s):
        s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return re.sub(r"\*\*(.+?)\*\*", lambda m: f'<font color="{ORANGE.hexval()}"><b>{m.group(1)}</b></font>', s)

    flow = []
    for kind, val in blocks:
        if kind == "h1":
            flow += [Paragraph(esc(val), st["h1"]), HRFlowable(width="100%", thickness=1.2, color=BLUE, spaceAfter=6)]
        elif kind in ("h2", "h3", "p"):
            flow.append(Paragraph(esc(val), st[kind]))
        elif kind == "ul":
            flow.append(ListFlowable([ListItem(Paragraph(esc(x), st["p"]), leftIndent=10) for x in val],
                                     bulletType="bullet", start="•", leftIndent=10, bulletFontSize=7))
        elif kind == "page":
            flow.append(PageBreak())
        elif kind == "table":
            head, rows, widths, bold_col = val
            data = [[Paragraph(esc(h), st["cellb"]) for h in head]]
            for r in rows:
                cells = []
                for k, v in enumerate(r):
                    sty = st["cellb"] if (bold_col == k and str(v) == "survives") else st["cell"]
                    cells.append(Paragraph(esc(v), sty))
                data.append(cells)
            cw = [w * W for w in widths] if widths else None
            t = Table(data, colWidths=cw, repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
                ("LINEBELOW", (0, 0), (-1, 0), 0.8, BLUE),
                ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#d5d9e0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ]))
            flow += [t, Spacer(1, 5)]
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=0.65 * inch, rightMargin=0.65 * inch,
                            topMargin=0.6 * inch, bottomMargin=0.6 * inch, title=title)
    doc.build(flow)
