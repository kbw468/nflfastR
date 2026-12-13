"""Sweeps, survival tests, per-game situational reads and the combined ranking."""
import itertools
import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import traits as TR



@dataclass(frozen=True)
class Params:
    """Requirements behind the three signals. Defaults are the live report's."""
    surv_n: int = 40            # survival test: min n
    surv_off: float = 0.04      # survival test: min distance of pct from 50%
    surv_half: float = 0.02     # survival test: each hold-out half leans the same way by at least this
    surv_agree: float = 0.6     # survival test: share of seasons on the same side of 50%
    cond_n: int = 10            # min n for a side conditional (feeds situational z and breadth)
    side_breadth_z: float = 0.5  # |adj z| for a side conditional to count toward breadth
    total_n: int = 10           # min n for a total-read combination
    total_top: int = 25         # total-read rows summed into situational z / counted for breadth
    total_breadth_z: float = 1.0  # |z| for a total-read row to count toward breadth


DEFAULT = Params()


class Pop:
    """Outcome arrays for a population of rows; stats for boolean masks over it."""

    def __init__(self, result, seasons, win, loss, split, prm=None):
        self.prm = prm or DEFAULT
        r = np.asarray(result, dtype=object)
        self.w = (r == win)
        self.l = (r == loss)
        self.p = (r == "push")
        self.season = np.asarray(seasons, dtype=int)
        self.h1 = self.season <= split  # hold-out halves: first..split, split+1..last
        self.seasons = np.unique(self.season)

    def rec(self, m):
        return int((self.w & m).sum()), int((self.l & m).sum()), int((self.p & m).sum())

    def stats(self, m, base_pct=0.5):
        w, l, p = self.rec(m)
        n = w + l
        out = {"w": w, "l": l, "p": p, "n": n, "pct": w / n if n else np.nan}
        if n:
            out["z"] = (out["pct"] - 0.5) / math.sqrt(0.25 / n)
            b = min(max(base_pct, 0.01), 0.99)
            out["zadj"] = (out["pct"] - b) / math.sqrt(b * (1 - b) / n)
        else:
            out["z"] = out["zadj"] = 0.0
        for k, hm in (("h1", m & self.h1), ("h2", m & ~self.h1)):
            hw, hl, hp = self.rec(hm)
            out[k] = (hw, hl, hp)
            out[k + "_pct"] = hw / (hw + hl) if hw + hl else np.nan
        agree = tot = 0
        for s in self.seasons:
            sm = m & (self.season == s)
            sw, sl = int((self.w & sm).sum()), int((self.l & sm).sum())
            if sw + sl == 0:
                continue
            tot += 1
            sp = sw / (sw + sl)
            if n and ((sp > 0.5 and out["pct"] > 0.5) or (sp < 0.5 and out["pct"] < 0.5)):
                agree += 1
        out["agree"], out["seasons"] = agree, tot
        out["survives"] = survives(out, self.prm)
        return out


def survives(s, prm=None):
    prm = prm or DEFAULT
    if s["n"] < prm.surv_n or abs(s["pct"] - 0.5) < prm.surv_off or not s["seasons"]:
        return False
    d = np.sign(s["pct"] - 0.5)
    for k in ("h1_pct", "h2_pct"):
        if np.isnan(s[k]) or d * (s[k] - 0.5) < prm.surv_half:
            return False
    return s["agree"] / s["seasons"] >= prm.surv_agree


def halves_agree(s, base=0.5):
    d = np.sign(s["pct"] - base)
    return bool(d != 0 and all(not np.isnan(s[k]) and np.sign(s[k] - base) == d for k in ("h1_pct", "h2_pct")))


class Context:
    def __init__(self, tg, gm, season, week, window, only_unplayed, exclude=(), params=None):
        self.prm = params or DEFAULT
        self.season, self.week, self.window = season, week, window
        self.lo, self.hi = max(1, week - window), min(18, week + window)
        self.exclude = tuple(exclude)
        self.tg, self.gm = tg, gm
        hs = sorted(s for s in tg.season.unique() if s < season and s not in self.exclude)
        self.first_hist, self.last_hist = int(hs[0]), int(hs[-1])
        k = (len(hs) + 1) // 2
        self.split = int(hs[k - 1])
        h2 = [x for x in hs if x > self.split]

        hist = (tg.season < season) & ~tg.season.isin(self.exclude)
        win = hist & tg.week.between(self.lo, self.hi)
        self.H = tg[win].reset_index(drop=True)          # side history, in window
        self.HA = tg[hist].reset_index(drop=True)        # side history, all weeks
        self.HT = TR.eval_traits(self.H, TR.SIDE_ALL)
        self.HAT = TR.eval_traits(self.HA, TR.SIDE_ALL)
        self.P = Pop(self.H.ats, self.H.season, "cover", "miss", self.split, self.prm)
        self.PA = Pop(self.HA.ats, self.HA.season, "cover", "miss", self.split, self.prm)
        self.HA_inwin = self.HA.week.between(self.lo, self.hi).values

        ghist = (gm.season < season) & ~gm.season.isin(self.exclude) & gm.week.between(self.lo, self.hi)
        self.G = gm[ghist].reset_index(drop=True)
        self.GT = TR.eval_traits(self.G, TR.GAME_LIB)
        self.GP = Pop(self.G.ou, self.G.season, "over", "under", self.split, self.prm)

        cur = (tg.season == season) & (tg.week == week)
        gcur = (gm.season == season) & (gm.week == week)
        if only_unplayed:
            cur &= ~tg.played
            gcur &= gm.pts.isna()
        self.cur = tg[cur].reset_index(drop=True)
        self.curT = TR.eval_traits(self.cur, TR.SIDE_ALL)
        self.gcur = gm[gcur].sort_values(["gameday", "gametime", "game_id"]).reset_index(drop=True)
        self.gcurT = TR.eval_traits(self.gcur, TR.GAME_LIB)
        self.hist_label = f"{self.first_hist}–{str(self.last_hist)[2:]}" + (
            f" excl. {', '.join(map(str, self.exclude))}" if any(self.first_hist < x < self.last_hist for x in self.exclude) else "")
        self.halves = (f"{self.first_hist}–{str(self.split)[2:]}",
                       f"{h2[0]}–{str(h2[-1])[2:]}" if h2 else "—")

    # ---------- sweeps ----------

    def favorite_sweep(self):
        base = self.H.fav.values
        rows = []
        for name, group, _ in TR.SIDE_ALL:
            if name in TR.SWEEP_EXCLUDE:
                continue
            m = base & self.HT[name].values
            s = self.P.stats(m)
            if s["n"] < min(20, self.prm.surv_n):
                continue
            rows.append({"cut": name, "group": group, **s})
        return self.P.stats(base), pd.DataFrame(rows)

    def over_sweep(self):
        base = np.ones(len(self.G), bool)
        rows = []
        lib = [t for t in TR.GAME_LIB if t[0] not in TR.GAME_SWEEP_EXCLUDE]
        for name, group, _ in lib:
            s = self.GP.stats(self.GT[name].values)
            if s["n"] < min(20, self.prm.surv_n):
                continue
            rows.append({"cut": name, "group": group, **s})
        pairs = []
        for (a, _, _), (b, _, _) in itertools.combinations(lib, 2):
            m = self.GT[a].values & self.GT[b].values
            if m.sum() < self.prm.surv_n:
                continue
            s = self.GP.stats(m)
            if s["survives"] and s["pct"] > 0.5:
                pairs.append({"cut": f"{a}, {b}", "a": a, "b": b, **s})
        pairs = pd.DataFrame(pairs)
        if len(pairs):
            pairs = pairs.sort_values("z", ascending=False).reset_index(drop=True)
        return self.GP.stats(base), pd.DataFrame(rows), pairs

    def score_favorites(self, fav_cuts):
        surv = fav_cuts[fav_cuts.survives]
        out = []
        for i, r in self.cur.iterrows():
            if not r.fav:
                continue
            fr, ag, sc = [], [], 0.0
            for _, c in surv.iterrows():
                if self.curT.at[i, c.cut]:
                    sc += c.z
                    (fr if c.z > 0 else ag).append((c.cut, c.z))
            out.append({"game_id": r.game_id, "team": r.team, "line": r.line, "site": r.site, "opp": r.opp,
                        "score": sc, "for": fr, "against": ag})
        return pd.DataFrame(out)

    def score_overs(self, over_cuts, pairs):
        surv = over_cuts[over_cuts.survives]
        out = []
        for i, g in self.gcur.iterrows():
            ov, un, sc = [], [], 0.0
            for _, c in surv.iterrows():
                if self.gcurT.at[i, c.cut]:
                    sc += c.z
                    (ov if c.z > 0 else un).append((c.cut, c.z))
            if len(pairs):
                for _, c in pairs.iterrows():
                    if self.gcurT.at[i, c.a] and self.gcurT.at[i, c.b]:
                        sc += c.z
                        ov.append((f"{c.a} + {c.b}", c.z))
            out.append({"game_id": g.game_id, "score": sc, "over": ov, "under": un})
        return pd.DataFrame(out)

    # ---------- per-side read ----------

    def anchors(self, r):
        role = TR.role(r)
        bucket = TR.line_bucket(r.line)
        role_m = (np.sign(self.H.line.values) == np.sign(r.line)) & (self.H.site.values == r.site)
        slot_m = self.H.slot.values == r.slot
        out = [(role, role_m)]
        out.append((f"{r.slot} {role}", role_m & slot_m))
        if bucket:
            bm = TR.bucket_mask(self.H, r.line).values
            site_word = {"home": "home", "road": "road", "neutral": "neutral-site"}[r.site]
            out.append((f"{site_word} {bucket}", role_m & bm))
            out.append((f"{r.slot} {bucket}", slot_m & bm))
        uniq, seen = [], []
        for lab, m in out:
            if any((m == s).all() for s in seen):
                continue
            seen.append(m)
            uniq.append((lab, m))
        return uniq

    def side_read(self, i, full=True):
        r = self.cur.loc[i]
        anchors = self.anchors(r)
        anc = [{"cut": lab, **self.P.stats(m)} for lab, m in anchors]
        true_cond = [n for n, _, _ in TR.SIDE_COND if self.curT.at[i, n]]

        conds = []
        for (alab, am), a in zip(anchors, anc):
            for t in true_cond:
                m = am & self.HT[t].values
                s = self.P.stats(m, a["pct"])
                if s["n"] < self.prm.cond_n:
                    continue
                conds.append({"cut": f"{t}, {alab}", "trait": t, "anchor": alab, "anchor_pct": a["pct"], **s})
        conds = pd.DataFrame(conds)
        if len(conds):
            conds["absz"] = conds.z.abs()
            conds = conds.sort_values("absz", ascending=False).reset_index(drop=True)
        if not full:  # ranking inputs only
            return {"row": r, "anchors": anc, "conds": conds}

        pairs = []
        for (alab, am), a in zip(anchors, anc):
            for t1, t2 in itertools.combinations(true_cond, 2):
                m = am & self.HT[t1].values & self.HT[t2].values
                if m.sum() < 20:
                    continue
                s = self.P.stats(m, a["pct"])
                if s["n"] < 20:
                    continue
                pairs.append({"cut": f"{t1} + {t2}, {alab}", "t": (t1, t2), "anchor": alab, "am": am,
                              "agree": halves_agree(s, a["pct"]), **{k: v for k, v in s.items() if k != "agree"},
                              "season_agree": s["agree"]})
        pairs = pd.DataFrame(pairs)
        triples = pd.DataFrame()
        if len(pairs):
            pairs["absz"] = pairs.zadj.abs()
            pairs = pairs.sort_values("absz", ascending=False).reset_index(drop=True)
            tri = []
            for _, p in pairs.head(10).iterrows():
                a_pct = next(a["pct"] for a in anc if a["cut"] == p.anchor)
                for t3 in true_cond:
                    if t3 in p.t:
                        continue
                    m = p.am & self.HT[p.t[0]].values & self.HT[p.t[1]].values & self.HT[t3].values
                    if m.sum() < 15:
                        continue
                    s = self.P.stats(m, a_pct)
                    if s["n"] < 15:
                        continue
                    key = tuple(sorted(p.t + (t3,))) + (p.anchor,)
                    tri.append({"cut": f"{p.t[0]} + {p.t[1]} + {t3}, {p.anchor}", "key": key,
                                "agree": halves_agree(s, a_pct), **{k: v for k, v in s.items() if k != "agree"}})
            if tri:
                triples = pd.DataFrame(tri).drop_duplicates("key")
                triples["absz"] = triples.zadj.abs()
                triples = triples.sort_values("absz", ascending=False).reset_index(drop=True)

        return {"row": r, "anchors": anc, "conds": conds, "pairs": pairs, "triples": triples,
                "true_cond": true_cond, "chains": self.chains(i), "stack": self.stack(i, anchors, true_cond)}

    def situational(self, read):
        c = read["conds"]
        if not len(c):
            return 0.0, 0, 0
        return float(c.zadj.sum()), int((c.zadj >= self.prm.side_breadth_z).sum()), int((c.zadj <= -self.prm.side_breadth_z).sum())

    # ---------- prior-game chain ----------

    def chains(self, i):
        r = self.cur.loc[i]
        d = self.HA
        if not r.has_last:
            return None
        role_m = (np.sign(d.line.values) == np.sign(r.line)) & (d.site.values == r.site)
        bm = TR.bucket_mask(d, r.line).values if TR.line_bucket(r.line) else np.ones(len(d), bool)
        last_role = f"{r.last_site} {'favorite' if r.last_line < 0 else 'dog'}"
        lb_lab, lb = TR.chain_line_bucket(r.last_line)
        if lb:
            lo, hi, sg = lb
            al = d.last_line.abs()
            lbm = ((np.sign(d.last_line) == sg) & (al >= lo) & (al <= hi)).values
        else:
            lbm = np.ones(len(d), bool)
        rest_lab = "short rest" if r.rest <= 5 else ("long rest" if r.rest >= 9 else "normal rest")
        restm = (d.rest <= 5).values if r.rest <= 5 else ((d.rest >= 9).values if r.rest >= 9 else d.rest.between(6, 8).values)
        if r.bye_next:
            nxt_lab, nxtm = "bye next week", d.bye_next.values
        else:
            nxt_lab = f"next game {r.next_site}"
            nxtm = (d.next_site == r.next_site).values & ~d.bye_next.values
        layers = [
            (f"last game: {last_role}",
             ((d.last_site == r.last_site) & (np.sign(d.last_line) == np.sign(r.last_line))).values),
            (lb_lab or "last line n/a", lbm),
            ("last opponent division" if r.last_div == True else "last opponent non-division",  # noqa: E712
             (d.last_div == (r.last_div == True)).values),  # noqa: E712
            ("won SU" if r.last_margin > 0 else ("lost SU" if r.last_margin < 0 else "tied"),
             (np.sign(d.last_margin) == np.sign(r.last_margin)).values),
            ({"cover": "covered", "miss": "missed ATS", "push": "pushed"}.get(r.last_ats, "ATS n/a"),
             (d.last_ats == r.last_ats).values),
            ("this game division" if r["div"] else "this game non-division", (d["div"] == r["div"]).values),
            (rest_lab, restm),
            (nxt_lab, nxtm),
        ]
        bucket = TR.line_bucket(r.line)
        site_word = {"home": "home", "road": "road", "neutral": "neutral-site"}[r.site]
        role_lab = TR.role(r)
        out = {}
        for key, l0lab, l0 in (("A", f"{site_word} {bucket} (all weeks)" if bucket else f"{role_lab} (all weeks)", role_m & bm),
                               ("B", f"{role_lab} (all weeks)", role_m)):
            rows, m = [], l0 & d.has_last.values
            m0 = l0.copy()
            rows.append(self._chain_row("L0", l0lab, m0))
            m = m0
            for k, (lab, lm) in enumerate(layers, 1):
                m = m & lm
                rows.append(self._chain_row(f"L{k}", "+ " + lab, m))
                if rows[-1]["n"] < 5:
                    break
            out[key] = rows
        # drop-one on chain A through L6 (or as deep as it went)
        depth = min(6, len(out["A"]) - 1)
        full = role_m & bm
        for _, lm in layers[:depth]:
            full = full & lm
        drops = []
        for k in range(depth):
            m = role_m & bm
            for j, (_, lm) in enumerate(layers[:depth]):
                if j != k:
                    m = m & lm
            drops.append(self._chain_row("", f"without '{layers[k][0]}'", m))
        m = role_m.copy()
        for _, lm in layers[:depth]:
            m = m & lm
        drops.append(self._chain_row("", "without this week's line bucket", m))
        out["drops"] = drops
        return out

    def _chain_row(self, layer, lab, m):
        s = self.PA.stats(m)
        sw = self.PA.stats(m & self.HA_inwin)
        return {"layer": layer, "cut": lab, **s, "agree_halves": halves_agree(s) if s["n"] else False,
                "win": (sw["w"], sw["l"], sw["p"], sw["pct"])}

    # ---------- stack ----------

    def stack(self, i, anchors, true_cond):
        lab, m = anchors[-1]
        for alab, am in reversed(anchors):
            if self.P.stats(am)["n"] >= 10:
                lab, m = alab, am
                break
        used = []
        cur = m.copy()
        while True:
            best = None
            for t in true_cond:
                if t in used:
                    continue
                nm = cur & self.HT[t].values
                if nm.sum() == cur.sum():
                    continue
                s = self.P.stats(nm)
                if s["n"] < 10:
                    continue
                d = abs(s["pct"] - 0.5)
                if best is None or d > best[0]:
                    best = (d, t, nm)
            if best is None:
                break
            used.append(best[1])
            cur = best[2]
        s = self.P.stats(cur)
        return {"anchor": lab, "traits": used, "stats": s, "not_added": [t for t in true_cond if t not in used]}

    # ---------- per-game total read ----------

    def total_read(self, j):
        g = self.gcur.loc[j]
        tl = g.total_line
        base = [n for n, _, _ in TR.GAME_LIB if self.gcurT.at[j, n] and n not in (
            "total ≤39", "total 39.5–43", "total 43.5–46", "total 46.5–49", "total 49.5–52", "total ≥52.5")]
        f = math.floor(tl)
        bands = {f"total {f - 2}–{f + 2}": self.G.total_line.between(f - 2, f + 2).values,
                 f"total ≥{f - 2}": (self.G.total_line >= f - 2).values,
                 f"total ≥{f}": (self.G.total_line >= f).values}
        masks = {n: self.GT[n].values for n in base}
        rows = []
        for k in (1, 2, 3):
            for combo in itertools.combinations(base, k):
                m = np.logical_and.reduce([masks[c] for c in combo])
                if m.sum() < self.prm.total_n:
                    continue
                s = self.GP.stats(m)
                if s["n"] >= self.prm.total_n:
                    rows.append({"cut": ", ".join(combo), **s})
                for bl, bmask in bands.items():
                    if k == 3:
                        continue
                    mm = m & bmask
                    if mm.sum() < self.prm.total_n:
                        continue
                    s = self.GP.stats(mm)
                    if s["n"] >= self.prm.total_n:
                        rows.append({"cut": ", ".join(combo) + ", " + bl, **s})
        rows = pd.DataFrame(rows)
        if len(rows):
            rows["absz"] = rows.z.abs()
            rows = rows.drop_duplicates(["w", "l", "p", "n"]).sort_values("absz", ascending=False).reset_index(drop=True)
        return rows

    # ---------- combined ranking ----------

    def candidates(self, side_reads, fav_scores, over_scores, total_reads, top_total=None):
        top_total = top_total or self.prm.total_top
        """Every side and both total directions per game, with raw and standardized signals."""
        fs = {(r.game_id, r.team): r.score for r in fav_scores.itertuples()} if len(fav_scores) else {}
        os_ = {r.game_id: r.score for r in over_scores.itertuples()} if len(over_scores) else {}
        sides = []
        for i, rd in side_reads.items():
            r = rd["row"]
            sit, fr, ag = self.situational(rd)
            if r.fav:
                sw = fs.get((r.game_id, r.team), 0.0)
            else:
                opp = self.cur[(self.cur.game_id == r.game_id) & (self.cur.team != r.team)]
                sw = -fs.get((r.game_id, opp.team.iat[0]), 0.0) if len(opp) else 0.0
            sides.append({"game_id": r.game_id, "play": f"{r.team} {fmt_line(r.line)}", "sit": sit, "sweep": sw,
                          "for": fr, "against": ag, "kind": "side", "team": r.team, "line": r.line,
                          "fav": bool(r.fav), "site": r.site})
        tots = []
        for j, rows in total_reads.items():
            g = self.gcur.loc[j]
            top = rows.head(top_total) if len(rows) else rows
            zsum = float(top.z.sum()) if len(top) else 0.0
            nov = int((top.z >= self.prm.total_breadth_z).sum()) if len(top) else 0
            nun = int((top.z <= -self.prm.total_breadth_z).sum()) if len(top) else 0
            sw = os_.get(g.game_id, 0.0)
            for d, sgn in (("over", 1), ("under", -1)):
                tots.append({"game_id": g.game_id, "play": f"{g.away} at {g.home} {d} {g.total_line:g}",
                             "sit": sgn * zsum, "sweep": sgn * sw, "for": nov if sgn > 0 else nun,
                             "against": nun if sgn > 0 else nov, "kind": "total", "dir": d,
                             "total_line": g.total_line})
        out = []
        for rows in (sides, tots):
            df = pd.DataFrame(rows)
            if not len(df):
                continue
            df["net"] = df["for"] - df["against"]
            for c in ("sit", "sweep", "net"):
                sd = df[c].std(ddof=0)
                df[c + "_s"] = (df[c] - df[c].mean()) / sd if sd > 0 else 0.0
            df["strength"] = (df.sit_s + df.sweep_s) / 2
            df["breadth"] = df.net_s
            df["score"] = (df.strength + df.breadth) / 2
            out.append(df)
        return out

    def rank(self, *args, **kw):
        out = [df.sort_values("score", ascending=False).drop_duplicates("game_id")
               for df in self.candidates(*args, **kw)]
        return pd.concat(out).sort_values("score", ascending=False).reset_index(drop=True)


def fmt_line(x):
    if pd.isna(x):
        return "n/a"
    if x == 0:
        return "PK"
    return f"{'+' if x > 0 else '−'}{abs(x):.1f}"
