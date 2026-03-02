# Incident Drill + Postmortem Lab (Python, Prometheus, Grafana, Docker)

This is a small, local, production-like incident response lab. It demonstrates end-to-end incident handling for detection, triage, mitigation, and post-incident documentation.

## Architecture

- **API service (FastAPI):** Exposes `/health`, `/orders`, `/metrics`, and `/chaos`.
- **Prometheus:** Scrapes API metrics and evaluates alert rules.
- **Grafana:** Visualizes metrics (manual Prometheus datasource setup).

## Repository Layout

```text
incident-drill-sre/
  app/
    main.py
    requirements.txt
    Dockerfile
  ops/
    prometheus.yml
    alert_rules.yml
    grafana/
      provisioning/
  runbooks/
    api.md
  incidents/
    timeline_template.md
    postmortem_001_latency.md
    postmortem_002_5xx.md
  docker-compose.yml
  README.md
```

## Prerequisites

- Docker
- Docker Compose (`docker compose`)

## Start the Stack

From repo root:

```bash
docker compose up --build
```

## Local URLs

- API: `http://localhost:8000/orders`
- Health: `http://localhost:8000/health`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (default login: `admin/admin`)

## Grafana Datasource Setup (Manual)

In Grafana:

1. Go to **Connections** -> **Data sources**.
2. Add **Prometheus**.
3. Set URL to: `http://prometheus:9090`.
4. Save & test.

## Generate Load

Run in another terminal:

```bash
while true; do curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/orders; sleep 0.2; done
```

Keep this running during drills.

## Incident Drills

### Drill A: Latency Spike

Trigger:

```bash
curl -X POST "http://localhost:8000/chaos?latency_ms=1200"
```

Expected:

- `/orders` slows down.
- Prometheus alert `HighLatencyP95` fires after ~1 minute.

Mitigate:

```bash
curl -X POST "http://localhost:8000/chaos?latency_ms=0"
```

### Drill B: 5xx Burst

Trigger:

```bash
curl -X POST "http://localhost:8000/chaos?fail_rate=0.5"
```

Expected:

- Around half of requests return HTTP 500.
- Prometheus alert `HighErrorRate` fires.

Mitigate:

```bash
curl -X POST "http://localhost:8000/chaos?fail_rate=0"
```

### Drill C: Dependency Timeout

Trigger:

```bash
curl -X POST "http://localhost:8000/chaos?dep_timeout=true"
```

Expected:

- Some requests return HTTP 504.
- Prometheus alert `HighErrorRate` fires.

Mitigate:

```bash
curl -X POST "http://localhost:8000/chaos?dep_timeout=false"
```

## Expected Alert Behavior

- Alerts evaluate every scrape interval and require `for: 1m` before firing.
- You should typically see firing state after roughly 1-2 minutes of sustained symptoms.
- Alerts should auto-resolve shortly after mitigation when rates/latency normalize.

## Resume Bullet

**Incident Drill + Postmortem Lab (Python, Prometheus, Grafana, Docker)**

- Built an incident response practice repo with alert driven detection (p95 latency, 5xx rate), runbooks, and postmortems; executed drills for latency spikes, 5xx bursts, and dependency timeouts, documenting mitigation steps and corrective actions.
