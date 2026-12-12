# M01 test plan
Use synthetic data only. Default tests must run offline with no AWS or PostgreSQL credentials. Inject factories or use botocore Stubber; never contact metadata endpoints in tests (set AWS_EC2_METADATA_DISABLED=true in test fixtures and isolate credential environment).

| Test group | Cases | Expected |
|---|---|---|
| Package | Import package and implemented modules | No network, settings loading or logging side effects |
| Settings | Defaults, env overrides, invalid log level, invalid positive limits, missing region/DSN for requested checks, malformed queue URL | Valid values accepted; invalid rejected safely |
| AWS | Injected session, region/profile forwarding, timeout/retry configuration, STS/S3/SQS success and access denied | Correct calls; sanitized failure; no mutation |
| PostgreSQL | Fake connection/cursor, SELECT 1, connect/query failure | Resources closed, bounded timeouts, sanitized failure |
| Logging | JSON parsing, UTC timestamp, correlation ID, repeated configuration, synthetic secret in error path | Correct fields; no duplicated handlers or secret disclosure |
| Diagnostics | No flags, each flag, both flags, missing resources, failed checks | No default network; correct PASS/FAIL/SKIPPED and exit codes |

Run: uv run pytest -m 'not integration'; uv run ruff check .; uv run ruff format --check .; record actual commands and exit codes. Live checks only after explicit approval: uv run python scripts/check_environment.py --aws; uv run python scripts/check_environment.py --db. Verify approved region/profile, bucket, queue and local database before running. Record date, sanitized target alias, check status and failure category. Never include DSN, tokens, account IDs or document data. Do not submit Textract jobs. End-to-end pipeline tests belong to later milestones.
