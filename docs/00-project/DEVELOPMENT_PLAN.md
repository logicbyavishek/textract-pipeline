# Development Plan

Status: Proposed execution baseline. Local-first; Docker-later.

| Milestone | Deliverable | Exit gate |
|---|---|---|
| M01 | Local Python foundation and architecture | Approved baseline and decisions, validated configuration, AWS/state-store connectivity and basic tests |
| M02 | S3-based ZIP ingestion | Valid uploads trigger safe ingestion; invalid archives rejected; duplicate events safe |
| M03 | PDF validation and duplicate detection | Document eligibility and concurrency-safe deduplication verified |
| M04 | Textract integration | Async job tracking and complete paginated results; failure handling verified |
| M05 | Output generation, retention and complete local testing | Verified outputs, cleanup and agreed local end-to-end tests |
| M06 | Dockerization, deployment and final verification | Container and deployment integration tests, security and handover review |

## M01 sequence (proposed)
| Task | Deliverable |
|---|---|
| P00 | Repository scaffolding | 
| T01 | Requirements and project baseline | 
| T02–T04 | Architecture, state model, database ADR | 
| T05–T06 | Contracts, IAM, folder design | 
| T12 | M01 specification and AGENTS.md | 
| T07–T11 | uv, settings, AWS/state-store setup, logs, tests | 
| T13 | Review, verification, documentation and commit | 

