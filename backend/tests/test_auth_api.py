"""认证与 pending 用户 API 集成测试。"""

import json


def test_login_missing_params(client):
    res = client.post("/api/auth/login", json={})
    assert res.status_code == 400
    assert res.get_json()["code"] == 400


def test_login_unknown_user(client):
    res = client.post(
        "/api/auth/login",
        json={"username": "nobody", "password": "123456"},
    )
    assert res.status_code == 401


def test_register_and_login_client_flow(client):
    reg = client.post(
        "/api/auth/register",
        json={"username": "patient_a", "password": "hash_placeholder"},
    )
    assert reg.status_code == 200

    from app.db.base import db
    from app.models.user_model import User
    from werkzeug.security import generate_password_hash

    with client.application.app_context():
        user = User.query.filter_by(username="patient_a").first()
        user.password_hash = generate_password_hash("pass123")
        db.session.commit()

    login = client.post(
        "/api/auth/login",
        json={"username": "patient_a", "password": "pass123"},
    )
    assert login.status_code == 200
    body = login.get_json()
    assert body["code"] == 200
    assert "access_token" in body
    assert body["role"] in ("pending", "client")


def test_pending_user_not_redirect_loop(client):
    """pending 用户应能访问 dashboard，不应 403 循环。"""
    from app.db.base import db
    from app.models.user_model import User
    from werkzeug.security import generate_password_hash
    from flask_jwt_extended import create_access_token

    with client.application.app_context():
        user = User(username="pending_u", password_hash=generate_password_hash("p"), role="pending")
        db.session.add(user)
        db.session.commit()
        token = create_access_token(identity="pending_u", additional_claims={"role": "pending"})

    res = client.get(
        "/api/client/patients",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.get_json()["code"] == 200


def test_protected_route_without_token(client):
    res = client.get("/api/client/patients")
    assert res.status_code == 401
