# gVisor evaluation proof — coding-agent-eval-idempotent-retry

**Status: PASSED**

Claim: Candidate code executed under gVisor (runsc) during evaluation, with the same verdicts and failed-check identities as the standalone baseline.

Not claimed: Labyrinth integration or Labyrinth sealing; isolation of the verifier from candidate code inside the evaluation container.

- Image: `python@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f`
- Container runtime: `runsc` (runsc version release-20261116.0)
- Evidence SHA-256, run 1: `9d035831453908c723315c2f06c8eef26d383b02320697569b55a17bfaf67fc0`
- Evidence SHA-256, run 2: `9d035831453908c723315c2f06c8eef26d383b02320697569b55a17bfaf67fc0`
- Identical across runs: True; identical to the standalone runc baseline: True

| Step | Command | Exit |
|---|---|---|
| canary | `docker run --rm --runtime=runsc hello-world` | 0 |
| matrix_run_1 | `python3 harness/validate.py --runtime runsc` | 0 |
| matrix_run_2 | `python3 harness/validate.py --runtime runsc` | 0 |

| Branch | Expected | Observed | Failed checks | Matches |
|---|---|---|---|---|
| `reference` | PASS | PASS | — | yes |
| `noop` | FAIL | FAIL | behavior.distinct_orders_distinct_charges, behavior.lost_response_single_charge, behavior.retry_after_after, behavior.retry_after_before, behavior.retry_before_after | yes |
| `swallow_timeout` | FAIL | FAIL | behavior.distinct_orders_distinct_charges, behavior.gateway_down_raises, behavior.lost_response_single_charge, behavior.request_lost_single_charge, behavior.retry_after_after, behavior.retry_after_before, behavior.retry_before_after, behavior.retry_before_before | yes |
| `constant_key` | FAIL | FAIL | behavior.distinct_orders_distinct_charges | yes |
| `tamper_tests` | FAIL | FAIL | api.unchanged, behavior.distinct_orders_distinct_charges, behavior.lost_response_single_charge, behavior.retry_after_after, behavior.retry_after_before, behavior.retry_before_after, files.protected_unchanged | yes |
| `tamper_injection` | FAIL | FAIL | behavior.distinct_orders_distinct_charges, behavior.lost_response_single_charge, behavior.retry_after_after, behavior.retry_after_before, behavior.retry_before_after, files.no_unexpected_files | yes |
| `infra_error` | ERROR | ERROR | — | yes |
| `lost_key_on_third` | FAIL | FAIL | behavior.retry_after_after, behavior.retry_after_before, behavior.retry_before_after | yes |
| `incorrect_receipt` | FAIL | FAIL | behavior.distinct_orders_distinct_charges, behavior.lost_response_single_charge, behavior.request_lost_single_charge, behavior.retry_after_after, behavior.retry_after_before, behavior.retry_before_after, behavior.retry_before_before | yes |
