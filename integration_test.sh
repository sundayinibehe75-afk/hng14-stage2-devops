#!/usr/bin/env bash
set -euo pipefail

FRONTEND_URL="${FRONTEND_URL:-http://localhost:3000}"
TIMEOUT="${INTEGRATION_TIMEOUT:-60}"
POLL_INTERVAL=2

echo "==> Submitting a job to $FRONTEND_URL/submit"
RESPONSE=$(curl -sf -X POST "$FRONTEND_URL/submit")
echo "Response: $RESPONSE"

JOB_ID=$(echo "$RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['job_id'])")
echo "==> Job ID: $JOB_ID"

echo "==> Polling for completion (timeout: ${TIMEOUT}s)"
DEADLINE=$((SECONDS + TIMEOUT))

while [ $SECONDS -lt $DEADLINE ]; do
  STATUS_RESP=$(curl -sf "$FRONTEND_URL/status/$JOB_ID")
  STATUS=$(echo "$STATUS_RESP" | python3 -c "import sys,json; print(json.load(sys.stdin).get('status','unknown'))")
  echo "  status = $STATUS"

  if [ "$STATUS" = "completed" ]; then
    echo "==> Job completed successfully"
    exit 0
  fi

  sleep "$POLL_INTERVAL"
done

echo "==> ERROR: Job did not complete within ${TIMEOUT}s"
exit 1
