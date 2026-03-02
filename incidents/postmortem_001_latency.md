# Postmortem 001 - Latency Spike Drill

## Summary
A simulated latency spike was introduced on the `/orders` endpoint by enabling `latency_ms=1200`. The p95 latency alert fired after the rule hold period. Mitigation was completed by disabling latency chaos.

## Customer Impact
During the drill window, requests to `/orders` experienced approximately 1.2s additional server-side delay. Simulated end users would see slow page/API responses but mostly successful responses.

## Detection
- **Source:** Prometheus alert `HighLatencyP95`
- **Detection Time (UTC):** 2026-03-02 11:03

## Timeline (UTC)
- `2026-03-02 11:00` - Load loop running; baseline latency normal.
- `2026-03-02 11:01` - Triggered chaos: `latency_ms=1200`.
- `2026-03-02 11:03` - `HighLatencyP95` entered firing state.
- `2026-03-02 11:04` - Triage confirmed chaos setting as cause.
- `2026-03-02 11:05` - Mitigation executed: `latency_ms=0`.
- `2026-03-02 11:06` - Alert resolved; latency returned to baseline.

## Root Cause
Intentional chaos configuration injected 1200ms of fixed delay in application request handling for `/orders`.

## What Went Well
- Alerting detected the condition quickly.
- Runbook provided clear, actionable steps.
- Mitigation path was immediate and reversible.

## What Went Poorly
- No automated annotation existed to indicate a drill was active.
- Initial triage did not include an immediate explicit check of current chaos state.

## Action Items
- [ ] Add a dashboard panel that displays current chaos state.  
  **Owner:** Timi Afolabi  
  **Due Date (UTC):** 2026-03-09
- [ ] Add a startup smoke-check script for latency and error baseline before drills.  
  **Owner:** Timi Afolabi  
  **Due Date (UTC):** 2026-03-16
- [ ] Run weekly 15-minute drill cadence and track mean time to mitigation.  
  **Owner:** Timi Afolabi  
  **Due Date (UTC):** 2026-03-16
