# Amazon Textract — Automated Document Extraction Pipeline

Status: M01 planned; implementation and live connectivity not yet verified.

A local-first Python foundation for an event-driven extraction service: manual S3 ZIP upload → SQS → validation and deduplication → asynchronous Textract → TXT/JSON and manifest → retention cleanup. Docker deployment is planned for M06. No downstream AI functionality is in scope.

## Prerequisites
Windows PowerShell (current development environment), Git, Python 3.12 and uv. Approved AWS development resources and a local PostgreSQL database are needed for live acceptance, not offline tests.

## Setup (after M01 implementation)
From repository root, run `uv sync --locked`. Copy `.env.example` to `.env` locally if needed; use owner-approved settings only. Use the standard AWS credential chain or approved profile; never commit credentials or DSNs. Do not create resources merely to make a test pass.

```powershell
uv run python scripts/check_environment.py
uv run ruff check .
uv run ruff format --check .
uv run pytest -m "not integration"
```

After explicit approval of targets only:
```powershell
uv run python scripts/check_environment.py --aws
uv run python scripts/check_environment.py --db
```

AWS checks require region, approved bucket and ingestion queue for full acceptance; result queue is optional until configured. Database probe uses SELECT 1. Commands above are planned interfaces, not evidence of execution.

## Documentation
Start with docs/00-project/PROJECT_CONTEXT.md and PROJECT_STATUS.md. Architecture and decisions are in docs/01-architecture and docs/02-decisions. M01 implementation and acceptance specifications are in docs/03-milestones/M01-foundation. See AGENTS.md for repository instructions. Codex must update this README to reflect actual implementation and setup.
