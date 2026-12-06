"""Prepares data for the M5 site (docs/06 §3, §5): copies the edition files the site reads into
`site/public/data/<edition>/` and writes `site/src/generated/site.json` (speed classes, bands, per-city
metadata). Config numbers come from `config/*.yaml`; the site holds none.

    py scripts/site_prepare.py --src data/editions/2026-pilot            # edition built by `ti` (or downloaded)
    py scripts/site_prepare.py --src <dir> --tiles-dir <dir>/tiles       # tiles kept elsewhere

Fails when any JSON file carries `placeholder: true` (docs/06 §8: example data never reaches a build).
The output directory is not versioned (`.gitignore`: data/).
"""
from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from ti import tiles as T  # noqa: E402
from ti.config import attributions, cities, geometry_cfg, metrics_cfg  # noqa: E402

import yaml  # noqa: E402

CITY_FILES = ["summary.json", "hourly.json", "week.json", "lines.csv", "streets.json", "segments.geojson.gz"]
TOP_FILES = ["manifest.json", "quality.json", "ranking.json"]


def has_placeholder(o) -> bool:
    if isinstance(o, dict):
        return o.get("placeholder") is True or any(has_placeholder(v) for v in o.values())
    if isinstance(o, list):
        return any(has_placeholder(v) for v in o)
    return False


def bounds(gz: Path) -> list[float] | None:
    with gzip.open(gz, "rt", encoding="utf-8") as f:
        feats = json.load(f)["features"]
    if not feats:
        return None
    xs = [c[0] for x in feats for c in x["geometry"]["coordinates"]]
    ys = [c[1] for x in feats for c in x["geometry"]["coordinates"]]
    return [min(xs), min(ys), max(xs), max(ys)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--edition", default="2026-pilot")
    ap.add_argument("--src", type=Path, required=True, help="edition directory (manifest.json, <city>/summary.json, ...)")
    ap.add_argument("--tiles-dir", type=Path, default=None, help="directory with <city>.pmtiles (default <src>/tiles)")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--generated", type=Path, default=ROOT / "site" / "src" / "generated", help="where site.json goes")
    ap.add_argument("--ranking-file", type=Path, default=None, help="LOCAL PREVIEW ONLY (needs --allow-placeholder): use this ranking.json instead of the edition one (scripts/preview_ranking.py)")
    ap.add_argument("--allow-placeholder", action="store_true", help="LOCAL PREVIEW ONLY: let placeholder data through (the deploy workflow never passes this)")
    a = ap.parse_args()
    if a.ranking_file and not a.allow_placeholder:
        print("FAIL: --ranking-file needs --allow-placeholder (preview only)", file=sys.stderr)
        return 1
    out = a.out or ROOT / "site" / "public" / "data" / a.edition
    tiles_dir = a.tiles_dir or a.src / "tiles"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in TOP_FILES:
        data = json.loads((a.src / name).read_text(encoding="utf-8"))
        if has_placeholder(data) and not a.allow_placeholder:
            print(f"FAIL: {name} carries placeholder: true (docs/06 §8)", file=sys.stderr)
            return 1
        shutil.copy(a.ranking_file if name == "ranking.json" and a.ranking_file else a.src / name, out / name)
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    quality = {c["city"]: c for c in json.loads((out / "quality.json").read_text(encoding="utf-8"))["cities"]}
    meta, att = cities(), attributions()
    entries, total = [], 0
    for cid in quality:  # the edition's cities (config/cities.yaml also lists candidates outside the pilot)
        m = meta[cid]
        d = a.src / cid
        files = {}
        for f in CITY_FILES:
            if (d / f).exists():
                (out / cid).mkdir(exist_ok=True)
                if f.endswith(".json") and not a.allow_placeholder and has_placeholder(json.loads((d / f).read_text(encoding="utf-8"))):
                    print(f"FAIL: {cid}/{f} carries placeholder: true", file=sys.stderr)
                    return 1
                shutil.copy(d / f, out / cid / f)
                files[f] = f"{cid}/{f}"
        tiles = tiles_dir / f"{cid}.pmtiles"
        if tiles.exists():
            (out / "tiles").mkdir(exist_ok=True)
            shutil.copy(tiles, out / "tiles" / tiles.name)
        q = quality.get(cid, {})
        entries.append({
            "id": cid, "name": m["display_name"], "country": m["country"], "status": q.get("status", "excluded"),
            "reasons": q.get("reasons", []), "n_valid_days": (q.get("days") or {}).get("n_valid"),
            "has_summary": "summary.json" in files, "has_week": "week.json" in files, "has_lines": "lines.csv" in files,
            "has_streets": "streets.json" in files, "has_geojson": "segments.geojson.gz" in files,
            "tiles": f"tiles/{cid}.pmtiles" if tiles.exists() else None, "tiles_bytes": tiles.stat().st_size if tiles.exists() else 0,
            "bounds": bounds(d / "segments.geojson.gz") if (d / "segments.geojson.gz").exists() else None,
            "attribution": T.city_attribution(cid),
        })
    total = sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) / 1e6
    gen = a.generated
    gen.mkdir(parents=True, exist_ok=True)
    mc, gc = metrics_cfg(), geometry_cfg()
    site = {
        "edition": manifest["edition"], "method_version": manifest["method_version"], "status": manifest["status"],
        "window": manifest["window"], "data_through": manifest["data_through"], "license": manifest["license"],
        "placeholder_data": a.allow_placeholder, "preliminary": manifest["status"] != "final" or str(manifest["method_version"]).endswith("-draft"),
        "speed_classes_kmh": mc["speed_classes_kmh"], "bands": mc["bands"], "layer": gc["tiles"]["layer"],
        "gate": mc["city_gate"], "day_gate": mc["day_gate"],
        "method": {k: mc[k] for k in ("punctuality", "punctuality_scope", "regularity", "service_coverage", "predictability", "segment_min", "peak_penalty", "stop_spacing_classes_m", "week_grid", "band_min_recorded_share") if k in mc},
        "population_attribution": att.get("population"), "osm_attribution": att.get("osm_attribution"),
        "site_cfg": yaml.safe_load((ROOT / "config" / "site.yaml").read_text(encoding="utf-8")),
        "rankings": json.loads((out / "ranking.json").read_text(encoding="utf-8"))["rankings"],
        "cities": entries, "total_data_mb": round(total, 1),
    }
    (gen / "site.json").write_text(json.dumps(site, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in () if a.generated != ROOT / "site" / "src" / "generated" else ("favicon.svg",):  # assets of the design, copied at build time (not versioned in site/)
        shutil.copy(ROOT / "design" / "assets" / "logo" / name, ROOT / "site" / "public" / name)
    print(f"{len(entries)} cities, {sum(1 for e in entries if e['tiles'])} with tiles, data {total:.1f} MB -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
