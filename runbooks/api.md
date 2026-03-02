# Orders API Runbook

## Service
- **Name:** Orders API
- **Purpose:** Simulated API for incident drills

## Key Links
- API: http://localhost:8000/orders
- Health: http://localhost:8000/health
- Prometheus Alerts: http://localhost:9090/alerts
- Prometheus Targets: http://localhost:9090/targets
- Grafana: http://localhost:3000

## Immediate Checks
1. Confirm service health:
   - `curl -i http://localhost:8000/health`
2. Confirm recent error rates and latency in Prometheus:
   - 5xx rate on `/orders`
   - p95 latency on `/orders`
3. Verify active alerts in Prometheus UI (`/alerts`).

## Triage
- If `HighLatencyP95` is firing:
  - Check whether latency chaos is enabled:
    - Inspect recent operator commands and API logs for `/chaos` updates:
      - `docker compose logs --tail=200 api`
  - Inspect recent container usage:
    - `docker stats --no-stream`
  - Check for recent config/code changes.

- If `HighErrorRate` is firing:
  - Sample failing responses:
    - `for i in {1..10}; do curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/orders; done`
  - Check if `fail_rate` or `dep_timeout` chaos is enabled.
  - Review API logs:
    - `docker compose logs --tail=100 api`

## Mitigation
1. Disable all chaos modes:
   - `curl -X POST "http://localhost:8000/chaos?latency_ms=0&fail_rate=0&dep_timeout=false"`
2. If service appears stuck, restart API container:
   - `docker compose restart api`
3. Re-check health and alert status.

## Escalation
- If symptoms persist longer than 10 minutes after mitigation, open an incident and page engineering (real production workflow).
