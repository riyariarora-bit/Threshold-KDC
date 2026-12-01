from fastapi.testclient import TestClient
from api import app, kdc

client = TestClient(app)


def setup_function():
    # Reset the in-memory manager before each API test.
    kdc._controllers.clear()
    kdc._secret = None


def register_five():
    for number in range(1, 6):
        response = client.post(
            "/controllers/register",
            json={"controller_id": f"node-{number}"},
        )
        assert response.status_code == 201


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_register_and_list_controllers():
    response = client.post("/controllers/register", json={"controller_id": "node-a"})
    assert response.status_code == 201
    listing = client.get("/controllers").json()
    assert listing["registered"] == 1


def test_key_generation_requires_all_controllers():
    client.post("/controllers/register", json={"controller_id": "node-a"})
    response = client.post("/keys/generate")
    assert response.status_code == 400


def test_generate_and_reconstruct_with_three_active_shares():
    register_five()
    generated = client.post("/keys/generate")
    assert generated.status_code == 200
    recovered = client.post("/keys/reconstruct")
    assert recovered.status_code == 200
    assert recovered.json()["recovered_secret"].isdigit()


def test_reconstruction_fails_below_threshold():
    register_five()
    assert client.post("/keys/generate").status_code == 200
    for node in ("node-1", "node-2", "node-3"):
        response = client.patch(
            f"/controllers/{node}/status",
            json={"active": False},
        )
        assert response.status_code == 200
    response = client.post("/keys/reconstruct")
    assert response.status_code == 400
