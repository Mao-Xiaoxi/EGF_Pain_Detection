"""鲁棒性：异常输入、错误处理、AI 客户端。"""

from unittest.mock import patch, MagicMock

import pytest
import requests

from app.services.ai_client import AIServiceError, infer_upload


def test_unknown_route_returns_404(client):
    res = client.get("/api/not-exists")
    assert res.status_code == 404
    assert res.get_json()["code"] == 404


def test_health_endpoint_structure(client):
    with patch("app.api.health_routes.requests.get") as mock_get:
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {"status": "healthy", "model_loaded": True}
        mock_get.return_value = mock_resp

        res = client.get("/api/health")
        assert res.status_code == 200
        data = res.get_json()["data"]
        assert "checks" in data
        assert data["checks"]["database"] == "ok"


def test_infer_upload_invalid_fusion(client):
    from app.db.base import db
    from app.models.user_model import User
    from werkzeug.security import generate_password_hash
    from flask_jwt_extended import create_access_token
    from io import BytesIO

    with client.application.app_context():
        user = User(username="doc2", password_hash=generate_password_hash("p"), role="client")
        db.session.add(user)
        db.session.commit()
        token = create_access_token(identity="doc2", additional_claims={"role": "client"})

    res = client.post(
        "/api/client/detection/infer-upload",
        data={
            "fusion_method": "invalid_method",
            "patient_name": "测试",
            "video": (BytesIO(b"x"), "a.mp4"),
            "ecg": (BytesIO(b"x"), "a.csv"),
            "gsr": (BytesIO(b"x"), "a.csv"),
        },
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 400


def test_ai_client_timeout(app_context):
    with app_context.app_context():
        files = {"video": ("v.mp4", b"1", "video/mp4")}
        form = {"fusion_method": "average"}

        with patch("app.services.ai_client.requests.post") as mock_post:
            mock_post.side_effect = requests.Timeout()
            with pytest.raises(AIServiceError) as exc:
                infer_upload(files, form)
            assert "超时" in str(exc.value)


def test_ai_client_connection_error(app_context):
    with app_context.app_context():
        with patch("app.services.ai_client.requests.post") as mock_post:
            mock_post.side_effect = requests.ConnectionError()
            with pytest.raises(AIServiceError) as exc:
                infer_upload({"video": ("v.mp4", b"1", "video/mp4")}, {"fusion_method": "average"})
            assert "不可用" in str(exc.value)


def test_ai_client_non_json_response(app_context):
    with app_context.app_context():
        with patch("app.services.ai_client.requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.json.side_effect = ValueError("not json")
            mock_post.return_value = mock_resp

            with pytest.raises(AIServiceError) as exc:
                infer_upload(
                    {"video": ("v.mp4", b"1", "video/mp4")},
                    {"fusion_method": "average"},
                )
            assert "格式异常" in str(exc.value)


def test_ai_client_incomplete_success_payload(app_context):
    with app_context.app_context():
        with patch("app.services.ai_client.requests.post") as mock_post:
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.json.return_value = {"prob": [1.0]}
            mock_post.return_value = mock_resp

            with pytest.raises(AIServiceError) as exc:
                infer_upload(
                    {"video": ("v.mp4", b"1", "video/mp4")},
                    {"fusion_method": "average"},
                )
            assert "不完整" in str(exc.value)
