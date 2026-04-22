# hng14-stage2-devops

A containerised job processing system with a full CI/CD pipeline.

## Services

| Service  | Description                              | Port (host) |
|----------|------------------------------------------|-------------|
| frontend | Node.js UI — submit and track jobs       | 3000        |
| api      | Python/FastAPI — create jobs, get status | internal    |
| worker   | Python — processes jobs from Redis queue | internal    |
| redis    | Job queue and status store               | internal    |

Redis, the API, and the worker are on an internal Docker network and are **not** reachable from the host directly.

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) >= 24
- [Docker Compose](https://docs.docker.com/compose/) >= 2.20 (included with Docker Desktop)
- Git

---

## Bring the stack up from scratch

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/hng14-stage2-devops.git
cd hng14-stage2-devops
```

### 2. Create your `.env` file

```bash
cp .env.example .env
```

Edit `.env` and set a strong Redis password:

```
REDIS_PASSWORD=your_secure_password_here
FRONTEND_PORT=3000
```

### 3. Build and start all services

```bash
docker compose up --build -d
```

### 4. Verify everything is healthy

```bash
docker compose ps
```

All four services should show `healthy` status. This may take up to 30 seconds on first run while health checks initialise.

Expected output:

```
NAME                STATUS
...-redis-1         Up X seconds (healthy)
...-api-1           Up X seconds (healthy)
...-worker-1        Up X seconds (healthy)
...-frontend-1      Up X seconds (healthy)
```

### 5. Open the dashboard

Navigate to [http://localhost:3000](http://localhost:3000) in your browser.

Click **Submit New Job** — the job will appear with status `queued`, then change to `completed` within a few seconds.

---

## Stopping the stack

```bash
docker compose down
```

To also remove the Redis volume:

```bash
docker compose down -v
```

---

## Running tests locally

```bash
cd api
pip install -r requirements.txt -r requirements-dev.txt
pytest tests/ -v --cov=. --cov-report=term
```

---

## CI/CD Pipeline

The GitHub Actions pipeline (`.github/workflows/ci-cd.yml`) runs these stages in strict order on every push:

1. **lint** — flake8 (Python), eslint (JavaScript), hadolint (Dockerfiles)
2. **test** — pytest with coverage report uploaded as artifact
3. **build** — builds all three images, tags with git SHA + `latest`, pushes to local registry
4. **security-scan** — Trivy scans all images, fails on any CRITICAL finding, uploads SARIF
5. **integration-test** — brings full stack up, submits a job, polls until `completed`, tears down
6. **deploy** — runs on `main` only; performs a rolling update with 60s health check timeout

A failure in any stage stops all subsequent stages.

---

## Environment Variables

See `.env.example` for all required variables.

| Variable         | Description                        | Default  |
|------------------|------------------------------------|----------|
| `REDIS_PASSWORD` | Password for Redis authentication  | required |
| `FRONTEND_PORT`  | Host port to expose the frontend   | `3000`   |
