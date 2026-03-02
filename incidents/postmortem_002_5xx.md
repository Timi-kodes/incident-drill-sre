# Postmortem 002 - 5xx Burst Drill

## Summary
A simulated 5xx burst was introduced by setting `fail_rate=0.5` on `/orders`. The high error rate alert fired after sustained failures. Mitigation was completed by resetting `fail_rate=0`.

## Customer Impact
During the drill window, approximately half of requests to `/orders` returned HTTP 500. Simulated users experienced intermittent failed requests and retries.

## Detection
- **Source:** Prometheus alert `HighErrorRate`
- **Detection Time (UTC):** 2026-03-02 12:08

## Timeline (UTC)
- `2026-03-02 12:05` - Baseline traffic running through `/orders`.
- `2026-03-02 12:06` - Triggered chaos: `fail_rate=0.5`.
- `2026-03-02 12:08` - `HighErrorRate` entered firing state.
- `2026-03-02 12:09` - Triage sampled responses and confirmed ~50% failures.
- `2026-03-02 12:10` - Mitigation executed: `fail_rate=0`.
- `2026-03-02 12:11` - Alert resolved; error rate returned to normal.

## Root Cause
Intentional chaos configuration applied probabilistic failure responses in the `/orders` request path.

## What Went Well
- Error-rate alerting worked as expected under sustained failure.
- Triage workflow quickly distinguished application-induced 500s from dependency errors.
- Mitigation command was simple and low-risk.

## What Went Poorly
- No single command existed to print current chaos state in a human-readable format.
- Drill notes were initially captured in ad-hoc shell history before being structured in timeline format.

## Action Items
- [ ] Add a `make status` helper that prints current chaos settings and recent HTTP code mix.  
  **Owner:** Timi Afolabi  
  **Due Date (UTC):** 2026-03-09
- [ ] Add alert annotation to include a direct query hint for 5xx ratio in Prometheus UI.  
  **Owner:** Timi Afolabi  
  **Due Date (UTC):** 2026-03-16
- [ ] Schedule monthly tabletop review of top two likely failure modes and mitigation time.  
  **Owner:** Timi Afolabi  
  **Due Date (UTC):** 2026-03-16
