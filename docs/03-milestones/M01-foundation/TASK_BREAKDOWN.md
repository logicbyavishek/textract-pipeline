# M01 implementation tasks
Estimates are hands-on effort, excluding installation, access approval and troubleshooting delays. Earlier M01-T01–T06 architecture work is prepared, not independently verified in the local repository.

| Task | Objective / dependencies | Approach and affected files | Acceptance / tests / failure risks |
|---|---|---|---|
| T07 | Package initialization; Git, uv, Python available | pyproject.toml, uv.lock, .python-version, package init; uv src layout | Locked sync and import succeed; existing scaffold preserved; interpreter or dependency resolution failure |
| T08 | Settings; T07 | core/config.py, .env.example; Pydantic Settings | Valid/invalid/missing values tested; no secret leakage or import-time loading |
| T09a | AWS factory; T08 | infrastructure/aws/session.py; Boto3, explicit region and optional profile | Stubbed factory tests; missing credentials, wrong region and expired token handled |
| T09b | PostgreSQL probe; T08 | infrastructure/persistence/connection.py; psycopg 3 | SELECT 1, connection closed; unavailable server, bad DSN and timeout tested |
| T10 | Structured logs; T07–08 | core/logging.py; stdlib JSON formatter | JSON parse, correlation ID, no duplicate handlers or secret fields |
| T11 | Test and diagnostics foundation; T08–10 | scripts/check_environment.py, tests/unit, tests/integration; pytest, botocore Stubber, Ruff | Offline tests pass; explicit live opt-in; failures return nonzero |
| T12–13 | Documentation and closure; all above | README, AGENTS.md (Batch 5), docs, changelog | Evidence and acceptance checklist reviewed; no false completion; commit only after owner approval |

Total: Each task is done only when its acceptance checks pass, affected files are documented and failures are tracked. No new business features are authorized.
