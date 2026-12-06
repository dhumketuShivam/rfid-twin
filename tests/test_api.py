from fastapi.testclient import TestClient

from backend.api.main import create_app


def make_client(tmp_path):
    app = create_app(db_path=str(tmp_path / "test.db"), n_per_class=100)
    return TestClient(app)


def test_health(tmp_path):
    with make_client(tmp_path) as client:
        assert client.get("/health").json() == {"status": "ok"}


def test_simulate_returns_detection_and_stores_session(tmp_path):
    with make_client(tmp_path) as client:
        response = client.post("/simulate", json={"scenario": "relay"})
        assert response.status_code == 200
        body = response.json()
        assert body["true_label"] == "relay"
        assert set(body["detection"]) == {
            "predicted_label", "confidence", "is_anomaly", "anomaly_score"}

        sessions = client.get("/sessions").json()
        assert len(sessions) == 1
        assert sessions[0]["id"] == body["id"]


def test_unknown_scenario_is_rejected(tmp_path):
    with make_client(tmp_path) as client:
        assert client.post("/simulate", json={"scenario": "teleport"}).status_code == 422


def test_stats_count_sessions_per_scenario(tmp_path):
    with make_client(tmp_path) as client:
        for _ in range(3):
            client.post("/simulate", json={"scenario": "normal"})
        client.post("/simulate", json={"scenario": "replay"})
        stats = client.get("/stats").json()
        assert stats["normal"]["sessions"] == 3
        assert stats["replay"]["sessions"] == 1


def test_websocket_streams_analysed_sessions(tmp_path):
    with make_client(tmp_path) as client:
        with client.websocket_connect("/ws/stream?count=3&interval=0.05") as ws:
            messages = [ws.receive_json() for _ in range(3)]

        for message in messages:
            assert message["true_label"] in {"normal", "relay", "replay", "skimming"}
            assert "detection" in message
        assert len(client.get("/sessions").json()) == 3


def test_alert_is_raised_when_either_model_flags_the_session(tmp_path):
    with make_client(tmp_path) as client:
        body = client.post("/simulate", json={"scenario": "replay"}).json()
        d = body["detection"]
        assert body["alert"] == (d["is_anomaly"] or d["predicted_label"] != "normal")