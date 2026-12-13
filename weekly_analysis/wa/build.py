"""Team-game and game tables with prior-game, next-game and opponent context."""
import numpy as np
import pandas as pd

from .data import STADIUMS, miles, site_key


def slot_of(weekday, gametime):
    try:
        hh = int(str(gametime)[:2])
    except ValueError:
        hh = 13
    if weekday == "Sunday":
        return "Sunday early window" if hh < 16 else ("Sunday late window" if hh < 19 else "Sunday night")
    if weekday == "Monday":
        return "Monday night"
    if weekday == "Thursday":
        return "Thursday night" if hh >= 19 else "Thursday day"
    if weekday == "Saturday":
        return "Saturday"
    return "Other day"


def is_prime(weekday, gametime):
    try:
        hh = int(str(gametime)[:2])
    except ValueError:
        hh = 13
    return bool(hh >= 19 or weekday == "Monday")


def build_team_games(games, stats, first_season=2015, box=None):
    g = games[(games.season >= first_season) & (games.game_type == "REG")].copy()
    g["site_key"] = g.apply(site_key, axis=1)
    g["slot"] = [slot_of(w, t) for w, t in zip(g.weekday, g.gametime)]
    g["prime"] = [is_prime(w, t) for w, t in zip(g.weekday, g.gametime)]
    g["dome"] = g.roof.isin(["dome", "closed", "open"])

    # Home stadium per team-season: most common site of its true home games.
    hg = g[g.location == "Home"]
    home_site = hg.groupby(["season", "home_team"]).stadium_id.agg(lambda s: s.mode().iat[0]).to_dict()

    common = ["game_id", "season", "week", "gameday", "weekday", "gametime", "slot", "prime", "dome",
              "div_game", "total_line", "location", "site_key", "spread_line"]
    h = g[common].copy()
    h["team"], h["opp"], h["is_home"] = g.home_team, g.away_team, 1
    h["pts"], h["opp_pts"], h["rest"], h["opp_rest"] = g.home_score, g.away_score, g.home_rest, g.away_rest
    h["line"] = -g.spread_line
    a = g[common].copy()
    a["team"], a["opp"], a["is_home"] = g.away_team, g.home_team, 0
    a["pts"], a["opp_pts"], a["rest"], a["opp_rest"] = g.away_score, g.home_score, g.away_rest, g.home_rest
    a["line"] = g.spread_line
    tg = pd.concat([h, a], ignore_index=True)
    tg["site"] = np.where(tg.location == "Neutral", "neutral", np.where(tg.is_home == 1, "home", "road"))
    tg["div"] = tg.div_game == 1

    # Travel: team's home stadium -> game site.
    trip, tz, tzdir = [], [], []
    for s, t, sk in zip(tg.season, tg.team, tg.site_key):
        hs = STADIUMS.get(home_site.get((s, t)))
        gs = STADIUMS.get(sk)
        if hs is None or gs is None:
            trip.append(np.nan); tz.append(np.nan); tzdir.append(0)
            continue
        trip.append(0.0 if home_site.get((s, t)) == sk else miles(hs, gs))
        tz.append(abs(gs[2] - hs[2])); tzdir.append(np.sign(gs[2] - hs[2]))
    tg["trip"], tg["tz"], tg["tz_dir"] = trip, tz, tzdir

    st = stats.rename(columns={"is_home": "is_home"})
    tg = tg.merge(st, on=["game_id", "is_home"], how="left")
    opp_st = st.rename(columns={c: "d_" + c for c in st.columns if c not in ("game_id", "is_home")})
    opp_st["is_home"] = 1 - opp_st["is_home"]
    tg = tg.merge(opp_st[["game_id", "is_home", "d_off_epa", "d_sr", "d_off_yds"]], on=["game_id", "is_home"], how="left")
    tg = tg.rename(columns={"d_off_epa": "def_epa"})
    tg["net_epa"] = tg.off_epa - tg.def_epa
    if box is not None:
        # Box-score yards/turnovers from stats_team_week; play-by-play sums fill any gap.
        tg = tg.merge(box, on=["game_id", "team"], how="left")
        tg["off_yds"] = tg.box_yds.combine_first(tg.off_yds)
        tg["rush_yds"] = tg.box_rush.combine_first(tg.rush_yds)
        tg["to"] = tg.box_to.combine_first(tg.to)
        tg = tg.drop(columns=["box_yds", "box_rush", "box_to"])

    tg["played"] = tg.pts.notna() & tg.opp_pts.notna()
    tg["margin"] = tg.pts - tg.opp_pts
    cov = tg.margin + tg.line
    tg["ats"] = np.where(~tg.played | tg.line.isna(), None, np.where(cov > 0, "cover", np.where(cov < 0, "miss", "push")))
    tot = tg.pts + tg.opp_pts
    tg["ou"] = np.where(~tg.played | tg.total_line.isna(), None,
                        np.where(tot > tg.total_line, "over", np.where(tot < tg.total_line, "under", "push")))
    tg["fav"] = tg.line < 0
    tg["dog"] = tg.line > 0

    tg = tg.sort_values(["team", "season", "week"]).reset_index(drop=True)
    grp = tg.groupby(["team", "season"], sort=False)
    last_cols = ["week", "site", "line", "pts", "opp_pts", "margin", "ats", "ou", "div", "prime", "off_yds",
                 "rush_yds", "pass_epa", "off_epa", "def_epa", "net_epa", "sr", "to", "played", "opp", "fav"]
    for c in last_cols:
        tg["last_" + c] = grp[c].shift(1)
    for c in ["week", "site", "div", "prime", "opp", "slot"]:
        tg["next_" + c] = grp[c].shift(-1)
    tg["last_combined"] = tg.last_pts + tg.last_opp_pts
    tg["has_last"] = tg.last_week.notna() & (tg.last_played == True)  # noqa: E712
    tg["off_bye"] = tg.has_last & ((tg.week - tg.last_week) > 1)
    tg["bye_next"] = tg.next_week.notna() & ((tg.next_week - tg.week) > 1)
    w = (tg.margin > 0) & tg.played
    l = (tg.margin < 0) & tg.played
    tg["wins_in"] = w.groupby([tg.team, tg.season]).cumsum() - w
    tg["losses_in"] = l.groupby([tg.team, tg.season]).cumsum() - l
    tg["games_in"] = tg.groupby(["team", "season"]).cumcount()
    atsw = (tg.ats == "cover"); atsl = (tg.ats == "miss"); atsp = (tg.ats == "push")
    tg["ats_w_in"] = atsw.groupby([tg.team, tg.season]).cumsum() - atsw
    tg["ats_l_in"] = atsl.groupby([tg.team, tg.season]).cumsum() - atsl
    tg["ats_p_in"] = atsp.groupby([tg.team, tg.season]).cumsum() - atsp

    # Opponent's view of the same game.
    keep = ["game_id", "team"] + [c for c in tg.columns if c.startswith("last_") or c in (
        "off_bye", "bye_next", "trip", "tz", "has_last", "wins_in", "losses_in")]
    o = tg[keep].rename(columns={c: "o_" + c for c in keep if c != "game_id"})
    tg = tg.merge(o, left_on=["game_id", "opp"], right_on=["game_id", "o_team"], how="left").drop(columns="o_team")
    return tg


def build_games(tg):
    """One row per game: home side prefixed h_, away side a_."""
    h = tg[tg.is_home == 1].set_index("game_id")
    a = tg[tg.is_home == 0].set_index("game_id")
    gm = h[["season", "week", "gameday", "weekday", "gametime", "slot", "prime", "dome", "div", "total_line",
            "spread_line", "site", "team", "opp", "pts", "opp_pts", "ou"]].copy()
    gm = gm.rename(columns={"team": "home", "opp": "away"})
    gm["neutral"] = gm.site == "neutral"
    gm["fav_line"] = -gm.spread_line.abs()
    for side, df in (("h", h), ("a", a)):
        for c in ["last_ou", "last_pts", "last_opp_pts", "last_combined", "last_off_epa", "last_to", "last_margin",
                  "last_ats", "last_prime", "off_bye", "bye_next", "rest", "trip", "tz", "has_last"]:
            gm[f"{side}_{c}"] = df[c]
    return gm.reset_index()
