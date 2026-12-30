import importlib
import os

import pandas as pd

VALID_API_KEY = "test-api-key-" + ("x" * 32)


def load_api_module(monkeypatch, tmp_path):
    results_path = tmp_path / "results.csv"
    pd.DataFrame(
        [
            {
                "user_id": "USER_1",
                "risk_score": 8.5,
                "risk_level": "Critical",
                "anomaly_score": 0.9,
                "supervised_score": 0.8,
                "confidence": 95.0,
                "total_activities": 4,
                "failed_activities": 2,
                "downloads_count": 1,
                "sensitive_files_accessed": 3,
                "after_hours_access": 1,
                "unique_locations": 2,
                "failed_login_rate": 0.5,
                "sensitive_after_hours_rate": 0.25,
            }
        ]
    ).to_csv(results_path, index=False)
    monkeypatch.setenv("INSIDER_THREAT_API_KEY", VALID_API_KEY)
    monkeypatch.setenv("THREAT_RESULTS_PATH", str(results_path))

    from src import api

    return importlib.reload(api)


def test_api_key_is_required(monkeypatch, tmp_path):
    api = load_api_module(monkeypatch, tmp_path)

    response = api.app.test_client().get("/api/v1/threats")

    assert response.status_code == 401


def test_placeholder_api_key_does_not_authenticate(monkeypatch, tmp_path):
    api = load_api_module(monkeypatch, tmp_path)
    api.API_KEY = "replace-with-a-long-random-value"
    api.app.config["TESTING"] = True

    response = api.app.test_client().get(
        "/api/v1/threats",
        headers={"X-API-Key": "replace-with-a-long-random-value"},
    )

    assert response.status_code == 503


def test_score_user_rejects_invalid_payload(monkeypatch, tmp_path):
    api = load_api_module(monkeypatch, tmp_path)

    response = api.app.test_client().post(
        "/api/v1/score-user",
        headers={"X-API-Key": VALID_API_KEY},
        json={},
    )

    assert response.status_code == 400


def test_critical_threat_route_is_consistent(monkeypatch, tmp_path):
    api = load_api_module(monkeypatch, tmp_path)

    response = api.app.test_client().get(
        "/api/v1/critical-threats",
        headers={"X-API-Key": VALID_API_KEY},
    )

    assert response.status_code == 200
    assert response.get_json()["count"] == 1


def test_missing_api_configuration_returns_503(monkeypatch, tmp_path):
    api = load_api_module(monkeypatch, tmp_path)
    monkeypatch.delenv("INSIDER_THREAT_API_KEY")
    api.API_KEY = os.environ.get("INSIDER_THREAT_API_KEY")

    response = api.app.test_client().get("/api/v1/threats")

    assert response.status_code == 503
