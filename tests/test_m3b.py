"""M3b tests (ADR-0008): day gate static_not_valid, W10 scope, W3a, W1 spacing classes, week grid,
W7. Synthetic data only, no network."""
from __future__ import annotations

import pandas as pd
import pytest

import ti.gate as gate
import ti.sched as sched
from ti.config import metrics_cfg

CFG = metrics_cfg()


def _static(tmp_path, start="20261015", end="20261231", added=None):
    d = tmp_path / "sha"
    d.mkdir()
    pd.DataFrame({"service_id": ["wd", "wd", "sa"]}).assign(trip_id=["t1", "t2", "t3"]).to_parquet(d / "trips.parquet")
    pd.DataFrame({"service_id": ["wd", "sa"], "monday": ["1", "0"], "tuesday": ["1", "0"], "wednesday": ["1", "0"],
                  "thursday": ["1", "0"], "friday": ["1", "0"], "saturday": ["0", "1"], "sunday": ["0", "0"],
                  "start_date": [start, start], "end_date": [end, end]}).to_parquet(d / "calendar.parquet")
    cd = pd.DataFrame({"service_id": ["sa"], "date": [added], "exception_type": ["1"]}) if added else pd.DataFrame(columns=["service_id", "date", "exception_type"])
    cd.to_parquet(d / "calendar_dates.parquet")
    return "sha"


def test_active_trip_count_poznan_pattern(tmp_path, monkeypatch):
    """Poznan publishes the static 1-2 days before it takes effect: the static saved for 14.10 starts 15.10."""
    monkeypatch.setattr(sched, "STATIC_STORE", tmp_path)
    sha = _static(tmp_path)
    assert sched.active_trip_count(sha, "2026-10-14") == 0
    assert sched.active_trip_count(sha, "2026-10-15") == 2
    (tmp_path / "x").mkdir()
    monkeypatch.setattr(sched, "STATIC_STORE", tmp_path / "x")
    assert sched.active_trip_count(_static(tmp_path / "x", added="20261014"), "2026-10-14") == 1  # calendar_dates exception counts


def _rec(**kw):
    d = {"date": "2026-10-14", "ingest_status": "ok", "crossing_rate": 0.8, "ok_share": 0.7, "trips": 1000,
         "band_coverage": {b: 1.0 for b in gate.NAMED_BANDS}, "plausible": 1.0}
    d.update(kw)
    return d


def test_static_not_valid_gate():
    assert gate.first_failure("poznan", _rec(static_active_trips=0))[0] == "static_not_valid"
    assert gate.first_failure("poznan", _rec(static_active_trips=CFG["day_gate"]["min_active_static_trips"])) is None
    assert gate.first_failure("poznan", _rec()) is None  # older ingest records without the field are not checked
    ing = {("poznan", "2026-10-14"): {"status": "ok", "crossing_rate": 0.8, "ok_share": 0.7, "trips": 9, "static_active_trips": 0}}
    assert gate.day_record("poznan", "2026-10-14", ing, {})["static_active_trips"] == 0


def test_w10_counts_only_infrequent_service():
    from ti.paths import mr
    lim = CFG["punctuality_scope"]["min_sched_headway_s"]
    df = pd.DataFrame({"delay_s": [0.0, 0.0, 900.0], "is_first_stop": [False] * 3,
                       "sched_headway_s": [lim - 1, None, lim + 1]})
    p = mr.punctuality_shares(df, (-60, 180), 600, True, lim)
    assert p["n"] == 2 and p["on_time"] == 0.5  # the frequent row (headway <= limit) is W11's, not W10's


def test_w3_hour_matches_independent_pairing_and_spacing_adds_up():
    import numpy as np
    import ti.daystats as daystats
    import ti.edition as edition
    from test_m3_gate import _l0

    l0 = _l0(n_days=6)
    ds = daystats.compute(l0)
    min_n, ref_bands = CFG["peak_penalty"]["min_obs_per_segment"], CFG["peak_penalty"]["ref_bands"]
    u = l0[l0["mode"].isin(("bus", "tram"))]
    r0 = u[u.band.astype(str).isin(ref_bands)]
    ref = r0.groupby("seg_id").agg(L=("seg_dist_m", "sum"), T=("seg_time_s", "sum"), n=("seg_time_s", "size"))
    h = u[u.hour == 16]
    cnt = h.groupby("seg_id").size()
    keep = [s for s in ref.index if ref.n[s] >= min_n and cnt.get(s, 0) >= min_n]
    hk = h[h.seg_id.isin(keep)]
    exp = (hk.seg_dist_m / hk.seg_id.map(ref["L"] / ref["T"])).sum()
    got = ds[(ds["mode"] == "street") & (ds.kind == "w3_hour") & (ds.key == "h16")][["w3_t_s", "w3_exp_s"]].sum()
    assert got.w3_t_s == pytest.approx(hk.seg_time_s.sum()) and got.w3_exp_s == pytest.approx(exp)

    dates = sorted(l0.service_date.unique())
    allday = ds[(ds["mode"] == "street") & (ds.kind == "band") & (ds.key == "all_day")].dist_m.sum()
    assert ds[(ds["mode"] == "street") & (ds.kind == "spacing")].dist_m.sum() == pytest.approx(allday)
    sp = edition.speed_by_spacing(ds, dates, "street")
    assert list(sp) == daystats.spacing_labels(CFG["stop_spacing_classes_m"]) and sum(v["share_of_km"] for v in sp.values()) == pytest.approx(1, abs=0.01)

    pc = edition.peak_cost(ds, dates, "street")["pm_peak"]
    w3 = ds[(ds["mode"] == "street") & (ds.kind == "w3") & (ds.key == "pm_peak")]
    vh = (w3.w3_t_s.sum() - w3.w3_exp_s.sum()) / 3600 / w3.date.nunique()
    assert pc["vehicle_hours_lost_per_day"] == pytest.approx(vh, abs=0.05)
    assert pc["fleet_equivalent"] == pytest.approx(vh / len(CFG["bands"]["pm_peak"]), abs=0.05)
    assert np.isfinite(pc["fleet_equivalent"])


def test_spacing_class_edges():
    import ti.daystats as daystats
    c = daystats.spacing_class(pd.Series([299.9, 300.0, 499.0, 500.0]), [300, 500])
    assert list(c) == ["lt300", "300_500", "300_500", "ge500"]
