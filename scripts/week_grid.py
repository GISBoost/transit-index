"""Prototype: the working week laid out like a school timetable (docs/03 §4.6, "tydzień jak plan lekcji").

Columns Mon-Fri, rows hours 06-21. Each cell is the city's speed (sum L / sum T, mode `street`) in that
weekday x hour, pooled over the edition's valid days, shown as % against the city's own off-peak
reference (hours of `midday` + `evening`, all weekdays pooled). Darker = slower = worse.

    py scripts/week_grid.py <edition_dir> [--city lodz ...] [--out reports/week_grid]

<edition_dir> is an `ti gate` output (data/editions/<edition>/, with quality.json and
<city>/day_stats.parquet). Prototype only: hourly speed is unpaired (the set of segments driven
changes by hour), see docs/03 §4.6 for the paired version the site will use.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DAYS = ["pon", "wt", "śr", "czw", "pt"]


def week_table(day_stats: pd.DataFrame, valid: set[str], ref_hours: set[int]) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    h = day_stats[(day_stats.kind == "hour") & (day_stats["mode"] == "street") & day_stats.date.isin(valid)].copy()
    h["dow"] = pd.to_datetime(h.date).dt.dayofweek
    h["hour"] = h.key.str[1:].astype(int)
    h = h[h.dow < 5]
    ref = h[h.hour.isin(ref_hours)]
    v_ref = 3.6 * ref.dist_m.sum() / ref.time_s.sum()
    g = h.groupby(["hour", "dow"]).agg(dist_m=("dist_m", "sum"), time_s=("time_s", "sum"), n_days=("date", "nunique"))
    rel = (3.6 * g.dist_m / g.time_s / v_ref - 1).unstack("dow")
    return rel, g.n_days.unstack("dow"), v_ref


def draw(city: str, rel: pd.DataFrame, n_days: pd.DataFrame, v_ref: float, min_days: int, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 8.2))
    worst = min(-0.02, float(rel.min().min()))
    for hour in rel.index:
        for dow in rel.columns:
            val, nd = rel.at[hour, dow], n_days.at[hour, dow]
            if pd.isna(val):
                continue
            shade = min(1.0, max(0.0, val / worst))  # 0 = as fast as the reference (or faster), 1 = worst cell
            thin = nd < min_days
            ax.add_patch(plt.Rectangle((dow + 0.06, hour + 0.08), 0.88, 0.84, color=str(0.95 - 0.8 * shade),
                                       hatch="///" if thin else None, ec="0.6" if thin else "none", lw=0))
            ax.text(dow + 0.5, hour + 0.5, f"{round(val * 100) + 0:+d}%".replace("-", "−"), ha="center", va="center", fontsize=8,
                    color="white" if shade > 0.55 else "black")
    ax.set_xlim(0, 5), ax.set_ylim(22, 6)
    ax.set_xticks([i + 0.5 for i in range(5)], DAYS), ax.xaxis.tick_top()
    ax.set_yticks([h + 0.5 for h in range(6, 22)], [f"{h:02d}:00" for h in range(6, 22)], fontsize=8)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(f"{city}: kiedy tramwaje i autobusy jadą wolniej", fontsize=11, pad=24)
    fig.text(0.02, 0.01, (
        f"Jak czytać: kolumny to dni robocze, wiersze godziny (lokalne). Liczba = prędkość komunikacyjna\n"
        f"(ΣL/ΣT, autobus+tramwaj, obszar miasta) w danej godzinie i dniu tygodnia względem własnego\n"
        f"odniesienia miasta ({v_ref:.1f} km/h: godziny 9-13 i 18-21 wszystkich dni). Ciemniej = wolniej.\n"
        f"Kreskowane: < {min_days} dni ważnych. Tylko dni ważne edycji (bramka jakości).\n"
        f"Prototyp: profil niesparowany (zestaw odcinków zmienia się z godziną).\n"
        f"Źródło: GTFS-RT, easy-GTFS-RT, Transit Index; skrypt scripts/week_grid.py."), fontsize=6.5, va="bottom")
    fig.subplots_adjust(bottom=0.14, top=0.9, left=0.14, right=0.98)
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{city}.png", dpi=150)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("edition_dir", type=Path)
    ap.add_argument("--city", action="append")
    ap.add_argument("--out", type=Path, default=ROOT / "reports" / "week_grid")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(ROOT / "config" / "metrics.yaml", encoding="utf-8"))
    bands = cfg["bands"]
    ref_hours = {h for b in cfg["peak_penalty"]["ref_bands"] for h in bands[b]}
    min_days = cfg["week_grid"]["min_days_per_cell"]
    quality = json.load(open(a.edition_dir / "quality.json", encoding="utf-8"))
    for c in quality["cities"]:
        city = c["city"]
        if a.city and city not in a.city:
            continue
        ds = pd.read_parquet(a.edition_dir / city / "day_stats.parquet")
        bad = {e["date"] for e in c["days"]["excluded"]}
        # day files carry a few rows of the neighbouring service_date (Saturdays included): keep weekdays only
        lo, hi = quality["window"]["from"], quality["window"]["to"]
        valid = {d for d in set(ds.date.unique()) - bad if lo <= d <= hi and pd.Timestamp(d).dayofweek < 5}
        rel, nd, v_ref = week_table(ds, valid, ref_hours)
        draw(city, rel, nd, v_ref, min_days, a.out)
        worst = rel.stack().idxmin()
        print(f"{city:10s} v_ref {v_ref:5.1f} km/h, dni {len(valid):2d}, najgorsza komórka {DAYS[worst[1]]} {worst[0]:02d}:00 "
              f"{rel.stack().min() * 100:+.1f}%")


if __name__ == "__main__":
    main()
