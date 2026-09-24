"""Verifica inventário real, restrições do protocolo e etapas ainda ausentes."""

import importlib
import shutil
import subprocess
import sys
from pathlib import Path

import nbformat
import pytest
import yaml

from src.contracts import PipelineNotImplementedError, StudyScope
from src.pipeline import REQUIRED_PATHS, check_scaffold, project_status

ROOT = Path(__file__).resolve().parents[1]


def test_scaffold_and_scope():
    assert check_scaffold(ROOT) == []
    scope = StudyScope()
    assert (scope.first_month, scope.last_month) == ("2022-01", "2025-12")
    assert scope.metric_crs == "EPSG:31983"
    assert scope.unit == "segment_snapshot"
    assert scope.primary_radius_m is None
    assert scope.sensitivity_radius_m is None


def test_missing_scaffold_does_not_pass(tmp_path):
    assert check_scaffold(tmp_path)


def _copy_scaffold(destination):
    for relative in REQUIRED_PATHS:
        source = ROOT / relative
        target = destination / relative
        if source.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)


@pytest.mark.parametrize(
    "section,field,unsafe_value,expected",
    [
        ("coverage", "missing_is_zero", True, "Ausência"),
        ("prediction", "enabled", True, "Previsão histórica"),
        ("strava", "counters_allowed_as_historical_exposure", True, "exposição histórica"),
        ("crime", "apply_legacy_taxonomy", True, "taxonomia histórica"),
        ("study", "unit", "station_complex_month", "segmento por snapshot"),
    ],
)
def test_scaffold_rejects_invalid_methodological_changes(
    tmp_path, section, field, unsafe_value, expected
):
    _copy_scaffold(tmp_path)
    config_path = tmp_path / "configs/pipeline.yml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config[section][field] = unsafe_value
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    assert any(expected in error for error in check_scaffold(tmp_path))


def test_taxonomy_cannot_execute_unreviewed_raw_mapping():
    taxonomy = yaml.safe_load((ROOT / "configs/crime_taxonomy.yml").read_text(encoding="utf-8"))
    assert not taxonomy["execution_enabled"]
    assert taxonomy["raw_to_category"] == {}
    prop = set(taxonomy["categories"]["property"]["proposed_types"])
    violent = set(taxonomy["categories"]["violent"]["proposed_types"])
    assert prop.isdisjoint(violent)
    assert "latrocinio" in violent
    assert not taxonomy["cellphone"]["add_to_crime_total"]


@pytest.mark.parametrize(
    "module,function,args",
    [
        ("src.ingest.metro", "ingest_metro", ([], Path("data/raw/metro"))),
        ("src.ingest.ibge", "ingest_ibge", ([], Path("data/raw/ibge"))),
        ("src.ingest.geosampa", "ingest_geosampa", ("", "", Path("data/raw/geosampa"))),
        ("src.ingest.osm", "ingest_osm", (None, Path("data/raw/osm"))),
        ("src.clean.records", "clean_occurrences", (None, {})),
        ("src.geo.assignment", "assign_nearest_station", (None, None)),
        ("src.features.panel", "build_station_month", (None, None, None)),
        ("src.analysis.association", "fit_count_association", (None,)),
        ("src.models.forecast", "fit_forecast", (None,)),
        ("src.models.clustering", "fit_station_clusters", (None,)),
        ("src.viz.figures", "build_figures", (None, Path("artifacts"))),
    ],
)
def test_future_steps_fail_explicitly(module, function, args):
    callable_step = getattr(importlib.import_module(module), function)
    with pytest.raises(PipelineNotImplementedError, match="implementação futura"):
        callable_step(*args)


def test_legacy_notebooks_are_valid_plans_without_executed_results():
    notebooks = list((ROOT / "notebooks").glob("*.ipynb"))
    assert len(notebooks) == 6
    for path in notebooks:
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        for cell in notebook.cells:
            if cell.cell_type == "code":
                assert cell.execution_count is None
                assert cell.outputs == []


def test_status_distinguishes_markers_from_actual_files(tmp_path):
    _copy_scaffold(tmp_path)
    raw = tmp_path / "data/raw"
    (raw / ".gitkeep").touch()
    empty = project_status(tmp_path)
    assert not empty["data_files_present"]
    assert empty["data_inventory"]["raw"]["file_count"] == 0

    original = raw / "local_workbook.xlsx"
    original.write_bytes(b"controlled-test-content")
    interim = tmp_path / "data/interim/export.json"
    interim.write_text("[]", encoding="utf-8")
    status = project_status(tmp_path)
    assert status["data_files_present"]
    assert status["data_inventory"]["raw"]["files"] == ["data/raw/local_workbook.xlsx"]
    assert status["data_inventory"]["raw"]["bytes"] == original.stat().st_size
    assert status["data_inventory"]["interim"]["file_count"] == 1
    assert status["data_inventory"]["processed"]["file_count"] == 0
    assert "coverage" in status["inventory_scope"]


def test_status_does_not_invent_stage_for_missing_configuration(tmp_path):
    status = project_status(tmp_path)
    assert status["stage"] == "unknown"
    assert status["configuration_error"]
    assert not status["data_files_present"]


def test_cli_rejects_future_pipeline_commands():
    result = subprocess.run(
        [sys.executable, "-m", "src.pipeline", "download"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2
    assert "invalid choice" in result.stderr