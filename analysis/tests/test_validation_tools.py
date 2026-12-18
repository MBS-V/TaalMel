"""The M1 validation tools must work end to end. Run here on the synthetic
reference; on Friday the same tools run on the real recording."""
import importlib
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))


def test_derived_fixtures_and_report(tmp_path):
    from analysis_fixtures import FIXTURES

    make = importlib.import_module("make_derived_fixtures")
    run = importlib.import_module("run_validation")
    ref = str(FIXTURES / "reference.pose.json")
    assert make.main(["--pose", ref, "--bpm", "100", "--out", str(tmp_path)]) == 0
    code = run.main(["--reference", ref, "--derived", str(tmp_path), "--bpm", "100", "--first-beat", "1.0",
                     "--adapt-start", "17", "--adapt-end", "20"])
    assert code == 0, (tmp_path / "report.md").read_text()
    assert (tmp_path / "report.json").exists()


def test_derived_files_are_labelled_as_synthetic(tmp_path):
    from analysis_fixtures import FIXTURES, load

    make = importlib.import_module("make_derived_fixtures")
    make.main(["--pose", str(FIXTURES / "reference.pose.json"), "--bpm", "100", "--out", str(tmp_path)])
    import json

    late = json.loads((tmp_path / "derived_late.pose.json").read_text())
    assert late["source"] == "synthetic-fixture"
    assert "NOT an independent dancer" in late["meta"]["note"]
