import pytest
import fakeredis
from unittest.mock import patch
from fastapi.testclient import TestClient

# Create a shared fake redis instance
fake_redis = fakeredis.FakeRedis()


@pytest.fixture(autouse=True)
def clear_redis():
    fake_redis.flushall()
    yield
    fake_redis.flushall()


@pytest.fixture
def client():
    with patch("redis.Redis", return_value=fake_redis):
        # Import here so the patch is active during module-level redis.Redis() call
        import importlib
        import sys
        # Remove cached module so it re-runs with patched redis
        if "main" in sys.modules:
            del sys.modules["main"]
        import main
        return TestClient(main.app)


def test_create_job_returns_job_id(client):
    """POST /jobs should return a job_id."""
    response = client.post("/jobs")
    assert response.status_code == 200
    assert "job_id" in response.json()


def test_create_job_status_is_queued(client):
    """Newly created job should have status 'queued'."""
    job_id = client.post("/jobs").json()["job_id"]
    resp = client.get(f"/jobs/{job_id}")
    assert resp.status_code == 200
    assert resp.json()["status"] == "queued"


def test_get_nonexistent_job_returns_error(client):
    """Unknown job_id should return an error."""
    resp = client.get("/jobs/does-not-exist")
    assert resp.status_code == 200
    assert "error" in resp.json()


def test_health_returns_ok(client):
    """GET /health should return status ok."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_job_id_is_uuid_format(client):
    """job_id should be a valid UUID (36 chars with dashes)."""
    job_id = client.post("/jobs").json()["job_id"]
    assert len(job_id) == 36
    assert job_id.count("-") == 4


def test_job_pushed_to_queue(client):
    """Creating a job should push job_id to the Redis 'jobs' queue."""
    job_id = client.post("/jobs").json()["job_id"]
    queued = fake_redis.lrange("jobs", 0, -1)
    assert job_id.encode() in queued
