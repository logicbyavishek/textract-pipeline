# M01 implementation specification
Status: proposed implementation details; accepted architecture decisions are in ADR-0005. Read AGENTS.md when supplied, all project baseline docs, architecture, ADRs, integration and security docs before editing. If conflicting requirements affect implementation, stop that portion and report the conflict. Preserve existing user changes.

## 1. Package and dependencies
Use Python >=3.12,<3.13, uv, src/textract_pipeline layout and a build backend supported by uv (proposed hatchling). Inspect existing files before initialization; do not run a destructive init. Commit uv.lock and .python-version; use uv sync --locked after lock creation. Runtime dependencies: boto3, pydantic-settings, psycopg[binary] (local Windows convenience; reassess deployment build in M06). Dev group: pytest, ruff. Do not introduce ORM, web framework, Docker or migration tooling in M01. Add __init__.py only for implemented packages. No import-time network, settings instantiation or logging setup.

## 2. Settings
Implement core/config.py with explicit load_settings() and Pydantic Settings. Proposed environment contract:

| Variable | Validation / default |
|---|---|
| APP_ENV | local/dev/test/prod; local |
| LOG_LEVEL | DEBUG/INFO/WARNING/ERROR/CRITICAL; INFO |
| AWS_REGION | required for AWS diagnostics; no guessed region |
| AWS_PROFILE | optional; standard SDK credential chain if absent |
| S3_BUCKET | optional until approved live S3 check |
| SQS_INGESTION_QUEUE_URL | optional until approved live ingestion queue check |
| SQS_RESULT_QUEUE_URL | optional until approved live result queue check |
| DATABASE_URL | optional SecretStr until database check; PostgreSQL URI or libpq DSN |
| PDF_MAX_PAGES | positive integer; 50 |
| RETENTION_SECONDS | positive integer; 3600 |
| AWS_CONNECT_TIMEOUT_SECONDS | positive integer; proposed 5 |
| AWS_READ_TIMEOUT_SECONDS | positive integer; proposed 10 |
| DB_CONNECT_TIMEOUT_SECONDS | positive integer; proposed 5 |

Use environment variables over optional local .env; .env.example contains placeholders only. Missing service-specific settings must fail that requested check clearly, not prevent offline tests. Validate queue URL scheme HTTPS and nonempty configured identifiers; do not infer account or region. Do not hardcode credentials, print settings dumps, or log raw validation inputs. Future ZIP/PDF size limits and retry policies remain unresolved; do not invent them. Ensure .gitignore protects .env and credentials; keep .env.example and uv.lock tracked.

## 3. AWS foundation
Implement infrastructure/aws/session.py: explicit session factory using configured region/profile and standard Boto3 credential provider chain. Client factory accepts injected session for testing; configure botocore timeouts and bounded standard retries (proposed total_max_attempts=3). Create clients only on explicit calls. No resource creation, queue receive/delete, S3 writes or Textract calls. Do not claim Textract permissions verified from STS. Use synthetic values and injected sessions in tests.

## 4. Persistence
Implement infrastructure/persistence/connection.py: explicit psycopg connection factory with connect timeout; use context managers, close connections, and execute SELECT 1 only in probe. Set bounded statement timeout for probe (proposed 5 seconds). No business tables, migrations or persistent writes. Local PostgreSQL installation/database creation is owner-controlled. Never log DSN or raw driver exceptions. No production TLS assumptions: document local-only configuration; require approved TLS policy before remote production access.

## 5. Logging
Implement core/logging.py with standard-library JSON formatter and explicit configure_logging. Include UTC timestamp, level, logger, event/message and optional correlation_id; use an allowlist for structured context. Repeated configuration must not duplicate handlers. Use controlled event messages, not raw exceptions, credentials, filenames, document content or SDK payloads. No global logging changes on import.

## 6. Diagnostics
Implement scripts/check_environment.py with argparse, explicit flags --aws and --db (both may be combined). Run from repository root via uv run python scripts/check_environment.py. Without flags, validate local configuration only, no network. --aws requires region, performs STS GetCallerIdentity, GetBucketLocation, a ListObjectsV2 request limited to the approved `incoming/` prefix, and GetQueueAttributes for configured approved resources; absent bucket/queue checks are reported SKIPPED, never PASS. Do not use HeadBucket because it has no Prefix parameter and conflicts with prefix-restricted ListBucket authorization. --db requires DATABASE_URL and SELECT 1. Report each check PASS/FAIL/SKIPPED, sanitized error category, no account/ARN or credentials. Return nonzero on requested check failure; missing required service settings fail the corresponding check. No live checks in default pytest. Do not run live diagnostics without owner approval of target resources.

## 7. Quality and handoff
Configure pytest testpaths and integration marker, Ruff lint and format settings. Run uv sync --locked, uv run ruff check ., uv run ruff format --check ., uv run pytest -m 'not integration'. Record commands, exit codes and counts. Live diagnostics are separate evidence. Update README with Windows PowerShell setup and exact commands, PROJECT_STATUS.md, TEST_RESULTS.md, DEVELOPMENT_LOG.md, COMPLETION_REPORT.md and CHANGELOG.md. Do not mark accepted or complete without evidence. Do not commit or push without owner instruction. Report files changed, tests, blockers and deviations.

## Authoritative owner contract ? 2026-12-16

This addendum supersedes conflicting proposals above. Approved development
region is ap-south-1. Existing resource identifiers come from the owner's local
configuration; .env.example contains the approved non-secret configuration
contract, with blank/commented credentials and blank DATABASE_URL.

Additional canonical settings are optional AWS_ACCESS_KEY_ID and
AWS_SECRET_ACCESS_KEY (complete pair), optional AWS_SESSION_TOKEN and AWS_PROFILE,
TEXTRACT_SNS_TOPIC_ARN, TEXTRACT_NOTIFICATION_ROLE_ARN and
SQS_READ_TIMEOUT_SECONDS=30. SQS timeout must exceed the 20-second long poll;
other AWS read/connect defaults remain 10/5 seconds. Environment overrides dotenv.
A blank DATABASE_URL means unconfigured. Neither imports nor offline diagnostics
contact services. Static AWS credentials remain optional for role-based deployment.

Approved persistence is existing RDS PostgreSQL 18, database textract_dev.
Runtime uses textract_app with verify-full and certificates/global-bundle.pem,
resolved relative to the configuration directory. No IP hostname, hostaddr
override or service override is accepted. The owner-run bootstrap may create
only a missing restricted runtime login and grant CONNECT. Existing role
passwords/grants are preserved. Administrative password input is hidden and never
saved. Temporary RDS_ENDPOINT is bootstrap-only and removed after runtime setup.
This narrow owner authorization supersedes the earlier blanket no-persistent-write
restriction solely for the runtime role; no business tables, databases, AWS
resources, IAM changes or future milestone code are authorized.

scripts/verify_infrastructure.py separates --aws and --db. The AWS check adds
read-only bucket location and incoming/ prefix listing, both approved queues,
STS user verification and local notification consistency. Database verification
checks runtime identity, SELECT 1, TLS session, memberships and effective/PUBLIC
privileges. Unavailable server-enforcement metadata remains unverified.
The bootstrap requires an owner terminal; chat is never a password input method.
See [current evidence](VERIFICATION_2026-12-16.md) for actual results and blockers.


