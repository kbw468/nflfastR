"""Trait libraries. Each trait is (name, group, fn(df) -> boolean Series)."""
import numpy as np
import pandas as pd


def T(x):
    """Coerce to a clean boolean Series (NaN -> False)."""
    if isinstance(x, pd.Series):
        return x.astype("boolean").fillna(False).astype(bool)
    return x


# ---------- side traits (team-game rows) ----------

SIDE_SITE = [
    ("home favorite", "Site, line and venue", lambda d: d.fav & (d.site == "home")),
    ("road favorite", "Site, line and venue", lambda d: d.fav & (d.site == "road")),
    ("neutral site", "Site, line and venue", lambda d: d.site == "neutral"),
    ("outdoors", "Site, line and venue", lambda d: ~d.dome),
    ("dome", "Site, line and venue", lambda d: d.dome),
    ("division game", "Site, line and venue", lambda d: d["div"]),
    ("fav −1 to −3", "Site, line and venue", lambda d: (d.line <= -0.5) & (d.line >= -3)),
    ("fav −3.5 to −6.5", "Site, line and venue", lambda d: (d.line <= -3.5) & (d.line >= -6.5)),
    ("fav −7 to −9.5", "Site, line and venue", lambda d: (d.line <= -7) & (d.line >= -9.5)),
    ("fav −10 or more", "Site, line and venue", lambda d: d.line <= -10),
]

SLOTS = ["Sunday early window", "Sunday late window", "Sunday night", "Monday night", "Thursday night",
         "Saturday", "Thursday day", "Other day"]
SIDE_SLOT = [(s, "Slot", (lambda s: lambda d: d.slot == s)(s)) for s in SLOTS]

SIDE_COND = [
    # last result
    ("off an ATS miss", "Last result", lambda d: d.last_ats == "miss"),
    ("off a cover", "Last result", lambda d: d.last_ats == "cover"),
    ("off a loss", "Last result", lambda d: d.last_margin < 0),
    ("off a win", "Last result", lambda d: d.last_margin > 0),
    ("2nd straight home game", "Last result", lambda d: (d.last_site == "home") & (d.site == "home")),
    ("2nd straight road game", "Last result", lambda d: (d.last_site == "road") & (d.site == "road")),
    ("off a 1-score loss", "Last result", lambda d: (d.last_margin < 0) & (d.last_margin >= -8)),
    ("off a 1-score win", "Last result", lambda d: (d.last_margin > 0) & (d.last_margin <= 8)),
    ("off a road game", "Last result", lambda d: d.last_site == "road"),
    ("off a home game", "Last result", lambda d: d.last_site == "home"),
    ("off a win by 14+", "Last result", lambda d: d.last_margin >= 14),
    ("off a win by 20+", "Last result", lambda d: d.last_margin >= 20),
    ("off a loss by 14+", "Last result", lambda d: d.last_margin <= -14),
    ("off a 10-point loss", "Last result", lambda d: d.last_margin <= -10),
    ("off a division game", "Last result", lambda d: d.last_div == True),  # noqa: E712
    ("off an upset win as dog", "Last result", lambda d: (d.last_line > 0) & (d.last_margin > 0)),
    ("off a loss as favorite", "Last result", lambda d: (d.last_line < 0) & (d.last_margin < 0)),
    ("off a loss as a dog", "Last result", lambda d: (d.last_line > 0) & (d.last_margin < 0)),
    ("off a win as road favorite", "Last result",
     lambda d: (d.last_site == "road") & (d.last_line < 0) & (d.last_margin > 0)),
    ("off a win as fav vs division opp", "Last result",
     lambda d: (d.last_line < 0) & (d.last_div == True) & (d.last_margin > 0)),  # noqa: E712
    ("favored by 3+ last week", "Last result", lambda d: d.last_line <= -3),
    ("dog of 3+ last week", "Last result", lambda d: d.last_line >= 3),
    ("off a prime-time game", "Last result", lambda d: d.last_prime == True),  # noqa: E712
    # last box score
    ("scored ≤10 last", "Last box score", lambda d: d.last_pts <= 10),
    ("scored ≤21 last", "Last box score", lambda d: d.last_pts <= 21),
    ("scored 27–33 last", "Last box score", lambda d: (d.last_pts >= 27) & (d.last_pts <= 33)),
    ("scored ≥30 last", "Last box score", lambda d: d.last_pts >= 30),
    ("allowed ≤21 last", "Last box score", lambda d: d.last_opp_pts <= 21),
    ("allowed ≥27 last", "Last box score", lambda d: d.last_opp_pts >= 27),
    ("allowed ≥30 last", "Last box score", lambda d: d.last_opp_pts >= 30),
    ("off yards ≥400 last", "Last box score", lambda d: d.last_off_yds >= 400),
    ("off yards ≤300 last", "Last box score", lambda d: d.last_off_yds <= 300),
    ("TO ≥3 last", "Last box score", lambda d: d.last_to >= 3),
    ("TO ≤1 last", "Last box score", lambda d: d.last_to <= 1),
    # last EPA / success
    ("success rate ≥ .50 last", "Last EPA / success", lambda d: d.last_sr >= 0.50),
    ("success rate ≤ .40 last", "Last EPA / success", lambda d: d.last_sr <= 0.40),
    ("net EPA ≥ +10 last", "Last EPA / success", lambda d: d.last_net_epa >= 10),
    ("net EPA ≤ −10 last", "Last EPA / success", lambda d: d.last_net_epa <= -10),
    ("off EPA ≥ +8 last", "Last EPA / success", lambda d: d.last_off_epa >= 8),
    ("off EPA ≤0 last", "Last EPA / success", lambda d: d.last_off_epa <= 0),
    ("def EPA allowed ≥ +10 last", "Last EPA / success", lambda d: d.last_def_epa >= 10),
    ("def EPA allowed ≤ −5 last", "Last EPA / success", lambda d: d.last_def_epa <= -5),
    ("won last despite off EPA ≤ −1", "Last EPA / success", lambda d: (d.last_margin > 0) & (d.last_off_epa <= -1)),
    # rest
    ("equal rest", "Rest", lambda d: d.rest == d.opp_rest),
    ("short week", "Rest", lambda d: d.rest <= 5),
    ("long rest (≥10 days)", "Rest", lambda d: d.rest >= 10),
    ("rest edge ≥3 days", "Rest", lambda d: (d.rest - d.opp_rest) >= 3),
    ("rest edge ≥6 days", "Rest", lambda d: (d.rest - d.opp_rest) >= 6),
    ("rest deficit ≥3 days", "Rest", lambda d: (d.opp_rest - d.rest) >= 3),
    ("rest deficit ≥6 days", "Rest", lambda d: (d.opp_rest - d.rest) >= 6),
    ("off a bye", "Rest", lambda d: d.off_bye),
    ("opponent off a bye", "Rest", lambda d: d.o_off_bye == True),  # noqa: E712
    ("off a bye, opponent not", "Rest", lambda d: d.off_bye & (d.o_off_bye != True)),  # noqa: E712
    ("opponent off a bye, team not", "Rest", lambda d: ~d.off_bye & (d.o_off_bye == True)),  # noqa: E712
    ("off a bye after a win", "Rest", lambda d: d.off_bye & (d.last_margin > 0)),
    ("off a bye after a loss", "Rest", lambda d: d.off_bye & (d.last_margin < 0)),
    ("opponent off a bye after a win", "Rest", lambda d: (d.o_off_bye == True) & (d.o_last_margin > 0)),  # noqa: E712
    ("opponent off a bye after a loss", "Rest", lambda d: (d.o_off_bye == True) & (d.o_last_margin < 0)),  # noqa: E712
    # travel
    ("short trip <200 mi", "Travel", lambda d: (d.trip > 0) & (d.trip < 200)),
    ("trip 200–1000 mi", "Travel", lambda d: (d.trip >= 200) & (d.trip < 1000)),
    ("trip ≥1000 mi", "Travel", lambda d: d.trip >= 1000),
    ("2+ time zones", "Travel", lambda d: d.tz >= 2),
    ("0 time zones", "Travel", lambda d: (d.trip > 0) & (d.tz == 0)),
    ("host of a short-trip visitor (<200 mi)", "Travel", lambda d: (d.site == "home") & (d.o_trip < 200) & (d.o_trip > 0)),
    # opponent last
    ("opponent off a cover", "Opponent last", lambda d: d.o_last_ats == "cover"),
    ("opponent off an ATS miss", "Opponent last", lambda d: d.o_last_ats == "miss"),
    ("opponent off a win", "Opponent last", lambda d: d.o_last_margin > 0),
    ("opponent off a loss", "Opponent last", lambda d: d.o_last_margin < 0),
    ("opponent off a win by 20+", "Opponent last", lambda d: d.o_last_margin >= 20),
    ("opponent off a loss by 14+", "Opponent last", lambda d: d.o_last_margin <= -14),
    ("opponent off an upset win as dog", "Opponent last", lambda d: (d.o_last_line > 0) & (d.o_last_margin > 0)),
    ("opponent scored ≤13 last", "Opponent last", lambda d: d.o_last_pts <= 13),
    ("opponent allowed ≥27 last", "Opponent last", lambda d: d.o_last_opp_pts >= 27),
    ("opponent TO ≥3 last", "Opponent last", lambda d: d.o_last_to >= 3),
    ("both off a win", "Opponent last", lambda d: (d.last_margin > 0) & (d.o_last_margin > 0)),
    ("both off a loss", "Opponent last", lambda d: (d.last_margin < 0) & (d.o_last_margin < 0)),
    # lookahead
    ("bye next week", "Lookahead", lambda d: d.bye_next),
    ("opponent has bye next week", "Lookahead", lambda d: d.o_bye_next == True),  # noqa: E712
    ("both have bye next week", "Lookahead", lambda d: d.bye_next & (d.o_bye_next == True)),  # noqa: E712
    ("bye next week, opponent not", "Lookahead", lambda d: d.bye_next & (d.o_bye_next != True)),  # noqa: E712
    ("opponent bye next week, team not", "Lookahead", lambda d: ~d.bye_next & (d.o_bye_next == True)),  # noqa: E712
    ("next game is division", "Lookahead", lambda d: d.next_div == True),  # noqa: E712
    ("next game is road", "Lookahead", lambda d: d.next_site == "road"),
    ("next game is home", "Lookahead", lambda d: d.next_site == "home"),
    ("next game is prime time", "Lookahead", lambda d: d.next_prime == True),  # noqa: E712
    ("next game is home non-division", "Lookahead", lambda d: (d.next_site == "home") & (d.next_div == False)),  # noqa: E712
    ("next game is road non-division", "Lookahead", lambda d: (d.next_site == "road") & (d.next_div == False)),  # noqa: E712
    # season state
    ("undefeated entering", "Season state", lambda d: (d.games_in > 0) & (d.losses_in == 0)),
    ("winless entering", "Season state", lambda d: (d.games_in > 0) & (d.wins_in == 0)),
]

SIDE_ALL = SIDE_SITE + SIDE_SLOT + SIDE_COND
# Favorite sweep: these groups, in this order (the extra game-file traits are left out to match the Week 8 sweep).
SWEEP_EXCLUDE = {"off a 10-point loss", "off a loss as a dog", "off a win as road favorite",
                 "off a win as fav vs division opp", "favored by 3+ last week", "dog of 3+ last week",
                 "scored ≤10 last", "winless entering", "Thursday day", "Other day"}

# "What does not apply" checklist (side traits evaluated per team).
CHECKLIST = ["2+ time zones", "double-digit dog", "off a 10-point loss", "off a win by 20+", "2nd straight home game",
             "2nd straight road game", "bye next week", "opponent has bye next week", "off a bye",
             "opponent off a bye", "scored ≤10 last", "short week", "trip ≥1000 mi", "TO ≥3 last",
             "undefeated entering", "winless entering"]
EXTRA = {"double-digit dog": lambda d: d.line >= 10}


def eval_traits(df, lib):
    return pd.DataFrame({name: T(fn(df)).values for name, _, fn in lib}, index=df.index)


# ---------- roles, line buckets, anchors ----------

def role(row):
    side = {"home": "home", "road": "road", "neutral": "neutral-site"}[row.site]
    if row.line < 0:
        return f"{side} favorite"
    if row.line > 0:
        return f"{side} dog"
    return f"{side} pick'em"


def line_bucket(line):
    if pd.isna(line) or line == 0:
        return None
    a = abs(line)
    if a <= 3:
        lab = "1 to 3"
    elif a <= 6.5:
        lab = "3.5 to 6.5"
    elif a <= 9.5:
        lab = "7 to 9.5"
    else:
        return "fav −10 or more" if line < 0 else "dog +10 or more"
    lo, hi = lab.split(" to ")
    return f"fav −{lo} to −{hi}" if line < 0 else f"dog +{lo} to +{hi}"


def bucket_mask(d, line):
    a = abs(line)
    sgn = np.sign(line)
    al = d.line.abs()
    same = np.sign(d.line) == sgn
    if a <= 3:
        m = (al >= 0.5) & (al <= 3)
    elif a <= 6.5:
        m = (al >= 3.5) & (al <= 6.5)
    elif a <= 9.5:
        m = (al >= 7) & (al <= 9.5)
    else:
        m = al >= 10
    return T(same & m)


def chain_line_bucket(line):
    """Finer prior-week line buckets used by the prior-game chain."""
    if pd.isna(line) or line == 0:
        return None, None
    a = abs(line)
    edges = [(0.5, 4), (4.5, 7), (7.5, 10), (10.5, 99)]
    for lo, hi in edges:
        if lo <= a <= hi:
            if line < 0:
                lab = f"last line −{lo:g} to −{hi:g}" if hi < 99 else f"last line −{lo:g} or more"
            else:
                lab = f"last line +{lo:g} to +{hi:g}" if hi < 99 else f"last line +{lo:g} or more"
            return lab, (lo, hi, np.sign(line))
    return None, None


# ---------- game traits (one row per game, for totals) ----------

def _both(d, col, op):
    return T(op(d["h_" + col]) & op(d["a_" + col]))


GAME_LIB = [
    ("Sunday early window", "Slot", lambda d: d.slot == "Sunday early window"),
    ("Sunday late window", "Slot", lambda d: d.slot == "Sunday late window"),
    ("Sunday night", "Slot", lambda d: d.slot == "Sunday night"),
    ("Monday night", "Slot", lambda d: d.slot == "Monday night"),
    ("Thursday night", "Slot", lambda d: d.slot == "Thursday night"),
    ("Saturday", "Slot", lambda d: d.slot == "Saturday"),
    ("outdoors", "Venue and line", lambda d: ~d.dome),
    ("dome", "Venue and line", lambda d: d.dome),
    ("division game", "Venue and line", lambda d: d["div"]),
    ("non-division", "Venue and line", lambda d: ~d["div"]),
    ("neutral site", "Venue and line", lambda d: d.neutral),
    ("line within 3", "Venue and line", lambda d: d.spread_line.abs() <= 3),
    ("favorite by 3.5 to 6.5", "Venue and line", lambda d: (d.spread_line.abs() >= 3.5) & (d.spread_line.abs() <= 6.5)),
    ("favorite by 7+", "Venue and line", lambda d: d.spread_line.abs() >= 7),
    ("home favorite", "Venue and line", lambda d: d.spread_line > 0),
    ("home dog", "Venue and line", lambda d: d.spread_line < 0),
    ("home favorite by 7+", "Venue and line", lambda d: ~d.neutral & (d.spread_line >= 7)),
    ("total ≤39", "Total band", lambda d: d.total_line <= 39),
    ("total 39.5–43", "Total band", lambda d: (d.total_line >= 39.5) & (d.total_line <= 43)),
    ("total 43.5–46", "Total band", lambda d: (d.total_line >= 43.5) & (d.total_line <= 46)),
    ("total 46.5–49", "Total band", lambda d: (d.total_line >= 46.5) & (d.total_line <= 49)),
    ("total 49.5–52", "Total band", lambda d: (d.total_line >= 49.5) & (d.total_line <= 52)),
    ("total ≥52.5", "Total band", lambda d: d.total_line >= 52.5),
    ("both teams went over last week", "Last week totals", lambda d: (d.h_last_ou == "over") & (d.a_last_ou == "over")),
    ("both teams went under last week", "Last week totals", lambda d: (d.h_last_ou == "under") & (d.a_last_ou == "under")),
    ("home went over last week", "Last week totals", lambda d: d.h_last_ou == "over"),
    ("visitor went over last week", "Last week totals", lambda d: d.a_last_ou == "over"),
    ("split (one over, one under)", "Last week totals",
     lambda d: ((d.h_last_ou == "over") & (d.a_last_ou == "under")) | ((d.h_last_ou == "under") & (d.a_last_ou == "over"))),
    ("combined ≤35 in both last games", "Last week scoring", lambda d: _both(d, "last_combined", lambda s: s <= 35)),
    ("both scored 27+ last week", "Last week scoring", lambda d: _both(d, "last_pts", lambda s: s >= 27)),
    ("both scored ≤17 last week", "Last week scoring", lambda d: _both(d, "last_pts", lambda s: s <= 17)),
    ("both allowed 27+ last week", "Last week scoring", lambda d: _both(d, "last_opp_pts", lambda s: s >= 27)),
    ("both allowed ≤17 last week", "Last week scoring", lambda d: _both(d, "last_opp_pts", lambda s: s <= 17)),
    ("both off EPA ≤ 0 last", "Last week EPA / turnovers", lambda d: _both(d, "last_off_epa", lambda s: s <= 0)),
    ("both off EPA ≥ +5 last", "Last week EPA / turnovers", lambda d: _both(d, "last_off_epa", lambda s: s >= 5)),
    ("home off EPA ≥ +8 last", "Last week EPA / turnovers", lambda d: d.h_last_off_epa >= 8),
    ("visitor off EPA ≥ +8 last", "Last week EPA / turnovers", lambda d: d.a_last_off_epa >= 8),
    ("both TO ≤1 last", "Last week EPA / turnovers", lambda d: _both(d, "last_to", lambda s: s <= 1)),
    ("home TO ≥3 last", "Last week EPA / turnovers", lambda d: d.h_last_to >= 3),
    ("visitor TO ≥3 last", "Last week EPA / turnovers", lambda d: d.a_last_to >= 3),
    ("a team has bye next week", "Rest and travel", lambda d: (d.h_bye_next == True) | (d.a_bye_next == True)),  # noqa: E712
    ("both have bye next week", "Rest and travel", lambda d: (d.h_bye_next == True) & (d.a_bye_next == True)),  # noqa: E712
    ("a team off a bye", "Rest and travel", lambda d: (d.h_off_bye == True) | (d.a_off_bye == True)),  # noqa: E712
    ("both off a bye", "Rest and travel", lambda d: (d.h_off_bye == True) & (d.a_off_bye == True)),  # noqa: E712
    ("home off a bye", "Rest and travel", lambda d: d.h_off_bye == True),  # noqa: E712
    ("visitor off a bye", "Rest and travel", lambda d: d.a_off_bye == True),  # noqa: E712
    ("equal rest", "Rest and travel", lambda d: d.h_rest == d.a_rest),
    ("rest gap ≥3 days", "Rest and travel", lambda d: (d.h_rest - d.a_rest).abs() >= 3),
    ("short week for a team", "Rest and travel", lambda d: (d.h_rest <= 5) | (d.a_rest <= 5)),
    ("visitor <200 mi", "Rest and travel", lambda d: d.a_trip < 200),
    ("visitor 200–1000 mi", "Rest and travel", lambda d: (d.a_trip >= 200) & (d.a_trip < 1000)),
    ("visitor ≥1000 mi", "Rest and travel", lambda d: d.a_trip >= 1000),
    ("both off a win", "Form", lambda d: _both(d, "last_margin", lambda s: s > 0)),
    ("both off a loss", "Form", lambda d: _both(d, "last_margin", lambda s: s < 0)),
    ("both off a cover", "Form", lambda d: (d.h_last_ats == "cover") & (d.a_last_ats == "cover")),
    ("both off an ATS miss", "Form", lambda d: (d.h_last_ats == "miss") & (d.a_last_ats == "miss")),
    ("home off a prime-time game", "Form", lambda d: d.h_last_prime == True),  # noqa: E712
]
# Not used in the over sweep (they're anchors/duplicates there) but available to the per-game total read.
GAME_SWEEP_EXCLUDE = {"home favorite by 7+", "Saturday"}
