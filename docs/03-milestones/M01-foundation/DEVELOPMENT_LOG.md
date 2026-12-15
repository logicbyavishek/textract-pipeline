# Current reconciliation - 2026-12-16

READY FOR OWNER CHECKPOINT — AC01–AC09 pass on recorded evidence; AC10 remains
pending. Previous offline checks (111 tests) and prefix-scoped AWS
verification passed. The owner now reports restored RDS TCP, 16 runtime database
checks passed and PUBLIC TEMPORARY revocation committed. Owner console evidence
separately confirms `rds.force_ssl=1`; its SQL check remains unavailable, not an
automated PASS. The owner also confirmed rotation of the previously exposed
password. Preserve `sslmode=verify-full`.
See [current evidence and AC01–AC10 disposition](VERIFICATION_2026-12-16.md).

## Historical entries (superseded where conflicting)

# M01 development log

## 2026-12-12 — Planning checkpoint
- Owner reported repository tree and Git/Python/uv versions; Git status succeeded after ownership issue.
- Batches 1–3 prepared; installation and initial commit not independently verified.
- Owner approved D-01 through D-07 (ADR-0005).
- Batch 4 specification prepared; implementation and tests not run.
- Open: approved AWS region/profile and resources, local PostgreSQL availability/DSN, Batch 5 instructions, actual repository review.

## Entry template (append after each task)
Date/time; task ID; objective; files changed; decisions/deviations; commands and exit codes; test evidence; blockers; next action. Never record secrets. Do not replace historical entries.

## 2026-12-12 — T07–T13 implementation and offline verification
- Sandbox startup initially failed before commands ran. A subsequent owner-requested
  retry succeeded; implementation did not modify sandbox settings.
- Mandatory review: clean initial tree on M01-Setup, existing HEAD 5c90dfe; all required
  documents and seven M01 files present; no nested AGENTS.md. No blocking M01 conflict.
- Added Python packaging/lock, settings, JSON logging, AWS/PostgreSQL factories,
  read-only diagnostics, CLI and isolated tests. Preserved scaffold placeholders.
- Default uv cache denied access; workspace cache used. Restricted PyPI access failed.
  Both lock attempts exited 1. Approved dependency-only network access allowed lock
  creation and installation of 25 distributions, exit 0. No live AWS/DB calls.
- Initial lint reported 18 long lines, resolved by Ruff formatting. Initial tests:
  60 passed. Added S3/SQS denial coverage and SDK Stubber; final 63 passed.
- Final locked sync, imports, lint, formatting, pytest and offline diagnostics exited 0.
  Exact commands/counts and limitations are in docs/06-testing/TEST_RESULTS.md.
- Updated README, CHANGELOG, status, requirements approval cross-reference, test evidence
  and completion report. Proposed Hatchling, AWS attempts=3, AWS timeouts=5/10 and
  database timeouts=5 seconds adopted; no architectural deviation.
- T13 closure pending approved live targets, owner review and explicit Git checkpoint
  authorization. No commit, push, infrastructure or later-milestone implementation.

## 2026-12-13 — AWS STS authentication verification attempt
- Reviewed configuration, AWS session factory and diagnostics. `.env` is ignored by `.gitignore` (`.env` and `.env.*`) and `git ls-files --error-unmatch .env` reported NOT_TRACKED. `.env` contents were not read or printed.
- Corrected a deployment-compatible gap: Pydantic Settings previously ignored `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`, so Boto3 could not receive credentials stored only in `.env`. Added optional SecretStr fields; the session passes them only when both are present, otherwise it retains Boto3's normal provider chain for IAM roles.
- Authorized STS-only attempt exited 1 before network: loaded Settings did not contain both credential fields, so the safety gate made no GetCallerIdentity request. No AWS identity, account, ARN or credential value was printed.
- Owner action: verify the local file uses exact standard names `AWS_REGION`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` with non-empty values, then rerun this STS-only step. No other service check was performed. M01 is not complete.

## 2026-12-14 — AWS STS authentication verified
- Owner corrected the local credential variable names and authorized an STS-only retry.
- `.env` remained ignored and untracked. The file was not read or displayed.
- Using `load_settings()` and the existing session/client factory, optional credentials loaded successfully as SecretStr values; no credential values were printed.
- Credential mechanism: explicit settings credentials supplied to Boto3 only when both optional values are present. The normal Boto3 provider chain remains available when they are absent.
- `sts:GetCallerIdentity` returned successfully. Redacted identity validation matched the expected IAM username `textract-pipeline-dev`.
- No S3, SQS, SNS, Textract or PostgreSQL checks were performed. M01 remains incomplete pending remaining live gates and owner checkpoint.
> Earlier 2026-12-16 status (superseded): HeadBucket was denied before the accepted
> AC04 amendment. See current correction evidence at the link above.

## 2026-12-16 — Authorized M01 verification corrections
- Replaced HeadBucket in both diagnostic entry points with GetBucketLocation and ListObjectsV2 restricted to `incoming/`; added regression coverage. No IAM or AWS resource changes.
- Accepted ADR-0006 and updated AC04, IAM guidance, implementation specification, README, test results, status, changelog and completion evidence.
- Earlier combined AWS/DB diagnostics passed all AWS checks but failed to connect to PostgreSQL. Superseding owner evidence reports restored TCP, 16 runtime database checks passing, and the authorized PUBLIC TEMPORARY revocation committed.
- Owner separately verified `rds.force_ssl=1` in the RDS console. SQL `server_force_ssl` remains unavailable; console evidence is not an automated runtime PASS. `sslmode=verify-full` remains unchanged.
- Previously recorded checks: locked sync, imports, Ruff lint/format, offline diagnostics and `git diff --check` exit 0; pytest 111 passed in 1.33s. No tests or live checks repeated for this documentation update; no commit, push or M02 work.
