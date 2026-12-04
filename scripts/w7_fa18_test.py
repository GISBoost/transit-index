"""W7 damping test (ADR-0008 #6, docs/03 §4.5): does FA-18 (segments < 2 km/h labelled `stationary`
and dropped) change the city ranking of predictability (P85(T)/P50(T))?

Variant A = Transit Index rows (`seg_status == ok`); variant B = A + `stationary` rows, i.e. the
segments FA-18 removes put back. docs/12 found FA-18 to be the cause of the damped day-to-day
amplitude (interpolation itself reproduces speed changes 1:1), so B is the undamped reference.
Scope as L0: same-day static, both stops in the city polygon, bus+tram, weekday hours 06-21.

    py scripts/w7_fa18_test.py --dates 2026-11-24 2026-11-25 2026-11-26 [--cities lodz ...] [--out reports/m3b]

Downloads tidy + static per city-day to a temp dir (deleted after); writes <out>/w7_fa18.csv.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ti import static_store  # noqa: E402
from ti.config import candidate_cities, metrics_cfg  # noqa: E402
from ti.paths import fx, mr  # noqa: E402

COLS = ["route_id", "from_stop_id", "stop_id", "seg_status", "seg_time_s", "seg_dist_m", "obs_local", "day_type"]


def city_day(city: str, date: str, tmp: Path) -> pd.DataFrame | None:
    st, td = tmp / "s.zip", tmp / "t.csv.gz"
    if fx.fetch(fx.candidate_urls(city, date, "static"), st) == "missing" or fx.fetch(fx.candidate_urls(city, date, "tidy"), td) == "missing":
        return None
    mode_of, inside = static_store.load(static_store.store(st), city)
    t = pd.read_csv(td, usecols=COLS, dtype={"route_id": str, "from_stop_id": str, "stop_id": str}, low_memory=False)
    t = t[t.seg_status.isin(("ok", "stationary")) & (t.day_type == "WEEKDAY") & t.from_stop_id.isin(inside) & t.stop_id.isin(inside)
          & t.route_id.map(mode_of).isin(("bus", "tram")) & (t.seg_time_s > 0) & (t.seg_dist_m > 0)]
    hour = mr.hour_from_obs_local(t.obs_local)
    t = t.assign(hour=hour, seg_id=t.from_stop_id + ">" + t.stop_id)
    t = t[t.hour.between(6, 21)]
    return t.assign(band=t.hour.map(lambda h: mr.band_of_hour(int(h))))[["seg_id", "band", "seg_status", "seg_time_s", "seg_dist_m"]]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dates", nargs="+", required=True)
    ap.add_argument("--cities", nargs="*")
    ap.add_argument("--out", type=Path, default=ROOT / "reports" / "m3b")
    a = ap.parse_args()
    p = metrics_cfg()["predictability"]
    rows = []
    for city in a.cities or candidate_cities():
        frames = []
        for date in a.dates:
            d = None
            for attempt in range(3):  # release downloads fail now and then (SSL resets)
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        d = city_day(city, date, Path(tmp))
                    break
                except OSError as e:
                    print(f"{city} {date}: {e} (próba {attempt + 1})", flush=True)
            if d is not None:
                frames.append(d)
        if not frames:
            print(f"{city:10s} brak danych", flush=True)
            continue
        t = pd.concat(frames, ignore_index=True)
        named = t[t.band.isin(("am_peak", "midday", "pm_peak", "evening"))]
        ok = named[named.seg_status == "ok"].assign(seg_status="ok")
        both = named.assign(seg_status="ok")
        va, na = mr.predictability_ratio(ok, p["upper_q"], p["min_obs_per_segment"], p["min_length_m"])
        vb, nb = mr.predictability_ratio(both, p["upper_q"], p["min_obs_per_segment"], p["min_length_m"])
        share = float((t.seg_status == "stationary").mean())
        rows.append({"city": city, "days": len(frames), "w7_ti": round(va, 4), "cells_ti": na, "w7_with_stationary": round(vb, 4),
                     "cells_with_stationary": nb, "stationary_share": round(share, 4)})
        print(rows[-1], flush=True)
    df = pd.DataFrame(rows)
    a.out.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out / "w7_fa18.csv", index=False)
    rho = spearmanr(df.w7_ti, df.w7_with_stationary).statistic if len(df) > 2 else float("nan")
    print(f"\nSpearman rho (ranking W7: TI vs z odcinkami stationary) = {rho:.3f}, n = {len(df)} miast")


if __name__ == "__main__":
    main()
