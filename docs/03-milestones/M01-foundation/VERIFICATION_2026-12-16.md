# M01 latest verification update - 2026-12-16

Status: AC01–AC09 PASS on recorded evidence, including the latest owner report;
AC10 owner checkpoint remains pending. No commit, push or publication.

## Latest owner-provided evidence

These are owner-reported results, not checks rerun by this documentation update:

| Evidence | Result | Provenance |
|---|---|---|
| RDS TCP connectivity | Restored | Owner report |
| PUBLIC TEMPORARY | Revocation successfully committed | Owner report |
| Runtime database verification | 16 runtime checks passed | Owner report |
| `server_force_ssl` SQL check | Unavailable through SQL; no automated PASS recorded | Owner report |
| `rds.force_ssl` parameter-group value | `1` | Owner verified in AWS RDS console; control-plane evidence, separate from runtime SQL |
| AWS verification | Passed previously | Earlier recorded live run; not repeated |
| Offline checks | 111 tests, Ruff and dependency checks passed previously | Earlier recorded run; not repeated |

The console result confirms the configured parameter-group value, not an
automated SQL result. No parameter-group apply/in-sync status was provided, so
none is claimed. Preserve `sslmode=verify-full`; it remains the independent
client-side certificate and hostname verification requirement.

## Earlier assistant-run checks

The following results are retained as evidence of the prior run. The database
connection failure is superseded by the newer owner-reported connectivity and
runtime results above. AWS and offline evidence remain the latest recorded runs;
they were not repeated.

| Check | Result | Exit |
|---|---|---|
| `uv sync --locked` | PASS; 25 packages checked | 0 |
| Package and security-review imports | PASS | 0 |
| `uv run ruff check .` | PASS | 0 |
| `uv run ruff format --check .` | PASS; 66 files formatted | 0 |
| `uv run pytest -m "not integration" -q` | PASS; 111 passed in 1.33s | 0 |
| `uv run python scripts/check_environment.py` | PASS; offline configuration only | 0 |
| `uv run python scripts/verify_infrastructure.py --aws --db` | Every AWS check PASS; database connection failed | 1 |
| `uv run python scripts/review_database_security.py` | Could not inspect effective grants; sanitized database connection failure | 1 |

AWS details: STS identity and local notification consistency PASS; bucket location
matches; `incoming/` prefix listing and both configured queue attribute checks PASS.
The HeadBucket call is no longer made. No IAM permissions, AWS resources, objects,
or queues were changed or mutated.

At that earlier run, the database diagnostic failed before executing metadata
queries. Therefore the
owner-reported `no_temporary_create` and `public_database_ddl_absent` failures
were unconfirmed at that time; PUBLIC TEMPORARY was not established as their
cause and no privilege had yet been revoked. The later owner report above
supersedes this state. The helper now refuses to execute the
revocation unless its live inspection confirms both PUBLIC TEMPORARY and effective
runtime TEMPORARY, and finds no unrelated privilege source.

At that earlier run, the SQL-unavailable `rds.force_ssl` result remained
unverified because the connection failure prevented a query. The newer console
evidence is recorded above; the SQL check remains unavailable. Keep
`sslmode=verify-full`: it
validates the server certificate/hostname and encrypts the client session, but
does not prove that the server rejects plaintext connections. No plaintext probe
was made. At that earlier run no credentials were changed or displayed; the later
owner-confirmed password rotation is recorded above.

## AC01-AC10 disposition

| AC | Current disposition |
|---|---|
| AC01 | PASS; baseline, architecture, contracts and accepted decisions reviewed |
| AC02 | PASS; locked sync and package imports |
| AC03 | PASS; settings/security coverage; owner confirmed rotation of previously exposed password |
| AC04 | PASS; approved STS, matching bucket location, prefix listing and both queue checks pass; HeadBucket removed under accepted ADR-0006 |
| AC05 | PASS on owner-reported evidence; 16 runtime database checks passed, including connectivity and privilege checks. Separate `server_force_ssl` SQL check remains unavailable; console evidence separately confirms parameter-group value `1`, not an automated runtime PASS |
| AC06 | PASS; logging regression tests included in 111 passing tests |
| AC07 | PASS; 111 offline tests and Ruff lint/format pass |
| AC08 | PASS; changes remain within M01; no later-milestone implementation |
| AC09 | PASS; current README, status, changelog, test evidence, ADR and completion records updated |
| AC10 | PENDING; owner review/checkpoint not recorded; no commit or push authorized |

Git publication readiness: READY FOR OWNER CHECKPOINT; M01 is not formally closed
until AC10 review/checkpoint is recorded. The accepted PUBLIC TEMPORARY revocation
is owner-reported as committed. Console evidence confirms `rds.force_ssl=1`; the
separate SQL check remains unavailable. No IAM, AWS resource or parameter-group
changes were made in this continuation.

## Prior reconciliation (superseded)

Status at the time: PARTIALLY COMPLETE - BLOCKERS REMAIN. No closure, commit, push or publication.
The evidence below predates the accepted AC04 amendment and latest checks. It is
retained for history and is not the current result.

### Prior evidence and provenance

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

## Current verification ? 2026-12-16

**PARTIALLY COMPLETE ? BLOCKERS REMAIN. M01 is not complete.**

The owner's latest Environment Configuration Contract supersedes conflicting
earlier M01 text. Development uses the existing RDS PostgreSQL instance in
ap-south-1, database textract_dev, runtime identity textract_app and separate
interactive administrative identity textract_admin. Local-first application
execution and Docker in M06 remain unchanged. No business tables or AWS resources
were created or modified by this execution.

### Actual evidence

| Check | Result |
|---|---|
| Locked dependency sync | PASS, exit 0; 25 packages |
| Explicit package and new-module imports | PASS, exit 0 |
| Ruff lint / formatting | PASS, exit 0 / 0 |
| Offline pytest | PASS, exit 0; 101 passed, no failures or skips |
| Offline configuration diagnostics | PASS, exit 0 |
| STS identity | PASS; expected IAM user textract-pipeline-dev |
| Notification identifiers / region / account consistency | PASS, local validation |
| S3 HeadBucket | FAIL, access_denied |
| S3 bucket location and incoming/ prefix listing | PASS / PASS |
| Ingestion and result queue attributes | PASS / PASS |
| Database runtime verification | FAIL, invalid_configuration; runtime URL unconfigured |
| Owner-run administrative bootstrap | PENDING; no administrative connection executed here |
| Git checkpoint / owner acceptance | PENDING; no commit or push |

The AWS verification command exited 1 because HeadBucket failed. Scoped S3 successes
do not waive the explicit AC04 HeadBucket requirement. No IAM changes were made.
STS does not prove Textract execution permissions. No messages were consumed and no
S3 objects were downloaded or printed. AWS account identifiers and SDK payloads
are excluded from this evidence.

### Credential and database handling

Pydantic Settings loads optional local dotenv values explicitly, with environment
variables taking precedence. Access key, secret and optional session token are
passed to the Boto3 session factory only when configured as a complete pair.
Without explicit credentials, the standard SDK provider chain remains available,
including deployment roles; static credentials are not mandatory. Secret fields
use SecretStr. The local .env is ignored and untracked; its contents were not
displayed. The actual AWS credentials were not changed.

Runtime connections require textract_app, textract_dev, an RDS DNS hostname,
sslmode=verify-full and an existing CA bundle. Relative CA paths resolve against
the dotenv directory. Existing CA bundle parsed successfully (114 certificates).
TLS session, role flags, memberships, effective/PUBLIC database and schema
privileges and rds.force_ssl are audited separately. No successful live runtime
connection, privilege audit or server-side TLS enforcement is claimed.

The owner-run bootstrap prompts without echo, preserves existing roles and
credentials, and creates a missing role with LOGIN and CONNECT only, without
elevated flags. It saves only a verified runtime connection in ignored .env and
removes temporary RDS_ENDPOINT after saving. It never stores the administrative
password. An interrupted run after role creation but before runtime configuration
is saved may require owner recovery; reruns never reset an existing password.

A password-like value was supplied in chat instead of the local prompt. It was
not used, copied into tools or saved. The owner must replace the exposed credential
through a secure administrative workflow and enter it only at the local hidden
prompt. No secret value is retained in this report.

### Acceptance disposition

| Criterion | Current disposition |
|---|---|
| AC01 | PASS: baseline reviewed; latest owner contract overrides recorded below |
| AC02 | PASS: locked sync and imports |
| AC03 | PASS: secret-safe configuration and synthetic tests |
| AC04 | BLOCKED: HeadBucket access_denied despite other AWS successes |
| AC05 | BLOCKED: approved RDS runtime SELECT 1 and privilege/TLS evidence pending |
| AC06 | PASS: existing logging tests included in regression |
| AC07 | PASS: 101 tests and Ruff checks |
| AC08 | PASS: foundation/bootstrap only; no later-milestone processing |
| AC09 | Updated with this run; final owner review pending |
| AC10 | PENDING: owner review and authorized Git checkpoint |

The owner-approved RDS target explicitly supersedes AC05's earlier "local database"
wording. AC04 is not relaxed. Missing server parameter metadata must remain
unverified, not inferred from successful TLS. PostgreSQL grants PUBLIC database
TEMP by default; any effective excess privilege requires an owner decision before
database-wide revocation. See [PostgreSQL privileges](https://www.postgresql.org/docs/18/ddl-priv.html).
Client verify-full checks the chain and hostname; it alone does not establish
server-wide TLS enforcement. See [PostgreSQL TLS](https://www.postgresql.org/docs/18/libpq-ssl.html)
and [RDS PostgreSQL TLS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html).

### Commands and execution limitations

Final commands: uv sync --locked; explicit Python import through stdin;
uv run ruff check . --no-cache; uv run ruff format --check . --no-cache;
uv run pytest -m "not integration" -q; uv run python scripts/check_environment.py;
uv run python scripts/verify_infrastructure.py --aws; and the same script --db.
Use UV_CACHE_DIR under the repository. Tests used
PYTEST_ADDOPTS="-p no:cacheprovider --basetemp=.tmp/pytest-m01-final-c".

Initial helper sandbox startup failed with Windows ACL error 5; approved elevated
execution was used without changing ACLs or disabling sandbox protection.
Earlier Ruff line-length findings were fixed. A PowerShell-quoted import command
failed with SyntaxError (exit 1); the corrected stdin import passed (exit 0).
The final pytest run reported 101 passed in 1.72 seconds.
git check-ignore .env succeeded; git ls-files --error-unmatch .env returned 1,
confirming it is untracked. All test credentials are synthetic.

### Remaining actions

1. Replace the credential exposed in chat using the secure administrative workflow.
2. From repository-root PowerShell run
   `.\.venv\Scripts\python.exe scripts\bootstrap_database.py`.
   Enter passwords only at its hidden prompts. Share only sanitized status lines.
3. Record successful runtime connectivity, TLS and effective privilege results.
   Resolve any PUBLIC privilege or server-enforcement ambiguity with the owner.
4. Resolve the AC04 HeadBucket diagnostic permission or obtain an explicit,
   documented owner acceptance change. Do not automatically broaden IAM.
5. Review the complete working tree and record owner acceptance and an explicitly
   authorized checkpoint. Suggested future commit subject:
   "Implement M01 foundation and development verification". No commit/push performed.

Implementation changes span configuration, AWS and persistence factories,
sanitized diagnostics, bootstrap and infrastructure verification scripts,
synthetic tests, pyproject/lockfile, .env.example and milestone documentation.
Existing owner edits are preserved. Dependency installation is not a vulnerability
audit. M02 onward remains unauthorized.
