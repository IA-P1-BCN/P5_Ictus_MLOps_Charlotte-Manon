"""T33: what the Render deployment relies on (static checks and imports, no Docker needed)."""

import json
import subprocess
import sys
from pathlib import Path

import yaml

from api.db.settings import database_url

ROOT = Path(__file__).resolve().parents[2]


def test_the_package_code_imports_without_keras():
    code = "import sys; sys.modules['keras'] = None; import ictus.packaging"
    subprocess.run([sys.executable, "-c", code], check=True)


def test_the_render_database_url_uses_the_installed_driver(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@host/db")

    assert database_url() == "postgresql+psycopg://u:p@host/db"


def test_the_exported_model_is_a_sklearn_package_with_its_run_id():
    model = ROOT / "back" / "serving_model"
    config = json.loads((model / "artifacts" / "config.json").read_text())

    assert (config["model_kind"], config["threshold"]) == ("sklearn", 0.54)
    run_id = yaml.safe_load((model / "MLmodel").read_text())["run_id"]
    assert run_id == "7c44c1829392420fb2c777d9b7c5a287"


def test_the_exported_model_holds_only_what_loading_needs():
    files = {p.name for p in (ROOT / "back" / "serving_model").iterdir()}

    assert files == {"MLmodel", "artifacts", "python_model.pkl"}


def test_render_yaml_declares_both_services_and_writes_no_secret():
    blueprint = yaml.safe_load((ROOT / "render.yaml").read_text())

    assert {s["name"] for s in blueprint["services"]} == {"ictus-api", "ictus-app"}
    env = {e["key"]: e for s in blueprint["services"] for e in s["envVars"]}
    assert "value" not in env["DATABASE_URL"]
