# Current verification - 2026-12-16

Status: READY FOR OWNER CHECKPOINT; AC01–AC09 PASS, AC10 PENDING.

Previously recorded final checks: `uv sync --locked`, package imports, Ruff
lint/format, offline diagnostics and 111 tests passed; the prefix-scoped AWS
verification passed. Newer owner-provided evidence reports restored RDS TCP,
16 runtime database checks passed and PUBLIC TEMPORARY revocation committed.
The owner also confirmed rotation of the previously exposed password.
Owner console evidence separately confirms `rds.force_ssl=1` in the parameter
group. The SQL `server_force_ssl` check remains unavailable and is not an
automated PASS. Preserve `sslmode=verify-full`. No tests or live checks were
rerun for this documentation update.
See [full evidence and AC01-AC10 disposition](../03-milestones/M01-foundation/VERIFICATION_2026-12-16.md).

| Final command | Exit | Result |
|---|---:|---|
| `uv sync --locked` | 0 | 25 packages checked |
| Package imports | 0 | Foundation and security-review modules imported |
| `uv run ruff check .` | 0 | All checks passed |
| `uv run ruff format --check .` | 0 | 66 files formatted |
| `uv run pytest -m "not integration" -q` | 0 | 111 passed in 1.33s |
| `uv run python scripts/check_environment.py` | 0 | Offline configuration PASS |
| Earlier `uv run python scripts/verify_infrastructure.py --aws --db` | 1 | All AWS checks PASS; DB connection failed at that time; superseded by later owner report |
| Earlier `uv run python scripts/review_database_security.py` | 1 | DB connection failed before effective privilege inspection; superseded by later owner report |
| `git diff --check` | 0 | No whitespace errors; Git emitted only LF/CRLF notices |

## Historical entries (superseded where conflicting)

﻿# Test results

Historical status (2026-12-12): PARTIALLY COMPLETE - BLOCKERS REMAIN.
The dated verification update below supersedes historical results. M01 is open.

Date: 2026-12-12. Scope: M01 offline foundation, Windows / Python 3.12.6 / uv 0.12.20.
These results do not establish live connectivity or milestone acceptance.

Successful uv commands used `$env:UV_CACHE_DIR = 'D:\textract-pipeline\.uv-cache'`.

| Command / check | Exit | Result |
|---|---|---|
| Initial uv lock, default cache | 1 | Cache access denied; no lock created |
| uv lock, workspace cache, restricted network | 1 | PyPI socket access blocked; no lock created |
| uv lock, approved dependency network access | 0 | 25 packages resolved; lockfile created |
| uv sync --locked, approved initial installation | 0 | 25 distributions installed, including editable project |
| Initial uv run ruff check . --fix | Not separately captured | 18 E501 findings; following formatter resolved them |
| uv run ruff format . | 0 | Initial formatting and later added test coverage formatted |
| First uv run pytest -m "not integration" | 0 | 60 passed, 0 failed, 0 skipped |
| Final uv sync --locked | 0 | 25 packages checked |
| Package / implemented module imports | 0 | Package imports: PASS |
| uv run ruff check . | 0 | All checks passed! |
| uv run ruff format --check . | 0 | Tool reported 54 files already formatted |
| Final uv run pytest -m "not integration" | 0 | 63 passed, 0 failed, 0 skipped; 0.71 seconds |
| uv run python scripts/check_environment.py | 0 | configuration: PASS |
| git diff --check | 0 | No whitespace errors; Git emitted Windows LF/CRLF notices |
| Live --aws | Not run | SKIPPED; explicit target approval required |
| Live --db | Not run | SKIPPED; approved local database required |

Expanded import command:
```powershell
uv run python -c "import textract_pipeline; import textract_pipeline.core.config; import textract_pipeline.core.logging; import textract_pipeline.core.diagnostics; import textract_pipeline.infrastructure.aws.session; import textract_pipeline.infrastructure.persistence.connection; print('Package imports: PASS')"
```

## Coverage and isolation
- Settings: defaults, dotenv/environment precedence, positive limits, empty identifiers,
  HTTPS URLs, invalid DSNs, secret-safe representations and error text.
- AWS: region/profile forwarding, bounded standard retries/timeouts, explicit factories,
  injected success/failure, STS/S3/SQS botocore Stubber checks and client closure.
- PostgreSQL: connection/statement timeouts, SELECT 1, result validation, context exit
  on success/query failure, connect failure and missing configuration.
- Logging: JSON, UTC, correlation, omitted sensitive extras/exception content, no duplicate
  owned handlers after repeated configuration.
- Diagnostics: offline default, both flags, missing settings, skipped resources, denied
  access, expired/missing credentials, timeout and continued independent checks.
- Imports: no settings/session/connection initialization or handler/level changes.
- Autouse fixture removes inherited app/AWS/PostgreSQL variables without printing them,
  uses isolated working directory and absent credential/config files, disables EC2 metadata,
  and blocks socket connections and psycopg.connect. Fixtures are synthetic.

Live checks are not part of pytest's zero-skipped count. No actual credentials, DSNs,
account identifiers, SDK responses or document contents were printed or inspected.
Generic service_error intentionally omits raw exception details.

Final source/status review found 22 new source/configuration/test files and 8 modified
documentation/ignore files. `git check-ignore` confirmed .env, .env.local, .aws/credentials,
.uv-cache and .venv are ignored; .env.example and uv.lock remain available to track.
No unrelated user edits existed at preflight; no commits or pushes were made.

## 2026-12-14 STS-only verification
| Check | Result | Evidence |
|---|---|---|
| `.env` ignored and untracked | PASS | `git check-ignore -v .env`; `git ls-files --error-unmatch .env` returned NOT_TRACKED |
| STS GetCallerIdentity | BLOCKED before request | Settings did not expose both credential fields; safety gate returned `dotenv_credentials: FAIL incomplete_configuration` |
| Identity username match | NOT RUN | No STS response was received |

The `.env` file was not read or displayed. The owner must verify the three exact standard variable names and rerun the authorized STS check. No other service check was performed.

## 2026-12-14 STS-only live verification result
| Check | Result | Evidence |
|---|---|---|
| `.env` ignored and untracked | PASS | Existing Git ignore/untracked verification; `.env` contents not read or displayed |
| Standard dotenv credentials | PASS | Both optional SecretStr settings loaded; values redacted |
| Credential provider mechanism | PASS | Existing session factory supplied explicit settings credentials to Boto3; provider chain remains the fallback when absent |
| STS GetCallerIdentity | PASS | Authorized read-only call returned successfully |
| IAM username match | PASS | Redacted ARN path username matched `textract-pipeline-dev` |
| Other live services | NOT RUN | S3, SQS, SNS, Textract and PostgreSQL were explicitly excluded |

No account identifier, ARN, credential, or raw identity response was recorded.
> Earlier 2026-12-16 status (superseded): HeadBucket was denied before the accepted
> AC04 amendment. The latest correction evidence is linked above.
