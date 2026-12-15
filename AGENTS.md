# Repository instructions for Codex

## Mission and authority
Implement only the active milestone of the Amazon Textract Automated Document Extraction Pipeline. Current milestone: M01 — Local Python Foundation and Architecture. The owner authorizes M01 implementation, not infrastructure provisioning or later milestones. Local-first through M05; Docker mandatory in M06. No RAG, Bedrock, LLM, API server, Lambda, Redis or Celery.

## Mandatory preflight
- Inspect `git status --short`, current branch, existing files and any nested AGENTS.md. Preserve user changes; do not reset, clean, stash or overwrite unrelated files.
- Read all Markdown under docs/00-project, 01-architecture, 02-decisions, 04-integration and 05-security, then all seven M01 files under docs/03-milestones/M01-foundation and docs/06-testing. Report missing documents before editing. Read existing README and changelog.
- ADR-0001 controls local-first scheduling; ADR-0005 records seven accepted decisions. Accepted ADRs supersede stale proposal labels for those decisions only. Requirements govern scope; M01 IMPLEMENTATION_SPEC.md governs implementation details; ACCEPTANCE_CRITERIA.md governs closure. Escalate substantive contradictions and do not invent business policy.
- Provide a brief implementation plan, affected files and risks before editing. Continue with unblocked offline work; ask the owner only for genuinely blocking decisions.

## Implementation rules
Use Python >=3.12,<3.13, uv, src layout, boto3, pydantic-settings, psycopg[binary], pytest and Ruff; Hatchling is the proposed build backend. Use the exact settings and diagnostics contract in IMPLEMENTATION_SPEC.md. No import-time network, configuration loading or logging setup. Use explicit factories, dependency injection where useful, type hints, bounded timeouts and standard SDK credential chain. Keep business logic independent of hosting. Do not create business tables, migrations, worker polling, ZIP/PDF processing, Textract jobs, output or cleanup functionality in M01. Do not create Docker files.

## Security and permissions
Never read or print actual secret values, DSNs, credentials, account IDs, confidential files or raw SDK/driver errors. Do not inspect secret files for content; use placeholders in .env.example. Do not add secrets to Git. Do not modify IAM, AWS resources, PostgreSQL installation or databases. No live network diagnostics without explicit owner approval of targets; dependency installation via uv is allowed subject to sandbox permissions. Never bypass sandbox restrictions or broaden Git safe.directory settings. Use synthetic data in tests and isolate credentials/metadata access. No commits or pushes without explicit owner instruction.

## Verification and handoff
Run `uv sync --locked`, package import, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -m "not integration"`, and offline diagnostics. Record actual exit codes, counts and sanitized failures. If lock creation or dependencies are blocked, report it; do not fabricate results. Live AWS and DB checks are separate and skipped until approved. A skipped check is not PASS. Update README, CHANGELOG, PROJECT_STATUS, TEST_RESULTS, DEVELOPMENT_LOG and COMPLETION_REPORT with evidence and deviations. Report AC01–AC10 individually, files changed, commands, blockers and next steps. Do not mark M01 complete until every mandatory gate is satisfied and owner review/checkpoint recorded.
