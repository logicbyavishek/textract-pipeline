# M01 latest completion status - 2026-12-16

Status: READY FOR OWNER CHECKPOINT; NOT FORMALLY CLOSED. No commit, push or
publication was performed.

Previously recorded verification: locked sync (25 packages), imports, Ruff,
offline diagnostics, 111 offline tests and prefix-scoped AWS checks passed.
The owner now reports RDS TCP restored, all 16 runtime database checks passed,
and PUBLIC TEMPORARY revocation successfully committed. This runtime database
evidence is owner-provided and was not rerun for this update.
The owner also confirmed that the previously exposed password was rotated;
no secret value is recorded here.

Separately, the owner verified `rds.force_ssl=1` in the AWS RDS parameter group
via console. This is control-plane configuration evidence, not an automated SQL
result. The `server_force_ssl` SQL check remains unavailable and is not recorded
as an automated PASS. No apply/in-sync status was provided. Preserve
`sslmode=verify-full`.

| AC | Current disposition |
|---|---|
| AC01 | PASS — baseline, architecture, contracts and accepted decisions reviewed |
| AC02 | PASS — locked sync and package imports |
| AC03 | PASS — secret-safe settings/security tests; owner confirmed exposed password rotation |
| AC04 | PASS — live prefix-scoped AWS checks and mocked tests; accepted ADR-0006 |
| AC05 | PASS on owner-provided evidence — 16 runtime checks passed; separate SQL `server_force_ssl` unavailable; console parameter-group value recorded separately |
| AC06 | PASS — logging regression coverage |
| AC07 | PASS — 111 offline tests; Ruff lint and format |
| AC08 | PASS — M01 scope only; no later milestone implementation |
| AC09 | PASS — current handoff and evidence documents updated |
| AC10 | PENDING — owner checkpoint not recorded; no commit/push authorized |

The prior assistant-run connection failure is superseded by the owner's later
database evidence. No tests or live checks were repeated for this documentation
update. The exact owner-provided provenance and AC01–AC10 record are in
[current verification](VERIFICATION_2026-12-16.md).

Proposed commit message, pending explicit checkpoint authorization:
`Implement M01 foundation and least-privilege verification`

## Prior reconciliation and historical evidence

The following status and evidence predate the accepted AC04 amendment and latest
checks; retained below for audit history only.

---

## Historical report

Status: PARTIALLY COMPLETE - BLOCKERS REMAIN. No closure, commit, push or publication.
This reconciliation supersedes earlier current-status descriptions. Earlier
evidence is retained below as history, not represented as a fresh observation.

## Current evidence and provenance

| Check | Latest result | Exit |
|---|---|---|
| uv sync --locked | PASS; 25 packages | 0 |
| Package/security-review imports | PASS | 0 |
| Ruff check . --no-cache | PASS | 0 |
| Ruff format --check . --no-cache | PASS; 66 files | 0 |
| pytest -m "not integration" -q | PASS; 111 passed in 1.40s | 0 |
| check_environment.py (offline) | PASS | 0 |
| verify_infrastructure.py --aws | STS, local notification consistency, S3 location/prefix, both queues PASS; HeadBucket access_denied | 1 |
| Runtime database inspection | Connection failed before metadata queries; sanitized operational error, no server SQLSTATE | 1 |
| review_database_security.py (read-only) | Same connection failure | 1 |
| RDS DescribeDBInstances | access_denied; parameter-group lookup could not proceed | BLOCKED |
| .env and CA Git protection / presence-only checks | ignored, untracked; runtime URL present as SecretStr; AWS credential pair present | 0 |

The owner reports a newer successful database session than the original report:
connectivity, certificate/hostname validation and cleanup PASS; no_temporary_create
and public_database_ddl_absent FAIL; server_force_ssl BLOCKED because unavailable.
Those are owner-reported results, without a supplied exit code. They are preserved,
not overwritten by the fresh connection failure. The old assertion that runtime
DATABASE_URL is unconfigured is now false. No reason such as stopped RDS,
changed IP, bad password or certificate failure is inferred from this generic
connection error. No bootstrap/setup was repeated.

Final checks used UV_CACHE_DIR=.uv-cache and
PYTEST_ADDOPTS="-p no:cacheprovider --basetemp=.tmp/pytest-m01-reconcile-a".
Commands ran through approved execution because of the previously established
sandbox helper ACL failure; no ACL or sandbox policy was changed.

## S3 resolution prepared, not applied

HeadBucket does not carry a Prefix parameter; prefix-conditioned ListBucket
authorization therefore need not allow it. The owner's stated policy and scoped
successes explain why this diagnostic is unsuitable for the intended access.
A 403 by itself does not prove the full policy evaluation.
[Official HeadBucket API](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadBucket.html);
[official prefix-condition examples](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html).

[ADR-0006](../../02-decisions/ADR-0006-prefix-scoped-foundation-verification.md)
contains the exact proposed replacement: STS, correct bucket location,
incoming/ ListObjectsV2 MaxKeys=1 and both queue attribute checks. Owner approval
is pending. The operative AC04 and both diagnostics remain unchanged, and the
denied HeadBucket still makes the current AWS command fail. IAM is untouched.

## Privilege investigation and proposed correction

no_temporary_create uses has_database_privilege(current_database(), 'TEMPORARY'),
which measures effective access. public_database_ddl_absent counts PUBLIC CREATE
and TEMPORARY ACL entries. Thus PUBLIC TEMPORARY alone can fail both tests;
the second failure does not by itself prove PUBLIC CREATE. PostgreSQL's default
database ACL grants PUBLIC CONNECT and TEMPORARY. Direct revocation from the
application role cannot override PUBLIC access.
[PostgreSQL privilege semantics](https://www.postgresql.org/docs/18/ddl-priv.html).

Default PUBLIC TEMP is the leading explanation, not a confirmed current finding:
the fresh connection failed before querying grants. The new read-only helper
counts PUBLIC CREATE/TEMP, direct TEMP, transitive membership TEMP, memberships,
ownership and effective privileges, plus whether default ACL fallback applies.
An explicit ACL containing PUBLIC TEMP can retain a default grant; it does not
prove someone manually added it. Grant history requires separate audit evidence.

Minimum proposed SQL: REVOKE TEMPORARY ON DATABASE textract_dev FROM PUBLIC.
It affects every role depending on PUBLIC TEMP in this database. CONNECT,
passwords, independent grants and other databases remain unchanged.
Owner approval is pending; no SQL mutation was executed. The helper's optional
approval flag checks the exact admin identity and TLS, refuses unexpected
privilege sources, performs only that revocation, checks postconditions within
the transaction, commits only on success, then audits the runtime connection.
No business tables, schemas, migration infrastructure or roles are created.

## TLS investigation and exact limitation

Client verify-full authenticates the server certificate/hostname and encrypts
that session. It does not establish that the server rejects other plaintext
clients. The owner-reported unrecognized setting means that session did not expose
rds.force_ssl as a SQL configuration parameter. The fresh SQL visibility query
could not run because connection failed. Its exact absence cause is unresolved;
it must not be treated as an authentication error or proof enforcement is off.

AWS documents rds.force_ssl through the RDS parameter group, with a default of
on for PostgreSQL 15+. This is not proof of this instance's applied value.
The narrowly scoped read-only RDS API lookup was denied. No parameter group or
permissions were changed, and no sslmode=disable probe was attempted.
[Official RDS TLS guidance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html)
and [parameter inspection](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.Viewing.html).

AC05's explicit gate is SELECT 1; its approved RDS addendum requires verify-full
and role/privilege/TLS metadata checks. Server-wide mandatory TLS enforcement
is not expressly an acceptance criterion. The existing verifier is stricter:
unavailable metadata returns BLOCKED and makes the full command nonzero.
No gate was silently relaxed. Obtain applied-parameter evidence from the owner's
existing console access; report only enabled/in-sync status, not identifiers.
The fresh connectivity failure and outstanding privilege correction remain
closure blockers regardless of this distinction.

## AC01-AC10 review

| AC | Disposition |
|---|---|
| AC01 | PASS baseline/accepted decisions available; ADR-0006 is explicitly proposed |
| AC02 | PASS locked sync and imports |
| AC03 | PASS synthetic security tests, secret wrappers, ignored/untracked .env |
| AC04 | BLOCKED under operative HeadBucket requirement; amendment awaiting approval |
| AC05 | PARTIAL: owner-reported SELECT 1/TLS passed; fresh connection failed; privilege findings unresolved |
| AC06 | PASS logging regression tests included |
| AC07 | PASS 111 offline tests, Ruff lint/format |
| AC08 | PASS M01 only; no service writes, later milestones or business structures |
| AC09 | Current documentation reconciled; history retained and provenance distinguished |
| AC10 | PENDING owner review and explicitly authorized Git checkpoint |

## Git and publication readiness

Branch: M01-Setup. Existing modifications/new files remain uncommitted and were
preserved. This continuation adds the security_review module, wrapper, ten
synthetic test cases and proposed ADR; it updates milestone evidence/status
documentation. Existing AWS credentials and runtime configuration are unchanged.
No exposed credential was reused and no administrative password was stored.
The owner will replace the exposed credential securely; completion is not asserted.

Proposed commit message: "Implement M01 foundation and least-privilege verification".
NOT READY for closure/publication: approvals, database reachability/privilege
evidence, TLS metadata limitation and owner checkpoint remain. No commit, push,
publish, merge or M02 work performed.

## One consolidated owner action

Review ADR-0006 and approve or decline the AC04 amendment and PUBLIC TEMP revocation
together. After approval, secure credential replacement and database reachability,
run the single local command documented there from the repository root. It prompts
with getpass and never accepts secrets via chat. Share only sanitized status lines.
Also provide the associated parameter group's force-SSL enabled/in-sync status
from existing console access if available. No IAM expansion is needed.

## Historical evidence follows

﻿# M01 completion report

Historical status (2026-12-12): PARTIALLY COMPLETE - BLOCKERS REMAIN.
The dated verification update below supersedes historical results. M01 is open.

Date: 2026-12-12
Status: NOT COMPLETE — implementation-ready and offline-verified; live verification and owner checkpoint pending.

## Review and implementation
All required Markdown, seven M01 files, README/changelog and root AGENTS.md reviewed;
no missing required docs or nested AGENTS.md. Initial tree clean on M01-Setup at 5c90dfe.
ADR-0001 controls scheduling; ADR-0005 supersedes stale labels for seven approved decisions
only. REQUIREMENTS.md now cross-references approvals. No blocking M01 contradiction found.
Future detailed policies remain open rather than invented.

Implemented Python 3.12 src packaging, explicit validated settings, AWS factories,
PostgreSQL connectivity/probe, JSON logging, opt-in diagnostics and isolated tests.
Errors use controlled categories at the diagnostic boundary. No import-time setup,
later-milestone processing or infrastructure provisioning.

## Acceptance evaluation
| ID | Status | Evidence / remaining gate |
|---|---|---|
| AC01 | PASS | Architecture, states, contracts, ADRs reviewed; approvals and open items cross-referenced |
| AC02 | PASS | Python 3.12.6; locked sync and package/module imports exit 0 |
| AC03 | PASS | Validation/secret tests and .gitignore review |
| AC04 | PARTIAL / LIVE BLOCKED | Mocked and Stubber tests pass; mandatory live STS/HeadBucket/ingestion SQS not approved/run |
| AC05 | PARTIAL / LIVE BLOCKED | Factory/probe tests pass; approved live local SELECT 1 not run |
| AC06 | PASS | JSON/UTC/correlation/safe exception path/reconfiguration tests |
| AC07 | PASS | 63 tests pass; Ruff lint/format exit 0 |
| AC08 | PASS | Scope review: foundation, synthetic tests and docs only; no Docker or future processing |
| AC09 | PASS | Required handoff documents updated with evidence and limitations |
| AC10 | PENDING | Owner review and new checkpoint not authorized; working changes intentionally uncommitted |

Skipped checks are not passes. Result queue deferred until approved/configured.
Textract authorization is not claimed and belongs to M04.

## Files created
- pyproject.toml, uv.lock, .python-version, .env.example.
- scripts/check_environment.py.
- src/textract_pipeline/__init__.py; core/__init__.py, config.py, logging.py, diagnostics.py.
- src/textract_pipeline/infrastructure/__init__.py; aws/__init__.py, session.py;
  persistence/__init__.py, connection.py.
- tests/conftest.py; tests/unit/test_aws.py, test_config.py, test_connection.py,
  test_diagnostics.py, test_imports.py, test_logging.py.

## Files modified
.gitignore, README.md, CHANGELOG.md, docs/00-project/PROJECT_STATUS.md,
docs/00-project/REQUIREMENTS.md, docs/06-testing/TEST_RESULTS.md,
docs/03-milestones/M01-foundation/DEVELOPMENT_LOG.md and this report.
Existing placeholders preserved. Ignored .venv/.uv-cache are local installation artifacts.

## Dependencies, decisions and deviations
Installed 25 distributions including the editable project. Direct versions: boto3 1.44.23,
pydantic-settings 2.15.4, psycopg/psycopg-binary 3.3.10, pytest 9.2.0, Ruff 0.17.7.
Dependency versions/hashes are in uv.lock; Hatchling is the build backend declared in
pyproject.toml. Python 3.12.6 and uv 0.12.20 used. Proposed AWS attempts=3, AWS timeouts=5/10,
DB connection/statement timeouts=5 seconds adopted. No architectural deviation.
Workspace uv cache addresses default-cache denial; dependency network access used the
approval mechanism. No sandbox protections disabled.

## Commands and evidence
Repository inventory, git status --short, git branch --show-current, document reads,
uv --version, python --version and git log -1 executed. Exact lock/sync, formatting,
lint, tests, imports and diagnostics commands/exits/counts are in
../../06-testing/TEST_RESULTS.md. Final mandatory offline commands all exited 0;
pytest: 63 passed, 0 failed, 0 skipped. Initial dependency failures and formatting
findings resolved and retained in evidence. No live --aws/--db invocation.

## Security and limitations
No actual secrets or confidential documents read, printed or added. Example values
are placeholders; tests use synthetic fixtures and block transports/driver calls.
Standard SDK credential chain intact. No IAM, AWS resources, PostgreSQL installation
or database changes. Probes are read-only and opt-in. Factories may raise SDK/driver
exceptions; callers must use controlled error handling as the diagnostics do. JSON
logging requires controlled event messages and opaque correlation IDs; it does not
sanitize arbitrary text. Remote production PostgreSQL needs an approved TLS policy.
Dependency installation is not a vulnerability audit.

## Exact owner actions and next steps
1. Review implementation and the AC table.
2. Approve exact AWS development region/profile, bucket and ingestion queue with
   diagnostic permissions. Approve result queue if applicable, otherwise defer it.
   Configure locally with the standard credential chain.
3. Configure approved local PostgreSQL access securely and authorize SELECT 1.
   Do not paste DSNs or secrets into chat or commit them.
4. Run or authorize `uv run python scripts/check_environment.py --aws` and
   `uv run python scripts/check_environment.py --db`; record sanitized evidence and
   resolve failures. Exit 0 with skipped mandatory resources does not close AC04.
5. After live gates pass, record owner acceptance and explicitly authorize a commit;
   record its hash and final tree status. No commit/push made in this task.

Do not mark M01 complete or begin M02 before mandatory gates and owner checkpoint.
Docker remains M06.
> Historical status, superseded by the latest correction above: HeadBucket was
> denied before the accepted AC04 amendment. The current evidence is linked above.
