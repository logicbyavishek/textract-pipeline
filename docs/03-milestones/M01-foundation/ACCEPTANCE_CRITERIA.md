# M01 acceptance criteria
All entries start pending. A skipped check is not a pass.

| ID | Criterion | Evidence required |
|---|---|---|
| AC01 | Architecture, state model, contracts and approved decisions available; open items tracked | Review Batches 1–3 and ADR-0005; update stale status labels or cross-reference approvals |
| AC02 | Local package reproducible under Python 3.12 | uv sync --locked and package import exit 0 |
| AC03 | Settings validated, secrets protected | Unit tests for defaults, overrides, invalid values and missing service settings; review .gitignore |
| AC04 | AWS factory and diagnostics safe | Mocked tests; approved live STS, S3 HeadBucket and ingestion SQS GetQueueAttributes success |
| AC05 | PostgreSQL connectivity verified | Mocked tests and live SELECT 1 against approved local database |
| AC06 | Structured logging correct | JSON and correlation tests; no secret leakage; no duplicate handlers |
| AC07 | Offline test and quality checks pass | pytest, Ruff lint and format results |
| AC08 | Scope maintained | Diff review: no M02–M06 implementation, no secrets or real documents |
| AC09 | Documentation current | README, status, test evidence, changelog and completion report reviewed |
| AC10 | Owner review and Git checkpoint | Commit hash and clean or explicitly explained working tree |

Result queue live check is required only if already approved/configured; otherwise defer to M04. Textract authorization is not an M01 live gate. Missing AWS resources or PostgreSQL access block full M01 closure; record implementation-ready but verification-blocked status. No acceptance waiver without explicit owner decision and recorded rationale.
