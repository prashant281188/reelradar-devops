from app import create_app


def test_home_page_renders_reelradar():
    app = create_app("testing")
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"reel" in response.data.lower()
    assert b"Tonight" in response.data


def test_health_endpoint_returns_ok():
    app = create_app("testing")
    client = app.test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"
    assert response.get_json()["application"] == "reelradar"
