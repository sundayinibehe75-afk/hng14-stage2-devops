import pytest
import fakeredis
import unittest.mock as mock
import importlib
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

fake_redis_instance = fakeredis.FakeRedis()


def reload_app():
    """Reload main module with patched Redis and return a TestClient."""
    from fastapi.testclient import TestClient
    with mock.patch("redis.Redis", return_value=fake_redis_instance):
        import main
        importlib.reload(main)
        return TestClient(main.app)


@pytest.fixture(autouse=True)
def flush_redis():
    fake_redis_instance.flushall()


def test_create_job():
    """POST /jobs should return a valid UUID job_id."""
    client = reload_app()
    response = client.post("/jobs")
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert len(data["job_id"]) == 36  # UUID4 format


def test_get_job_status_after_create():
    """GET /jobs/{id} should return status 'queued' for a newly created job."""
    client = reload_app()
    job_id = client.post("/jobs").json()["job_id"]
    resp = client.get(f"/jobs/{job_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["job_id"] == job_id
    assert data["status"] == "queued"


def test_get_nonexistent_job():
    """GET /jobs/{id} for an unknown id should return an error key."""
    client = reload_app()
    resp = client.get("/jobs/does-not-exist")
    assert resp.status_code == 200
    assert "error" in resp.json()


def test_health_endpoint():
    """GET /health should return {'status': 'ok'}."""
    client = reload_app()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_job_pushed_to_redis_queue():
    """Creating a job should push the job_id onto the 'jobs' Redis list."""
    client = reload_app()
    job_id = client.post("/jobs").json()["job_id"]
    queued = fake_redis_instance.lrange("jobs", 0, -1)
    assert job_id.encode() in queued
