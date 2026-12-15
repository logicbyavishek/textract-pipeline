# M01 acceptance criteria
All entries start pending. A skipped check is not a pass.

| ID | Criterion | Evidence required |
|---|---|---|
| AC01 | Architecture, state model, contracts and approved decisions available; open items tracked | Review Batches 1–3 and ADR-0005; update stale status labels or cross-reference approvals |
| AC02 | Local package reproducible under Python 3.12 | uv sync --locked and package import exit 0 |
| AC03 | Settings validated, secrets protected | Unit tests for defaults, overrides, invalid values and missing service settings; review .gitignore |
| AC04 | AWS factory and diagnostics safe | Mocked tests; approved live STS identity, matching S3 bucket location, prefix-scoped `incoming/` listing with `MaxKeys=1`, and both configured queue attribute checks succeed. Empty prefix listings are valid. Do not print keys, mutate objects or consume messages. HeadBucket is not required because it cannot scope ListBucket authorization to the approved prefix. |
| AC05 | PostgreSQL connectivity verified | Mocked tests and live SELECT 1 against approved RDS database; verify-full TLS and role/privilege metadata checks |
| AC06 | Structured logging correct | JSON and correlation tests; no secret leakage; no duplicate handlers |
| AC07 | Offline test and quality checks pass | pytest, Ruff lint and format results |
| AC08 | Scope maintained | Diff review: no M02–M06 implementation, no secrets or real documents |
| AC09 | Documentation current | README, status, test evidence, changelog and completion report reviewed |
| AC10 | Owner review and Git checkpoint | Commit hash and clean or explicitly explained working tree |

Result queue live check is required only if already approved/configured; otherwise defer to M04. Textract authorization is not an M01 live gate. Missing AWS resources or PostgreSQL access block full M01 closure; record implementation-ready but verification-blocked status. No acceptance waiver without explicit owner decision and recorded rationale.
## Owner-approved scope update ? 2026-12-16

For AC05, the approved existing RDS database textract_dev replaces the earlier
local-database target. Runtime identity is textract_app, with verify-full TLS
and a trusted CA. Role/privilege/TLS metadata checks accompany SELECT 1.
AC04 uses prefix-scoped S3 listing instead of HeadBucket: HeadBucket has no Prefix
request parameter and is incompatible with the approved prefix-restricted
ListBucket permission; a successful `incoming/` listing verifies the needed
access without broadening IAM. Both queues are configured and approved for
attribute checks. The change is documented in accepted ADR-0006.
AC10 still requires owner review and a separately authorized Git checkpoint.
See [current AC01?AC10 evidence](VERIFICATION_2026-12-16.md).

## Latest owner-provided disposition - 2026-12-16

AC01-AC04 and AC06-AC09 remain PASS on the evidence recorded in
[current verification](VERIFICATION_2026-12-16.md). AC05 is PASS based on the
owner-reported 16 runtime database checks, restored TCP connectivity and committed
PUBLIC TEMPORARY revocation. The separate `server_force_ssl` SQL check remains
unavailable; owner console evidence of `rds.force_ssl=1` is recorded separately
and is not an automated runtime PASS. Owner also confirms rotation of the
previously exposed password. AC10 remains pending the owner checkpoint.
