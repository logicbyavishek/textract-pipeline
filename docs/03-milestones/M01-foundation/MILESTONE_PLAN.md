# M01 — Local Python Foundation and Architecture
Status: implementation specification prepared; execution pending.

## Objective
Establish a local, installable Python 3.12 package with validated settings, structured logging, AWS client factories, PostgreSQL connectivity and automated tests. Docker is deferred to M06. Architecture and contracts from Batches 1–3 govern this milestone; ADR-0005 records the seven accepted decisions and supersedes their earlier proposal labels.

## Execution gates
1. Review all baseline documents and identify contradictions; record unresolved items, do not silently resolve them.
2. Initialize package and lock dependencies; implement settings, logging and connection factories.
3. Implement explicit read-only diagnostics and isolated tests.
4. Run local quality checks, then approved live diagnostics; record evidence and review diff.
5. Update project status, test results, README and changelog; owner reviews before commit and closure.

No queue consumers, database business schema, ZIP/PDF logic, Textract submission, output publication, cleanup or Docker. No AWS resource provisioning without separate approval. Live AWS region/profile, approved diagnostic resources and local PostgreSQL access remain prerequisites for full verification, not for mocked implementation. Target today is an aspiration, not a waiver of acceptance criteria.
