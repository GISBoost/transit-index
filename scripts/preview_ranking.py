"""M7 preview: a TEST ranking from the cities' summary.json (docs/05 §8 is not met: no operator review, no frozen method).

The real `ti gate` leaves `rankings` empty while every city is `excluded` (pilot window too short). To look at the ranking page
anyway, this builds one ranking per dimension (street mode, all cities that have a summary), every entry `limited`, the file
`placeholder: true` so `site_prepare.py` refuses it without `--allow-placeholder` and the deploy workflow never carries it.

    py scripts/preview_ranking.py --src <edition dir> --out <ranking.preview.json>
    py scripts/site_prepare.py --src <edition dir> --ranking-file <ranking.preview.json> --allow-placeholder
"""
import argparse
import json
from pathlib import Path

import sys

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ti.config import cities as cities_cfg  # noqa: E402
# id, dimension, metric, unit, key in modes.street, sort (desc = higher is better), only for these countries
DIMS = [
    ("street_speed", "speed", "speed_kmh", "km/h", "speed_kmh", "desc", None),
    ("street_peak_penalty", "peak_penalty", "peak_penalty_pm_pct", "%", "peak_penalty_pm_pct", "asc", None),
    ("street_predictability", "predictability", "reliability_p85_p50", "ratio", "reliability_p85_p50", "asc", None),
    ("street_ewt", "regularity", "ewt_min", "min", "ewt_min", "asc", None),
    ("street_service", "service", "service_population_share_pct", "%", "service_population_share_pct", "desc", {"PL"}),
]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    base = json.loads((a.src / "ranking.json").read_text(encoding="utf-8"))
    cities = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(a.src.glob("*/summary.json"))}
    country = {k: v["country"] for k, v in cities_cfg().items()}
    rankings = []
    for rid, dim, metric, unit, key, sort, only in DIMS:
        rows = []
        for cid, s in cities.items():
            st = (s.get("modes") or {}).get("street") or {}
            if st.get(key) is None or (only and country.get(cid) not in only):
                continue
            rows.append({"city": cid, "display_name": s["display_name"], "value": st[key], "n_days": s["days"]["n_valid"], "n_obs": st["n_obs"],
                         "network_coverage_share": st["network_coverage_share"], "status": "limited",
                         "notes": ["test preview: relaxed gate, not a result"], "area_definition": "polygon"})
        rows.sort(key=lambda r: r["value"], reverse=(sort == "desc"))
        for i, r in enumerate(rows, 1):
            r["rank"] = i
        rankings.append({"id": rid, "dimension": dim, "metric": metric, "unit": unit, "band": "all_day", "day_type": "WEEKDAY", "sort": sort, "mode": "street", "entries": rows})
    out = {**base, "placeholder": True, "rankings": [r for r in rankings if r["entries"]]}
    jsonschema.validate(out, json.loads((ROOT / "schemas" / "ranking.schema.json").read_text(encoding="utf-8")))
    a.out.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(out['rankings'])} rankings, {len(cities)} cities with a summary -> {a.out}")


if __name__ == "__main__":
    main()
