"""`ti daystats`: L0 -> per-day sufficient statistics (`data/editions/<edition>/<city>/day_stats.parquet`).

Why a separate stage: the city values are ratios of sums over days, and the bootstrap over days
(docs/03 §6) needs the per-day components. L1 (`ti aggregate`) pools the days already, so it cannot
give them. This is the only stage of M3 that reads L0; `ti gate` then runs from `day_stats` +
`reports/` + `data/editions/` alone (e.g. in a session without `data/obs/`).

Long format, one row per (date, mode, kind, key); columns not used by a kind are NaN:

| kind      | key                      | columns                                                            |
|-----------|--------------------------|--------------------------------------------------------------------|
| `band`    | all_day/am_peak/...      | dist_m, time_s, n, pu_*, hw_n, hw_sum, hw_sum2, shw_sum, shw_sum2  |
| `hour`    | h06 ... h21              | dist_m, time_s, n                                                  |
| `line`    | route_short_name         | as `band` (all_day cell only; bus and tram, not street)           |
|           |                          | sc_dist_m, sc_time_s, sc_sched_s: rows with a scheduled pass time  |
| `w3`      | am_peak / pm_peak        | w3_t_s (observed time), w3_exp_s (time at reference speed), n      |
| `w3_hour` | h06 ... h21              | as `w3`, per hour (week grid, docs/03 §4.6; ADR-0008)              |
| `spacing` | lt300 / 300_500 / ge500  | dist_m, time_s, n of all_day rows by segment length class (W1)     |
| `w12`     | band from `service.band` | value (departures/hour, median over stops), n (stops)              |
| `w12_pop` | band from `service_coverage.band` | value (share of residents near a frequent stop, ADR-0008), n (stops) |
| `coverage`| am_peak/midday/...       | value (share of the band's hours recorded; mode `street`)          |

Mode groups: `street` = bus + tram (docs/03 §1), `bus`, `tram`. Reference day: WEEKDAY minus public
holidays and school breaks, inside the city polygon (W0), only `seg_status == ok` (already in L0).

W3 reference speeds pool the reference days handed to `compute`; `run(..., valid_only=...)` restricts
those days to the ones `ti gate` accepted (second pass), so days flagged anomalous do not set the
reference. The W3 penalty is `ΣT_observed / ΣT_expected - 1` with `T_expected = L / v_ref(segment)`;
per-day sums add up to the same ratio as `metrics_reference.peak_penalty_pct` on the pooled days.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import aggregate
from .config import holidays, metrics_cfg, school_breaks
from .paths import DATA, REPORTS, mr

MODE_GROUPS = {"street": ("bus", "tram"), "bus": ("bus",), "tram": ("tram",)}
COLS = ["dist_m", "time_s", "n", "pu_n", "pu_early", "pu_on", "pu_late", "pu_vlate",
        "hw_n", "hw_sum", "hw_sum2", "shw_sum", "shw_sum2", "w3_t_s", "w3_exp_s", "value",
        "sc_dist_m", "sc_time_s", "sc_sched_s"]
KEYS = ["date", "mode", "kind", "key"]


# Only these L0 columns are read: a full-width load of a big city (Warszawa, Rzym) peaked at the
# 16 GB of a GitHub runner and got OOM-killed (docs/progress.md, 2026-10-06).
USED_COLUMNS = ["service_date", "day_type", "in_area", "mode", "route_short_name", "seg_id", "hour", "seg_dist_m", "seg_time_s", "sched_pass_time_s",
                "delay_s", "is_first_stop", "headway_s", "sched_headway_s", "headway_spans_outage"]


def day_stats_path(city: str, edition: str):
    return DATA / "editions" / edition / city / "day_stats.parquet"


def _usable(df: pd.DataFrame) -> pd.DataFrame:
    return df[(df.seg_time_s > 0) & (df.seg_dist_m > 0)]


def _component_frame(rows: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    """Per-group sums of the speed, W10 and W11 components (config-driven thresholds)."""
    cfg = metrics_cfg()
    pu, reg = cfg["punctuality"], cfg["regularity"]
    on_lo, on_hi = pu["on_time_s"]
    r = _usable(rows)
    d = r.delay_s.astype(float)
    counted = d.notna()
    if pu["exclude_first_stop"]:
        counted &= ~r.is_first_stop.astype(bool)
    h, sh = r.headway_s.astype(float), r.sched_headway_s.astype(float)
    counted &= sh.isna() | (sh > cfg["punctuality_scope"]["min_sched_headway_s"])  # W10: infrequent only (ADR-0008)
    sct = r.sched_pass_time_s.astype(float)
    sc_ok = sct.notna() & (sct > 0)
    hw_ok = (sh < reg["frequent_headway_s"]) & (~r.headway_spans_outage.astype(bool)) & h.notna() & sh.notna() & (h > 0) & (sh > 0)
    work = pd.DataFrame({
        **{c: r[c].astype(str) if c != "hour" else r[c] for c in group_cols},
        "dist_m": r.seg_dist_m.astype(float), "time_s": r.seg_time_s.astype(float), "n": 1.0,
        "pu_n": counted.astype(float),
        "pu_early": (counted & (d < on_lo)).astype(float),
        "pu_on": (counted & (d >= on_lo) & (d <= on_hi)).astype(float),
        "pu_late": (counted & (d > on_hi) & (d <= pu["late_s"])).astype(float),
        "pu_vlate": (counted & (d > pu["late_s"])).astype(float),
        "hw_n": hw_ok.astype(float),
        "hw_sum": h.where(hw_ok, 0.0), "hw_sum2": (h ** 2).where(hw_ok, 0.0),
        "shw_sum": sh.where(hw_ok, 0.0), "shw_sum2": (sh ** 2).where(hw_ok, 0.0),
        # delay growth (docs/03 §4.7): rows with a scheduled pass time only
        "sc_dist_m": r.seg_dist_m.astype(float).where(sc_ok, 0.0), "sc_time_s": r.seg_time_s.astype(float).where(sc_ok, 0.0),
        "sc_sched_s": sct.where(sc_ok, 0.0),
    })
    return work.groupby(group_cols, observed=True, sort=True).sum().reset_index()


PEAK_BANDS = ("am_peak", "pm_peak")
HOURS = range(6, 22)


def spacing_labels(edges: list[float]) -> list[str]:
    """Labels of the stop-spacing classes (segment length, ADR-0008 #1): [300, 500] -> lt300, 300_500, ge500."""
    e = [int(x) for x in edges]
    return [f"lt{e[0]}", *[f"{a}_{b}" for a, b in zip(e, e[1:])], f"ge{e[-1]}"]


def spacing_class(dist_m: pd.Series, edges: list[float]) -> pd.Series:
    idx = np.searchsorted(np.asarray(edges, dtype=float), dist_m.to_numpy(dtype=float), side="right")
    return pd.Series(np.asarray(spacing_labels(edges))[idx], index=dist_m.index)


def w3_ref_sums(sub: pd.DataFrame) -> pd.DataFrame:
    """Per segment (str seg_id): reference-band sums Lr, Tr, nr and the row count in each peak band.
    All additive over days, so `run` can read one day at a time and still pool the reference over
    the whole window (summing these frames == computing them on the concatenated days)."""
    pk = metrics_cfg()["peak_penalty"]
    u = _usable(sub)
    band = u.band.astype(str)
    isref = band.isin(pk["ref_bands"])
    t = pd.DataFrame({
        "seg_id": u.seg_id.astype(str),
        "Lr": u.seg_dist_m.astype(float).where(isref, 0.0), "Tr": u.seg_time_s.astype(float).where(isref, 0.0),
        "nr": isref.astype(int), **{f"n_{b}": (band == b).astype(int) for b in PEAK_BANDS},
        **{f"n_h{h:02d}": (u.hour == h).astype(int) for h in HOURS},
    })
    return t.groupby("seg_id").sum()


def w3_pairs(sub: pd.DataFrame, band: str, state: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per-date (w3_t_s, w3_exp_s, n) for `band`, reference speed per segment from the pooled
    reference bands (same definition and thresholds as `mr.peak_penalty_pct`). `state`
    (`w3_ref_sums` over the whole window) replaces the pooling over `sub` when `sub` is one day."""
    pk = metrics_cfg()["peak_penalty"]
    min_n = pk["min_obs_per_segment"]
    u = _usable(sub)
    target = u[u.band.astype(str) == band]
    if target.empty:
        return pd.DataFrame(columns=["service_date", "w3_t_s", "w3_exp_s", "n"])
    if state is None:
        state = w3_ref_sums(sub)
    ref = state[(state.nr >= min_n) & (state[f"n_{band}"] >= min_n)]
    vref = (ref.Lr / ref.Tr).rename("vref")
    p = target.assign(seg_id=target.seg_id.astype(str)).merge(vref, left_on="seg_id", right_index=True)
    if p.empty:
        return pd.DataFrame(columns=["service_date", "w3_t_s", "w3_exp_s", "n"])
    p = p.assign(service_date=p.service_date.astype(str), exp=p.seg_dist_m.astype(float) / p.vref)
    g = p.groupby("service_date").agg(w3_t_s=("seg_time_s", "sum"), w3_exp_s=("exp", "sum"), n=("seg_time_s", "size"))
    g["w3_t_s"] = g.w3_t_s.astype(float)
    return g.reset_index()


def w3_hour_pairs(sub: pd.DataFrame, state: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per (date, hour h06-h21) W3 sums, paired like `w3_pairs`: a segment counts in an hour only
    when it has >= `min_obs_per_segment` rows in the reference bands and in that hour over the window."""
    min_n = metrics_cfg()["peak_penalty"]["min_obs_per_segment"]
    u = _usable(sub)
    u = u[u.hour.between(HOURS.start, HOURS.stop - 1).fillna(False)]
    cols = ["service_date", "key", "w3_t_s", "w3_exp_s", "n"]
    if u.empty:
        return pd.DataFrame(columns=cols)
    if state is None:
        state = w3_ref_sums(sub)
    ref = state[state.nr >= min_n]
    hcols = [f"n_h{h:02d}" for h in HOURS]
    ok = ref[hcols].stack()
    ok = ok[ok >= min_n].reset_index()
    ok.columns = ["seg_id", "key", "_n"]
    ok["key"] = ok.key.str[2:]
    ok = ok.merge((ref.Lr / ref.Tr).rename("vref"), left_on="seg_id", right_index=True)
    p = u.assign(seg_id=u.seg_id.astype(str), key=u.hour.astype(int).map(lambda h: f"h{h:02d}"))
    p = p.merge(ok[["seg_id", "key", "vref"]], on=["seg_id", "key"])
    if p.empty:
        return pd.DataFrame(columns=cols)
    p = p.assign(service_date=p.service_date.astype(str), exp=p.seg_dist_m.astype(float) / p.vref)
    g = p.groupby(["service_date", "key"]).agg(w3_t_s=("seg_time_s", "sum"), w3_exp_s=("exp", "sum"), n=("seg_time_s", "size"))
    g["w3_t_s"] = g.w3_t_s.astype(float)
    return g.reset_index()


def band_coverage(l0_raw_day: pd.DataFrame) -> dict[str, float]:
    """Share of each named band's hours that the recording covers (docs/03 §6 day gate). An hour
    counts as recorded when it holds >= `inventory.hour_covered_min_share` of the day's `ok` rows:
    the same approximation the M0 inventory used (`scripts/m0_inventory.py`)."""
    cfg = metrics_cfg()
    min_share = cfg["inventory"]["hour_covered_min_share"]
    hours = pd.to_numeric(l0_raw_day.hour, errors="coerce").dropna().astype(int)
    share = hours.value_counts(normalize=True) if len(hours) else pd.Series(dtype=float)
    recorded = {int(h) for h in share[share >= min_share].index}
    out = {}
    for band in ("am_peak", "midday", "pm_peak", "evening"):
        hrs = cfg["bands"][band]
        out[band] = len(recorded & set(hrs)) / len(hrs)
    return out


def compute(l0: pd.DataFrame, coverage_by_date: dict[str, dict[str, float]] | None = None,
            w12_by_date: dict[str, dict[str, tuple[float, int]]] | None = None,
            w3_state: dict[str, pd.DataFrame] | None = None) -> pd.DataFrame:
    """`l0`: reference-day L0 of one city (WEEKDAY, in_area, bus/tram). Returns the long table.
    `w3_state` ({mode group: `w3_ref_sums` over the window}) is given when `l0` is a single day."""
    cfg = metrics_cfg()
    parts: list[pd.DataFrame] = []
    if l0.empty:
        l0 = l0.iloc[0:0]
        groups = {}
    else:
        l0 = l0.assign(service_date=l0.service_date.astype(str))
        groups = MODE_GROUPS
    for mode, modes in groups.items():
        sub = l0[l0["mode"].astype(str).isin(modes)]
        if sub.empty:
            continue
        b = aggregate.expand_bands(sub)
        band = _component_frame(b, ["service_date", "cell_band"]).rename(columns={"service_date": "date", "cell_band": "key"})
        band["kind"] = "band"
        parts.append(band.assign(mode=mode))

        hourly = sub[sub.hour.between(6, 21).fillna(False)]
        if len(hourly):
            hr = _component_frame(hourly, ["service_date", "hour"])[["service_date", "hour", "dist_m", "time_s", "n"]]
            hr = hr.rename(columns={"service_date": "date"})
            hr["key"] = hr.pop("hour").map(lambda h: f"h{int(h):02d}")
            parts.append(hr.assign(mode=mode, kind="hour"))

        allday = b[b.cell_band == "all_day"]
        if len(allday):
            edges = cfg["stop_spacing_classes_m"]
            sp = _component_frame(allday.assign(spacing=spacing_class(allday.seg_dist_m.astype(float), edges)), ["service_date", "spacing"])
            sp = sp[["service_date", "spacing", "dist_m", "time_s", "n"]].rename(columns={"service_date": "date", "spacing": "key"})
            parts.append(sp.assign(mode=mode, kind="spacing"))

        wh = w3_hour_pairs(sub, None if w3_state is None else w3_state[mode])
        if len(wh):
            parts.append(wh.rename(columns={"service_date": "date"}).assign(mode=mode, kind="w3_hour"))

        if mode != "street":
            if len(allday):
                ln = _component_frame(allday, ["service_date", "route_short_name"]).rename(columns={"service_date": "date", "route_short_name": "key"})
                parts.append(ln.assign(mode=mode, kind="line"))

        for pb in PEAK_BANDS:
            w3 = w3_pairs(sub, pb, None if w3_state is None else w3_state[mode])
            if len(w3):
                parts.append(w3.rename(columns={"service_date": "date"}).assign(mode=mode, kind="w3", key=pb))

    for date, per_mode in (w12_by_date or {}).items():
        for mode, (v, n_stops, share) in per_mode.items():
            if v == v:
                parts.append(pd.DataFrame([{"date": date, "mode": mode, "kind": "w12", "key": cfg["service"]["band"], "value": float(v), "n": float(n_stops)}]))
            if share is not None and share == share:
                parts.append(pd.DataFrame([{"date": date, "mode": mode, "kind": "w12_pop", "key": cfg["service_coverage"]["band"], "value": float(share), "n": float(n_stops)}]))
    for date, cov in (coverage_by_date or {}).items():
        for band, share in cov.items():
            parts.append(pd.DataFrame([{"date": date, "mode": "street", "kind": "coverage", "key": band, "value": float(share)}]))

    if not parts:
        return pd.DataFrame(columns=KEYS + COLS)
    out = pd.concat(parts, ignore_index=True)
    for c in COLS:
        if c not in out:
            out[c] = np.nan
    return out[KEYS + COLS].sort_values(KEYS, kind="stable").reset_index(drop=True)


def load(city: str, edition: str) -> pd.DataFrame | None:
    p = day_stats_path(city, edition)
    return pd.read_parquet(p) if p.exists() else None


def gate_view(ds: pd.DataFrame | None) -> dict[str, dict]:
    """Per-date view for `ti.gate`: recorded band coverage and daily city speed (`ΣL/ΣT`, W1)."""
    if ds is None or ds.empty:
        return {}
    out: dict[str, dict] = {}
    cov = ds[ds.kind == "coverage"]
    for date, g in cov.groupby("date"):
        out.setdefault(date, {})["band_coverage"] = dict(zip(g.key, g.value))
    sp = ds[(ds.kind == "band") & (ds["mode"] == "street") & (ds.key == "all_day")]
    for _, r in sp.iterrows():
        if r.time_s > 0:
            out.setdefault(r.date, {})["speed_kmh"] = float(r.dist_m / r.time_s * 3.6)
    return out


def valid_dates_from_gate(city: str, edition: str) -> set[str] | None:
    p = REPORTS.parent / "m3" / f"gate_days_{edition}.json"
    if not p.exists():
        return None
    doc = json.loads(p.read_text(encoding="utf-8"))
    return {d["date"] for d in doc.get(city, []) if d["valid"]}


def run(city: str, from_date: str, to_date: str, edition: str, valid_only: bool = False) -> str:
    from . import metrics as metrics_mod  # W12 needs static tables (data/static)

    obs_dir = DATA / "obs" / city
    holi, brk = holidays(city), school_breaks(city)
    only = valid_dates_from_gate(city, edition) if valid_only else None
    if valid_only and only is None:
        raise SystemExit("--valid-only: run `ti gate` first (reports/m3/gate_days_<edition>.json missing)")
    def load_day(f):
        return aggregate.apply_config_bands(pd.read_parquet(f, columns=USED_COLUMNS))

    def reference_rows(raw):
        return raw[(raw.day_type.astype(str) == "WEEKDAY") & raw.in_area & raw["mode"].astype(str).isin(("bus", "tram"))]

    # Two passes, one day in memory at a time: a whole window of a big city does not fit a runner
    # (docs/progress.md, 2026-10-06). Pass 1 pools the W3 reference sums, pass 2 computes each day.
    files, cov, sums = [], {}, {m: [] for m in MODE_GROUPS}
    for f in sorted(obs_dir.glob("*.parquet")) if obs_dir.exists() else []:
        date = f.stem
        if not (from_date <= date <= to_date) or date in holi or date in brk:
            continue
        raw = load_day(f)
        if raw.empty or not (raw.day_type.astype(str) == "WEEKDAY").any():
            continue
        cov[date] = band_coverage(raw)
        if only is not None and date not in only:
            continue
        ref = reference_rows(raw)
        if len(ref):
            files.append(f)
            for mode, modes in MODE_GROUPS.items():
                sub = ref[ref["mode"].astype(str).isin(modes)]
                if len(sub):
                    sums[mode].append(w3_ref_sums(sub))
    state = {m: pd.concat(s).groupby(level=0).sum() for m, s in sums.items() if s}
    per_file = [compute(reference_rows(load_day(f)), w3_state=state) for f in files]
    # A day's file can hold a few rows of a neighbouring service_date (trips past midnight); every
    # per-file column is a sum, so adding rows with the same key equals grouping the pooled days.
    days = (pd.concat(per_file, ignore_index=True).groupby(KEYS, sort=False).sum(min_count=1).reset_index()
            if per_file else pd.DataFrame(columns=KEYS + COLS))
    inside: dict = {}
    w12 = {f.stem: r for f in files if (r := metrics_mod.service_offer_day(city, f.stem, inside)) is not None}
    table = pd.concat([days, compute(pd.DataFrame(), cov, w12)], ignore_index=True)
    table = table[KEYS + COLS].sort_values(KEYS, kind="stable").reset_index(drop=True)
    out = day_stats_path(city, edition)
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_parquet(out, index=False)
    return str(out)
