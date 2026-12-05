"""Network coverage and mode minimums from L1 (`segment_stats.parquet` + `segments.parquet`).

`network_coverage_share` = length of segments with quality `ok` / length of all segments in L1.
The denominator is every segment L1 has *any* observation for (its `all_day` row). L1 does not know
the scheduled network that was never observed, so this is an upper bound of the true coverage; it
is flagged as such in `quality.json`. A stricter denominator needs the same-day static
(`stop_times`), which `ti aggregate` does not carry.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import uncertainty
from .config import metrics_cfg
from .paths import DATA, mr

MODES = ("street", "bus", "tram")
BANDS = ("all_day", "am_peak", "midday", "pm_peak", "evening")
NOTE = ("Górne oszacowanie: mianownik to odcinki, na których L1 ma jakąkolwiek obserwację; "
        "sieć rozkładowa bez obserwacji nie jest liczona.")


def _modes_of(mode: str) -> tuple[str, ...]:
    return ("bus", "tram") if mode == "street" else (mode,)


def load_l1(city: str, edition: str) -> tuple[pd.DataFrame, pd.DataFrame] | None:
    d = DATA / "editions" / edition / city
    s, g = d / "segment_stats.parquet", d / "segments.parquet"
    if not (s.exists() and g.exists()):
        return None
    return pd.read_parquet(s), pd.read_parquet(g)


def predictability(stats: pd.DataFrame, key: str = "w7") -> dict | None:
    """W7 (docs/03 §4.5) from L1: length-weighted median of t_pq / t_p50 over segment x named band
    cells; same cells and value as `mr.predictability_ratio` on the pooled rows, with a bootstrap
    interval over cells and n_days = most days behind one cell. None for L1 files written before
    ADR-0008 (no t_pq column)."""
    if "t_pq" not in stats.columns:
        return None
    p = metrics_cfg()["predictability"]
    c = stats[stats.band.isin(BANDS[1:]) & (stats.n_obs >= p["min_obs_per_segment"])
              & (stats.length_m >= p["min_length_m"]) & (stats.t_p50 > 0)]
    if c.empty:
        return None
    r = c.t_pq / c.t_p50
    lo, hi = uncertainty.bootstrap_weighted_median(r.to_numpy(), c.length_m.to_numpy(), key)
    return {"value": round(float(mr.weighted_median(r, c.length_m)), 4), "n_cells": int(len(c)), "n_days": int(c.n_days.max()),
            "ci_low": lo, "ci_high": hi}


def compute(stats: pd.DataFrame, dim: pd.DataFrame, city: str = "") -> dict:
    """{mode: {"coverage": {band: share|None}, "n_routes", "n_ok_segments", "passes_mode_min"}}.
    Mode = `primary_mode` of the segment (the mode with most observations on it)."""
    mm = metrics_cfg()["mode_min"]
    length = stats[stats.band == "all_day"].set_index("seg_id").length_m.astype(float)
    pm = dim.set_index("seg_id").primary_mode.astype(str)
    out: dict = {}
    for mode in MODES:
        segs = pm.index[pm.isin(_modes_of(mode))]
        seg_len = length.reindex(segs).dropna()
        total = float(seg_len.sum())
        cov: dict[str, float | None] = {}
        for band in BANDS:
            b = stats[(stats.band == band) & (stats.seg_id.isin(seg_len.index))]
            ok_len = float(seg_len.reindex(b.loc[b.q == "ok", "seg_id"]).sum())
            cov[band] = round(ok_len / total, 4) if total > 0 else None
        ok_all = stats[(stats.band == "all_day") & (stats.q == "ok") & stats.seg_id.isin(seg_len.index)]
        routes: set[str] = set()
        for r in dim.loc[dim.seg_id.isin(segs), "routes"]:
            routes.update(str(x) for x in r)
        n_routes, n_ok = len(routes), int(len(ok_all))
        out[mode] = {"coverage": cov, "n_routes": n_routes, "n_ok_segments": n_ok,
                     "passes_mode_min": n_routes >= mm["routes"] and n_ok >= mm["segments"],
                     "predictability": predictability(stats[stats.seg_id.isin(seg_len.index)], f"{city}|predictability|{mode}")}
    return out


def for_city(city: str, edition: str) -> dict | None:
    l1 = load_l1(city, edition)
    return compute(*l1, city) if l1 else None


def path_hint(city: str, edition: str) -> Path:
    return DATA / "editions" / edition / city
