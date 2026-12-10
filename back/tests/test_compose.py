"""T17/T30: the compose file keeps the promises of the specs (static check, no Docker needed)."""

from pathlib import Path

import yaml

COMPOSE = Path(__file__).resolve().parents[2] / "docker-compose.yml"
compose = yaml.safe_load(COMPOSE.read_text())
services = compose["services"]


def test_four_services():
    assert set(services) == {"postgres", "mlflow", "api", "streamlit"}


def test_every_service_has_a_healthcheck_and_dependents_wait_for_health():
    for name, svc in services.items():
        assert "healthcheck" in svc, name
        for dep in svc.get("depends_on", {}).values():
            assert dep["condition"] == "service_healthy"


def test_no_password_written_in_the_file():
    text = COMPOSE.read_text()
    assert "change-me" not in text
    assert ":?" in text  # required variables fail loudly when .env is incomplete


def test_published_ports_are_bound_to_localhost():
    for name, svc in services.items():
        for port in svc.get("ports", []):
            assert str(port).startswith("127.0.0.1:"), (name, port)


def test_data_survives_a_restart():
    assert "postgres_data" in compose["volumes"]
    assert "mlflow_artifacts" in compose["volumes"]
