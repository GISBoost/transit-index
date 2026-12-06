"""M5: scripts/site_prepare.py feeds the Astro site; placeholder data must block a build (docs/06 §8)."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("site_prepare", ROOT / "scripts" / "site_prepare.py")
SP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SP)


def _edition(d: Path, placeholder: bool = False) -> Path:
    d.mkdir(parents=True)
    (d / "manifest.json").write_text(json.dumps({"edition": "e", "method_version": "ti-1.0-draft", "status": "draft", "license": "CC-BY-4.0",
                                                 "window": {"from": "2026-11-02", "to": "2026-11-28"}, "data_through": "2026-11-28"}))
    (d / "quality.json").write_text(json.dumps({"cities": [{"city": "lodz", "status": "excluded", "reasons": ["too_few_days"], "days": {"n_valid": 3}}]}))
    (d / "ranking.json").write_text(json.dumps({"rankings": [], "excluded": [], **({"placeholder": True} if placeholder else {})}))
    (d / "lodz").mkdir()
    (d / "lodz" / "summary.json").write_text(json.dumps({"city": "lodz"}))
    return d


def _run(src: Path, tmp: Path, *extra: str) -> int:
    argv = sys.argv
    sys.argv = ["site_prepare", "--src", str(src), "--out", str(tmp / "out"), "--generated", str(tmp / "gen"), *extra]
    try:
        return SP.main()
    finally:
        sys.argv = argv


def test_prepare_writes_site_json_from_config_and_marks_draft_as_preliminary(tmp_path):
    assert _run(_edition(tmp_path / "e"), tmp_path) == 0
    site = json.loads((tmp_path / "gen" / "site.json").read_text(encoding="utf-8"))
    from ti.config import metrics_cfg

    assert site["speed_classes_kmh"] == metrics_cfg()["speed_classes_kmh"] and site["preliminary"] is True
    assert site["cities"][0]["id"] == "lodz" and site["cities"][0]["has_summary"] and site["cities"][0]["tiles"] is None
    assert (tmp_path / "out" / "lodz" / "summary.json").exists()


def test_placeholder_true_blocks_the_build_unless_local_preview_flag(tmp_path, capsys):
    src = _edition(tmp_path / "e", placeholder=True)
    assert _run(src, tmp_path) == 1 and "placeholder" in capsys.readouterr().err
    assert _run(src, tmp_path, "--allow-placeholder") == 0
    assert json.loads((tmp_path / "gen" / "site.json").read_text(encoding="utf-8"))["placeholder_data"] is True


def test_ranking_file_needs_allow_placeholder(tmp_path):
    import subprocess, sys
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "site_prepare.py"), "--src", str(tmp_path), "--ranking-file", str(tmp_path / "x.json")], capture_output=True, text=True)
    assert r.returncode == 1 and "--allow-placeholder" in r.stderr
