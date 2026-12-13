"""Data feeds: nflverse games.csv and play-by-play, cached under weekly_analysis/cache/."""
import math
import os
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(HERE, "cache")

GAMES_URL = "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"
PBP_URL = "https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{}.csv.gz"

TEAM_FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA"}

STW_URL = "https://github.com/nflverse/nflverse-data/releases/download/stats_team/stats_team_week_{}.csv"

PBP_COLS = ["game_id", "season_type", "posteam", "home_team", "play_type", "pass", "rush",
            "epa", "success", "yards_gained", "interception", "fumble_lost", "two_point_attempt"]


def _fetch(url, path, refresh=False):
    if refresh or not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".part"
        urllib.request.urlretrieve(url, tmp)
        os.replace(tmp, path)
    return path


def load_games(refresh=False):
    g = pd.read_csv(_fetch(GAMES_URL, os.path.join(CACHE, "games.csv"), refresh))
    for c in ("home_team", "away_team"):
        g[c] = g[c].replace(TEAM_FIX)
    return g


def load_team_game_stats(seasons, current_season, refresh=False):
    """Per game_id x side (home/away) offensive aggregates from play-by-play.

    Past seasons are aggregated once and cached; the current season is re-pulled
    when refresh is set.
    """
    frames = []
    for s in seasons:
        agg_path = os.path.join(CACHE, f"tg_{s}.csv")
        live = s == current_season
        if os.path.exists(agg_path) and not (live and refresh):
            frames.append(pd.read_csv(agg_path))
            continue
        raw = _fetch(PBP_URL.format(s), os.path.join(CACHE, f"pbp_{s}.csv.gz"), refresh and live)
        p = pd.read_csv(raw, usecols=PBP_COLS, low_memory=False)
        p = p[p.play_type.isin(["pass", "run"]) & p.epa.notna() & (p.two_point_attempt.fillna(0) == 0)]
        p["is_home"] = (p.posteam == p.home_team).astype(int)
        p["pass_epa"] = np.where(p["pass"] == 1, p.epa, 0.0)
        p["rush_yds"] = np.where(p["rush"] == 1, p.yards_gained, 0.0)
        p["to"] = p.interception.fillna(0) + p.fumble_lost.fillna(0)
        a = p.groupby(["game_id", "is_home"]).agg(
            off_epa=("epa", "sum"), pass_epa=("pass_epa", "sum"), sr=("success", "mean"),
            off_yds=("yards_gained", "sum"), rush_yds=("rush_yds", "sum"), to=("to", "sum"),
        ).reset_index()
        a.to_csv(agg_path, index=False)
        frames.append(a)
    return pd.concat(frames, ignore_index=True)


def load_team_week(seasons, current_season, refresh=False):
    """nflverse stats_team_week: box-score yards and turnovers (same feed as the Week 8 build)."""
    frames = []
    for s in seasons:
        path = _fetch(STW_URL.format(s), os.path.join(CACHE, f"stats_team_week_{s}.csv"),
                      refresh and s == current_season)
        t = pd.read_csv(path, low_memory=False)
        t = t[t.season_type == "REG"]
        fl = sum(t[c].fillna(0) for c in ("sack_fumbles_lost", "rushing_fumbles_lost", "receiving_fumbles_lost"))
        frames.append(pd.DataFrame({
            "game_id": t.game_id, "team": t.team.replace(TEAM_FIX),
            "box_yds": t.passing_yards.fillna(0) + t.rushing_yards.fillna(0),
            "box_rush": t.rushing_yards.fillna(0),
            "box_to": t.passing_interceptions.fillna(0) + fl,
        }))
    return pd.concat(frames, ignore_index=True)


# Stadium coordinates (lat, lon, UTC offset, standard time). Keyed by nflverse stadium_id.
STADIUMS = {
    "ATL00": (33.755, -84.401, -5), "ATL97": (33.755, -84.401, -5), "BAL00": (39.278, -76.623, -5),
    "BOS00": (42.091, -71.264, -5), "BUF00": (42.774, -78.787, -5), "CAR00": (35.226, -80.853, -5),
    "CHI98": (41.862, -87.617, -6), "CIN00": (39.095, -84.516, -5), "CLE00": (41.506, -81.700, -5),
    "DAL00": (32.748, -97.093, -6), "DEN00": (39.744, -105.020, -7), "DET00": (42.340, -83.046, -5),
    "FRA00": (50.069, 8.645, 1), "GER00": (48.219, 11.625, 1), "MUN01": (48.219, 11.625, 1),
    "GNB00": (44.501, -88.062, -6), "HOU00": (29.685, -95.411, -6), "IND00": (39.760, -86.164, -5),
    "JAX00": (30.324, -81.637, -5), "KAN00": (39.049, -94.484, -6), "LAX01": (33.953, -118.339, -8),
    "LAX97": (33.864, -118.261, -8), "LAX99": (34.014, -118.288, -8), "LON00": (51.556, -0.280, 0),
    "LON01": (51.456, -0.342, 0), "LON02": (51.604, -0.066, 0), "MAD01": (40.453, -3.688, 1),
    "MEL00": (-37.820, 144.983, 10), "MEX00": (19.303, -99.150, -6), "MIA00": (25.958, -80.239, -5),
    "MIN01": (44.974, -93.258, -6), "MIN98": (44.976, -93.225, -6), "NAS00": (36.166, -86.771, -6),
    "NOR00": (29.951, -90.081, -6), "NYC01": (40.814, -74.074, -5), "OAK00": (37.752, -122.201, -8),
    "PAR00": (48.924, 2.360, 1), "PHI00": (39.901, -75.168, -5), "PHO00": (33.528, -112.263, -7),
    "PIT00": (40.447, -80.016, -5), "RIO00": (-22.912, -43.230, -3), "SAO00": (-23.545, -46.474, -3),
    "SDG00": (32.783, -117.120, -8), "SEA00": (47.595, -122.332, -8), "SFO01": (37.403, -121.970, -8),
    "STL00": (38.633, -90.188, -6), "TAM00": (27.976, -82.503, -5), "VEG00": (36.091, -115.184, -8),
    "WAS00": (38.908, -76.864, -5),
}
# Stadium names that override a home team's stadium_id (e.g. JAX home games in London).
NAME_OVERRIDE = {"Tottenham": "LON02", "Wembley": "LON00", "Twickenham": "LON01"}


def miles(a, b):
    if a is None or b is None:
        return np.nan
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(h))


def site_key(row):
    name = str(row.get("stadium", ""))
    for k, v in NAME_OVERRIDE.items():
        if k in name:
            return v
    return row.get("stadium_id")
