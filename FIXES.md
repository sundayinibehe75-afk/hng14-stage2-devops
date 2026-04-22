# Bug Fixes & Changes

Every issue found in the starter code, with file, line, problem, and fix.

---

## 1. `api/main.py` — Redis hardcoded to `localhost`

**Line:** 9
**Problem:** `redis.Redis(host="localhost", port=6379)` — hardcoded hostname will never resolve inside a Docker network. The Redis container is reachable by its service name, not `localhost`.
**Fix:** Changed to read `REDIS_HOST`, `REDIS_PORT`, and `REDIS_PASSWORD` from environment variables, defaulting to `redis` / `6379`.

---

## 2. `api/main.py` — Redis connection ignores password

**Line:** 9
**Problem:** No `password` argument passed to `redis.Redis(...)`. The Redis instance is configured with `requirepass`, so every command would fail with `NOAUTH Authentication required`.
**Fix:** Added `password=REDIS_PASSWORD` sourced from the `REDIS_PASSWORD` environment variable.

---

## 3. `api/main.py` — Queue key mismatch (`"job"` vs `"jobs"`)

**Line:** 12
**Problem:** `r.lpush("job", job_id)` pushes to key `"job"`, but the worker pops from `"jobs"` (after fix). Even in the original worker, the key was `"job"` — but this is a latent inconsistency that would break if either side was changed independently.
**Fix:** Standardised both sides to use the key `"jobs"` for clarity and consistency.

---

## 4. `api/main.py` — No `/health` endpoint

**Problem:** Docker `HEALTHCHECK` and `depends_on: condition: service_healthy` require a health endpoint. None existed.
**Fix:** Added `GET /health` that calls `r.ping()` to verify Redis connectivity and returns `{"status": "ok"}`.

---

## 5. `worker/worker.py` — Redis hardcoded to `localhost`

**Line:** 6
**Problem:** Same as api/main.py — `redis.Redis(host="localhost", port=6379)` fails inside Docker.
**Fix:** Read `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD` from environment variables.

---

## 6. `worker/worker.py` — Redis connection ignores password

**Line:** 6
**Problem:** No password passed; all Redis commands would fail with auth error.
**Fix:** Added `password=REDIS_PASSWORD` from environment variable.

---

## 7. `worker/worker.py` — No graceful shutdown handling

**Problem:** The `while True` loop has no signal handling. When Docker sends `SIGTERM` to stop the container, the process is killed immediately, potentially mid-job. This is bad practice for containerised workloads.
**Fix:** Added `signal.signal(SIGTERM, ...)` and `signal.signal(SIGINT, ...)` handlers that set a `running = False` flag, allowing the current job to finish before exiting.

---

## 8. `frontend/app.js` — API URL hardcoded to `localhost`

**Line:** 6
**Problem:** `const API_URL = "http://localhost:8000"` — `localhost` inside a container refers to the container itself, not the API service. Requests to the API would fail with connection refused.
**Fix:** Changed to `process.env.API_URL || "http://api:8000"` so it reads from the environment variable injected by Docker Compose.

---

## 9. `frontend/app.js` — No `/health` endpoint

**Problem:** No health endpoint for Docker `HEALTHCHECK`.
**Fix:** Added `GET /health` returning `{"status": "ok"}`.

---

## 10. `frontend/app.js` — Port hardcoded

**Line:** 28
**Problem:** `app.listen(3000, ...)` — port is hardcoded, not configurable via environment.
**Fix:** Changed to `process.env.PORT || 3000`.

---

## 11. `api/.env` — Secrets committed to the repository

**Problem:** `api/.env` containing `REDIS_PASSWORD=supersecretpassword123` was committed to the repository. This is a critical security violation — credentials in git history are permanently exposed.
**Fix:** Deleted `api/.env`. Added `.env` to `.gitignore`. Added `.env.example` with placeholder values. All secrets must be provided at runtime via environment variables or CI secrets.

---

## 12. `api/requirements.txt` — No pinned dependency versions

**Problem:** `fastapi`, `uvicorn`, `redis` with no version pins. Builds are non-reproducible; a future breaking release of any package would silently break the application.
**Fix:** Pinned all versions: `fastapi==0.111.0`, `uvicorn==0.29.0`, `redis==5.0.4`, `httpx==0.27.0`.

---

## 13. `worker/requirements.txt` — No pinned dependency versions

**Problem:** Same as above — `redis` with no version pin.
**Fix:** Pinned to `redis==5.0.4`.

---

## 14. `frontend/package.json` — Missing `lint` and `test` scripts

**Problem:** No `lint` or `test` scripts defined. The CI pipeline requires `npm run lint` to work.
**Fix:** Added `"lint": "eslint app.js"` and `"test": "echo \"No frontend tests\" && exit 0"`. Added `eslint` as a dev dependency.

---

## 15. All services — Running as root inside containers

**Problem:** No `USER` instruction in any Dockerfile. All processes ran as root, which is a security risk and violates the task requirements.
**Fix:** Added a non-root system user (`appuser`) in each Dockerfile and switched to it with `USER appuser` before the `CMD`.

---

## 16. All services — No multi-stage builds

**Problem:** No Dockerfiles existed at all in the starter repo. The task requires multi-stage builds so build tools don't end up in production images.
**Fix:** All three Dockerfiles use a `builder` stage to install dependencies and a lean final stage that only copies the installed packages and application code.

---

## 17. All services — No `HEALTHCHECK` in Dockerfiles

**Problem:** Required by the task and by `depends_on: condition: service_healthy` in Compose.
**Fix:** Added `HEALTHCHECK` instructions to all three Dockerfiles.

---

## 18. `docker-compose.yml` — Did not exist

**Problem:** No Compose file in the starter repo.
**Fix:** Created `docker-compose.yml` with: named internal network, Redis not exposed on host, `depends_on` with `condition: service_healthy`, all config via environment variables, CPU and memory limits on every service.
