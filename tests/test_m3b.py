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


def test_w7_from_l1_equals_reference_on_pooled_rows():
    import ti.aggregate as aggregate
    import ti.coverage as coverage
    from ti.paths import mr
    from test_m3_gate import _l0

    l0 = _l0(n_days=6)
    p = CFG["predictability"]
    l0 = l0[l0.band.astype(str).isin(("am_peak", "midday", "pm_peak", "evening"))]
    ref, n = mr.predictability_ratio(l0.assign(seg_status="ok"), p["upper_q"], p["min_obs_per_segment"], p["min_length_m"])
    got = coverage.predictability(aggregate.build_segment_stats(l0))
    assert n > 0 and got["n_cells"] == n and got["value"] == pytest.approx(ref, abs=1e-4) and ref > 1
    assert got["ci_low"] <= got["value"] <= got["ci_high"] and got["n_days"] == 6


def test_w7_cell_bootstrap_and_ranking_entry():
    import numpy as np

    import ti.edition as edition
    import ti.uncertainty as unc
    from ti.paths import mr

    v, w = np.array([1.1, 1.2, 1.3, 1.4, 1.5]), np.array([100.0, 100.0, 100.0, 100.0, 100.0])
    assert mr.weighted_median(pd.Series(v), pd.Series(w)) == 1.3
    lo, hi = unc.bootstrap_weighted_median(v, w, "k")
    assert 1.1 <= lo <= 1.3 <= hi <= 1.5
    assert unc.bootstrap_weighted_median(v, w, "k") == (lo, hi)  # seeded
    assert unc.bootstrap_weighted_median(np.array([1.2]), np.array([1.0]), "k") == (None, None)
    c = {"l1": {"bus": {"predictability": {"value": 1.3, "ci_low": lo, "ci_high": hi, "n_cells": 5, "n_days": 3}}}}
    assert edition.predictability_value(c, "bus") == {"value": 1.3, "ci_low": lo, "ci_high": hi, "n_obs": 5, "n_days": 3}
    assert edition.predictability_value({"l1": None}, "bus") is None
    assert edition.ranking_id("predictability", "tram", "all_day") == "tram_predictability"


def test_w12_share_ranked_only_for_census_grid_countries():
    import ti.daystats as daystats
    import ti.edition as edition
    from ti.config import cities
    from test_m3_gate import _synthetic_results

    pl = next(c for c, v in cities().items() if v["country"] in CFG["service_coverage"]["ranked_countries"] and v["tier"] == "candidate")
    other = next(c for c, v in cities().items() if v["country"] not in CFG["service_coverage"]["ranked_countries"] and v["tier"] == "candidate")
    res = _synthetic_results({pl: "ranked", other: "ranked"})
    for c in res.values():
        w12 = {d: {"street": (float("nan"), 1, 0.6), "bus": (4.0, 10, 0.5)} for d in c["valid_dates"]}
        c["ds"] = pd.concat([c["ds"], daystats.compute(pd.DataFrame(), None, w12)], ignore_index=True)
        for m in c["l1"].values():
            m["predictability"] = {"value": 1.3, "ci_low": 1.25, "ci_high": 1.35, "n_cells": 50, "n_days": 8}
    rankings, _ = edition.build_rankings(res, "2026-pilot")
    edition.validate({"edition": "2026-pilot", "method_version": "m", "generated_at": "2026-12-05T00:00:00Z", "rankings": rankings, "excluded": []}, "ranking")
    svc = next(r for r in rankings if r["id"] == "street_service")
    assert [e["city"] for e in svc["entries"]] == [pl]  # GHSL city: share is information only
    man, _ = edition.build_manifest(res, "2026-pilot", "m", "2026-09-01", "2026-12-18", "2026-09-27", "2026-12-05T00:00:00Z")
    edition.validate(man, "edition_manifest")
    att = {m["city"]: m["attributions"][0].get("population_attribution") for m in man["cities"]}
    assert att[pl].startswith("Ludność: GUS") and att[other].startswith("Population:")  # from day_stats, not from a local grid file
    w7 = [r for r in rankings if r["dimension"] == "predictability"]
    assert w7 and all(r["uncertainty"]["method"].startswith("bootstrap po kom") and r["sort"] == "asc" for r in w7)


def test_population_grid_points_inside_polygon_and_positive():
    import importlib.util
    from pathlib import Path

    from shapely.geometry import box

    spec = importlib.util.spec_from_file_location("pg", Path(__file__).parents[1] / "scripts" / "population_grid.py")
    pg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pg)
    df = pd.DataFrame({"x": [19.45, 19.46, 19.47, 20.5], "y": [51.75, 51.76, 51.77, 51.75], "pop": [100, 0, -200, 50]})
    out = pg.to_points(df, "x", "y", 4326, box(19.4, 51.7, 19.5, 51.8))
    assert list(out.columns) == ["lon", "lat", "pop"]
    assert out["pop"].tolist() == [100.0]  # zero, nodata (<0) and outside dropped


def test_w12_population_share_and_ranking_value():
    import ti.daystats as daystats
    import ti.edition as edition
    from ti.paths import mr

    hours = CFG["bands"][CFG["service_coverage"]["band"]]
    need = CFG["service_coverage"]["min_departures_per_h"]
    dep = pd.DataFrame({"stop_id": ["A"] * need * len(hours) + ["B"] * len(hours),
                        "hour": [h for h in hours for _ in range(need)] + list(hours)})
    stops = pd.DataFrame({"stop_id": ["A", "B"], "x": [0.0, 5000.0], "y": [0.0, 0.0]})
    r = CFG["service_coverage"]["radius_m"]
    pop = pd.DataFrame({"x": [r - 1, r + 1, 5000.0], "y": [0.0, 0.0, 0.0], "pop": [30.0, 50.0, 20.0]})
    share, n = mr.service_population_share(dep, stops, pop, hours, r, need)
    assert n == 1 and share == pytest.approx(0.30)  # only A is frequent; B's resident is not covered

    band = CFG["service_coverage"]["band"]
    w12 = {f"2026-09-0{d}": {"street": (float("nan"), 1, s), "bus": (4.0, 10, s)} for d, s in ((8, 0.3), (9, 0.5), (10, 0.4))}
    ds = daystats.compute(pd.DataFrame(), None, w12)
    v = edition.dimension_value(ds, sorted(w12), "t", "service", "street", band)
    assert v["value"] == pytest.approx(40.0) and v["n_days"] == 3
    assert edition.dimension_value(ds, sorted(w12), "t", "service_dep", "bus", CFG["service"]["band"])["value"] == pytest.approx(4.0)


def test_delay_growth_per_line_and_worst_segment(tmp_path, monkeypatch):
    import ti.aggregate as aggregate
    import ti.coverage as coverage
    import ti.daystats as daystats
    import ti.edition as edition
    from test_m3_gate import _l0

    l0 = _l0(n_days=6)
    ds = daystats.compute(l0)
    dates = sorted(l0.service_date.unique())
    stats, dim = aggregate.build_segment_stats(l0), aggregate.build_segments_dim(l0)
    monkeypatch.setattr(coverage, "load_l1", lambda city, ed: (stats, dim))
    c = {"city": "t", "edition": "e", "ds": ds, "valid_dates": dates}
    rows = {(r[1], r[2]): dict(zip(edition.LINES_HEADER, r)) for r in edition.build_lines(c)}
    u = l0[(l0["mode"] == "bus") & (l0.route_short_name == "L0") & l0.hour.between(6, 21)]
    exp = (u.seg_time_s.sum() - u.sched_pass_time_s.sum()) / (u.seg_dist_m.sum() / 1000)
    row = rows[("bus", "L0")]
    assert row["delay_growth_s_per_km"] == pytest.approx(exp, abs=0.1)
    a = stats[(stats.band == "all_day") & (stats.q == "ok")].set_index("seg_id").delay_growth_s_per_km
    segs = dim[dim.routes.map(lambda r: "L0" in r) & (dim.primary_mode == "bus")].seg_id
    assert row["worst_seg_id"] == a.reindex(segs).idxmax()


def test_streets_match_and_summary():
    import geopandas as gpd
    from shapely.geometry import LineString

    import ti.streets as streets
    from ti.config import geometry_cfg

    c = geometry_cfg()["streets"]
    L = c["min_street_length_m"]  # matched length of `a` as stored in L1 (the geometry above only drives matching)
    segs = gpd.GeoDataFrame({"seg_id": ["a", "b", "c"]}, geometry=[LineString([(0, 0), (500, 0)]), LineString([(0, 300), (400, 300)]),
                                                                   LineString([(0, 0), (0, 300)])], crs=3857)
    ways = gpd.GeoDataFrame({"name": ["Main", "Main", "Side"]}, geometry=[LineString([(-10, 5), (260, 5)]), LineString([(250, 5), (600, 5)]),
                                                                          LineString([(0, 290), (100, 290)])], crs=3857)
    m = streets.match(segs, ways, c["buffer_m"], c["min_overlap_share"])
    assert m.to_dict() == {"a": "Main"}  # b: 'Side' covers only ~1/4 of it; c: crosses, no dominant name
    stats = pd.DataFrame({"seg_id": ["a", "a"], "band": ["all_day", "pm_peak"], "q": ["ok", "ok"], "sum_dist_m": [5000.0, 5000.0],
                          "sum_time_s": [3600.0, 7200.0], "length_m": [float(L), float(L)], "n_obs": [10, 10], "v_p50": [5.0, c["slower_than"]["walk_kmh"] - 1]})
    meta = pd.DataFrame({"from_name": ["X"], "to_name": ["Y"]}, index=["a"])
    s = streets.summarize(stats, m, meta)
    assert s["streets"]["all_day"][0] == {"name": "Main", "speed_kmh": 5.0, "length_m": L, "n_segments": 1, "n_obs": 10}
    s = streets.summarize(stats.assign(length_m=L - 1.0), m, meta)
    assert s["streets"]["all_day"] == []  # shorter than streets.min_street_length_m: not listed
    assert [x["seg_id"] for x in s["slower_than"]["walk"]] == ["a"] and s["slower_than"]["walk"][0]["street"] == "Main"
