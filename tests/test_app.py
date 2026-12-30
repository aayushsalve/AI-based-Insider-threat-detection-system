import pytest

from src.app import app, compute_risk_score, users


def test_risk_score_is_deterministic_and_bounded():
    first = compute_risk_score(7, "Alert")
    second = compute_risk_score(7, "Alert")

    assert first == second
    assert 0 <= first["score"] <= 10
    assert sum(first["breakdown"].values()) == pytest.approx(first["score"], abs=0.05)


def test_login_uses_hashed_password_and_sets_session():
    assert "password" not in users[0]
    assert "password_hash" in users[0]

    client = app.test_client()
    response = client.post(
        "/login",
        data={"username": "amit", "password": "adminpass"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")
    with client.session_transaction() as session:
        assert session["username"] == "amit"


def test_invalid_login_does_not_authenticate():
    client = app.test_client()
    response = client.post(
        "/login",
        data={"username": "amit", "password": "wrong"},
        follow_redirects=False,
    )

    assert response.status_code == 200
    with client.session_transaction() as session:
        assert "username" not in session


def test_non_admin_cannot_change_role():
    client = app.test_client()
    with client.session_transaction() as session:
        session["username"] = "amit"
        session["role"] = "User"

    response = client.post(
        "/user/2/set_role",
        data={"role": "Admin"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert users[1]["role"] == "User"
