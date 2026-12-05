"""Population grid per city for W12 (ADR-0008 #5): data/population/<city>.parquet with lon, lat, pop
(cell centres inside the city polygon, pop > 0). Read by `ti.metrics.population_points`.

Source by country (config/attributions.yaml `population`, author decision 2026-12-05):
  PL    -> GUS NSP 2021 grid 250 m (NSP2021_TOT_grid250m shapefile, EPSG:3035, field TOT)
  other -> JRC GHSL GHS-POP E2020 R2023A 4326 3ss tiles (GeoTIFF in zips), cut with GDAL's
           gdal_translate (e.g. from QGIS) so no raster library is needed in Python.

    py scripts/population_grid.py --cities lodz poznan --nsp "/vsizip/C:/.../NSP2021_TOT_grid250m_SHP.zip/NSP2021_TOT_grid250m.shp"
    py scripts/population_grid.py --cities prague rome --ghsl-dir C:/.../ghsl --gdal-bin "C:/Program Files/QGIS 3.40.4/bin"
    py scripts/population_grid.py --cities lodz --source ghsl ...   # force a source (cross-check NSP vs GHSL)

Prints per city: cells, total population. Large inputs stay outside the repo; outputs are gitignored.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ti.config import area_polygon, cities  # noqa: E402

OUT = ROOT / "data" / "population"


def to_points(df: pd.DataFrame, x: str, y: str, crs, poly) -> pd.DataFrame:
    """Cell centres (x, y in `crs`) with pop > 0 inside `poly` (EPSG:4326) -> lon, lat, pop."""
    df = df[df["pop"] > 0]
    g = gpd.GeoDataFrame(df[["pop"]], geometry=gpd.points_from_xy(df[x], df[y]), crs=crs).to_crs(4326)
    g = g[g.within(poly)]
    return pd.DataFrame({"lon": g.geometry.x.to_numpy(), "lat": g.geometry.y.to_numpy(), "pop": g["pop"].astype(float).to_numpy()})


def from_nsp(path: str, poly) -> pd.DataFrame:
    bbox = gpd.GeoSeries([poly], crs=4326).to_crs(3035).total_bounds
    g = gpd.read_file(path, bbox=tuple(bbox), columns=["TOT"])
    c = g.geometry.centroid
    return to_points(pd.DataFrame({"x": c.x, "y": c.y, "pop": g["TOT"]}), "x", "y", g.crs, poly)


def from_ghsl(tiles: list[Path], gdal_bin: Path, poly) -> pd.DataFrame:
    w, s, e, n = poly.bounds
    exe = lambda name: str(gdal_bin / name) if gdal_bin else name  # noqa: E731
    with tempfile.TemporaryDirectory() as tmp:
        vrt, xyz = Path(tmp) / "pop.vrt", Path(tmp) / "pop.xyz"
        srcs = [f"/vsizip/{t.as_posix()}/{t.stem}.tif" for t in tiles]
        subprocess.run([exe("gdalbuildvrt"), "-q", str(vrt), *srcs], check=True)
        subprocess.run([exe("gdal_translate"), "-q", "-of", "XYZ", "-projwin", str(w), str(n), str(e), str(s), str(vrt), str(xyz)], check=True)
        df = pd.read_csv(xyz, sep=r"\s+", header=None, names=["x", "y", "pop"])  # XYZ = pixel centres
    df = df[df["pop"] >= 0]  # nodata is negative
    return to_points(df, "x", "y", 4326, poly)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cities", nargs="+", required=True)
    ap.add_argument("--nsp", help="NSP2021_TOT_grid250m.shp (plain or /vsizip/ path)")
    ap.add_argument("--ghsl-dir", type=Path, help="directory with GHS_POP_*_R*_C*.zip tiles")
    ap.add_argument("--gdal-bin", type=Path, help="directory of gdalbuildvrt/gdal_translate (default: PATH)")
    ap.add_argument("--source", choices=["nsp", "ghsl"], help="force a source instead of by country")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    meta = cities()
    for city in a.cities:
        src = a.source or ("nsp" if meta[city]["country"] == "PL" else "ghsl")
        poly = area_polygon(city)
        if src == "nsp":
            df = from_nsp(a.nsp, poly)
        else:
            df = from_ghsl(sorted(a.ghsl_dir.glob("GHS_POP_*.zip")), a.gdal_bin, poly)
        name = city if not a.source else f"{city}.{src}"
        df.to_parquet(a.out / f"{name}.parquet", index=False)
        print(f"{city:10s} {src:4s} cells={len(df):7d} pop={df['pop'].sum():12,.0f} -> {a.out / name}.parquet")


if __name__ == "__main__":
    main()
