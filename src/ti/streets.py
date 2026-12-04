"""`ti streets` (docs/03 §4.7, ADR-0008): slowest streets and "faster on foot / by bike" segments.

Each segment of `<city>/segments.geojson.gz` (M4 geometry) takes an OSM street name: the name whose
ways, buffered by `streets.buffer_m`, cover the largest share of the segment, if that share is at
least `min_overlap_share`. Streets are `ΣL/ΣT` over their matched `q = ok` segments (L1, per band).
OSM ways come from Overpass (cached under data/osm/, ODbL); config/geometry.yaml `streets`.
"""
from __future__ import annotations

import gzip
import json
import urllib.parse
import urllib.request

import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString

from . import coverage as cov_mod
from .config import area_polygon, geometry_cfg
from .paths import DATA

OSM = DATA / "osm"
BANDS = {"all_day": "all_day", "pm_peak": "pm_peak"}


def fetch_ways(city: str) -> gpd.GeoDataFrame:
    """Named highway ways in the city polygon's bbox (Overpass, cached)."""
    cfg = geometry_cfg()["streets"]
    cache = OSM / f"{city}_streets.json"
    if not cache.exists():
        w, s, e, n = area_polygon(city).bounds
        hw = "|".join(cfg["highway"])
        q = f'[out:json][timeout:300];way["highway"~"^({hw})$"]["name"]({s},{w},{n},{e});out tags geom;'
        req = urllib.request.Request(cfg["overpass_url"], data=urllib.parse.urlencode({"data": q}).encode(),
                                     headers={"User-Agent": "transit-index (open transit research)"})
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read()
        OSM.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(body)
    els = json.loads(cache.read_text(encoding="utf-8"))["elements"]
    rows = [(e["tags"]["name"], LineString([(p["lon"], p["lat"]) for p in e["geometry"]]))
            for e in els if e.get("type") == "way" and len(e.get("geometry", [])) > 1]
    return gpd.GeoDataFrame({"name": [r[0] for r in rows]}, geometry=[r[1] for r in rows], crs=4326)


def match(segs: gpd.GeoDataFrame, ways: gpd.GeoDataFrame, buffer_m: float, min_share: float) -> pd.Series:
    """seg_id -> street name (segments without a dominant name are left out). Both inputs in metres."""
    if segs.empty or ways.empty:
        return pd.Series(dtype=str)
    zones = ways.assign(geometry=ways.buffer(buffer_m)).dissolve("name").reset_index()[["name", "geometry"]]
    cand = gpd.sjoin(segs[["seg_id", "geometry"]], zones, predicate="intersects").drop(columns="index_right")
    zone = zones.set_index("name").geometry
    cand["share"] = [g.intersection(zone[n]).length / g.length if g.length > 0 else 0.0
                     for g, n in zip(cand.geometry, cand["name"])]
    best = cand.sort_values("share", ascending=False).drop_duplicates("seg_id")
    best = best[best.share >= min_share]
    return pd.Series(best["name"].to_numpy(), index=best.seg_id.to_numpy())


def summarize(stats: pd.DataFrame, names: pd.Series, seg_meta: pd.DataFrame) -> dict:
    """Slowest streets per band and segments slower than walking / cycling (docs/03 §4.7)."""
    cfg = geometry_cfg()["streets"]
    out: dict = {"streets": {}, "slower_than": {}}
    for key, band in BANDS.items():
        s = stats[(stats.band == band) & (stats.q == "ok")].set_index("seg_id")
        s = s[s.index.isin(names.index)].assign(street=names)
        g = s.groupby("street").agg(L=("sum_dist_m", "sum"), T=("sum_time_s", "sum"), length_m=("length_m", "sum"),
                                    n_obs=("n_obs", "sum"), n_segments=("n_obs", "size"))
        g = g[g.length_m >= cfg["min_street_length_m"]]
        g["speed_kmh"] = g.L / g["T"] * 3.6
        top = g.sort_values("speed_kmh").head(cfg["top_n"])
        out["streets"][key] = [{"name": n, "speed_kmh": round(float(r.speed_kmh), 1), "length_m": round(float(r.length_m)),
                                "n_segments": int(r.n_segments), "n_obs": int(r.n_obs)} for n, r in top.iterrows()]
    s = stats[(stats.band == "pm_peak") & (stats.q == "ok") & (stats.length_m >= cfg["min_segment_length_m"])]
    for label, lim in (("walk", cfg["slower_than"]["walk_kmh"]), ("bike", cfg["slower_than"]["bike_kmh"])):
        hit = s[s.v_p50 < lim].sort_values("v_p50")
        out["slower_than"][label] = [{"seg_id": sid, "street": names.get(sid), "from_name": seg_meta.from_name.get(sid),
                                      "to_name": seg_meta.to_name.get(sid), "speed_kmh": round(float(v), 1),
                                      "length_m": round(float(L)), "n_obs": int(n)}
                                     for sid, v, L, n in zip(hit.seg_id, hit.v_p50, hit.length_m, hit.n_obs)]
    out["thresholds"] = {"walk_kmh": cfg["slower_than"]["walk_kmh"], "bike_kmh": cfg["slower_than"]["bike_kmh"],
                         "band": "pm_peak", "min_segment_length_m": cfg["min_segment_length_m"]}
    return out


def run(city: str, edition: str, method_version: str) -> dict:
    cfg = geometry_cfg()["streets"]
    d = DATA / "editions" / edition / city
    with gzip.open(d / "segments.geojson.gz", "rt", encoding="utf-8") as f:
        fc = json.load(f)
    segs = gpd.GeoDataFrame.from_features(fc["features"], crs=4326)
    crs = segs.estimate_utm_crs()
    names = match(segs.to_crs(crs), fetch_ways(city).to_crs(crs), cfg["buffer_m"], cfg["min_overlap_share"])
    stats, _ = cov_mod.load_l1(city, edition)
    meta = segs.set_index("seg_id")[["from_name", "to_name"]]
    doc = {"city": city, "edition": edition, "method_version": method_version,
           "matched_share_of_segments": round(len(names) / len(segs), 3) if len(segs) else 0.0,
           "speed_note": "Prędkość komunikacyjna zawiera postoje na przystankach (docs/03 §8).",
           "source": "OpenStreetMap contributors (ODbL)", **summarize(stats, names, meta)}
    return doc
