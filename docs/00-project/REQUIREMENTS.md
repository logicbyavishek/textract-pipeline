# Requirements

Status: Draft baseline for owner approval. IDs are proposed traceability identifiers.

## Functional requirements
| ID | Requirement | Milestone |
|---|---|---|
| FR-01 | Accept manual ZIP uploads under configured S3 incoming prefix; consume S3 events via SQS. | M02 |
| FR-02 | Validate five-digit case numbers as strings preserving leading zeros. | M02 |
| FR-03 | Validate ZIP integrity, format, compressed/uncompressed sizes, entry count, compression ratio, paths, symlinks, duplicate names, nested archives, encryption and unsupported types; enforce limits during safe extraction. | M02 |
| FR-04 | Compute SHA-256 of ZIP and extracted PDFs, preferably streaming. | M02–M03 |
| FR-05 | Validate PDF signature, structure, readability, encryption, size and page count; default maximum 50 inclusive, configurable. | M03 |
| FR-06 | Detect duplicate events, ZIPs, case numbers, PDFs within cases, changed case content and failed-attempt retries; enforce atomic uniqueness and transitions. | M02–M03 |
| FR-07 | Record document eligibility and reason codes; an ineligible PDF must not invalidate other eligible PDFs. | M03 |
| FR-08 | Submit eligible PDFs using asynchronous Textract text detection; persist job IDs and consume SNS/SQS completion events. | M04 |
| FR-09 | Collect all result pages, normalize page-wise text, handle throttling, retries, timeouts and duplicate notifications. | M04 |
| FR-10 | Publish document TXT/JSON, manifest.json and not_analyzed.txt; verify publication and never silently overwrite completed cases. | M05 |
| FR-11 | Manifest records schema version, case/ingestion IDs, status, completeness, counts, filenames, document IDs, reasons, output keys and timestamps. | M05 |
| FR-12 | Persist cleanup deadlines; delete original ZIPs and temporary assets after verified publication and configured retention; separate failed-ingestion policy; verify deletion including versioning implications. | M05 |

## Non-functional requirements
| ID | Requirement |
|---|---|
| NFR-01 | Python, uv, Boto3, Pydantic Settings, Pytest; environment-driven configuration and modular code. |
| NFR-02 | Docker mandatory in M06; reusable image where practical, independent worker commands, health checks, restart policies and graceful shutdown. |
| NFR-03 | Private S3, least privilege, encryption in transit/at rest, secure credentials, untrusted input handling and resource limits. |
| NFR-04 | Structured logs with correlation identifiers; never log confidential document contents or credentials. |
| NFR-05 | Persistent state, idempotency, bounded retries and recoverability; do not block workers waiting for Textract. |
| NFR-06 | Versioned output contracts; no dependency on future AI systems. |
| NFR-07 | Unit, integration, boundary, failure, concurrency and end-to-end tests; synthetic data unless approved; distinguish mocked from live AWS evidence. |
| NFR-08 | Documentation and ADRs maintained; no fixed development deadline. |

## Open decisions register
Approval cross-reference (2026-12-12): ADR-0005 supersedes the historical Open labels
below for PostgreSQL/Psycopg (O-01 engine), changed-case conflict and within-case PDF
deduplication (O-03), successful-case configurable 3600-second retention and S3
versioning (O-06), and UUID ingestion IDs (O-09). Python 3.12 is also approved.
Detailed schemas, recovery/retry policy, failed/output retention and other unresolved
items remain open. AWS region is not selected.

| ID | Decision | Status / required by |
|---|---|---|
| O-01 | Database engine and data/access model | Open / M01 |
| O-02 | AWS region, credential method, resource names and IAM | Open / M01 |
| O-03 | Same case changed content, duplicate ZIP/PDF scope and retry semantics | Open / architecture M01 |
| O-04 | ZIP/PDF size, entry count, expansion and compression limits | Open / before M02–M03 validation |
| O-05 | Worker concurrency, retry and timeout budgets | Open / before relevant workers |
| O-06 | One-hour retention proposal, failed-ingestion retention, output retention and versioning policy | Open / before cleanup; design M01 |
| O-07 | Deployment host | Open / M06 |
| O-08 | Downstream completion notification | Recommended, not approved |
| O-09 | Manual ingestion ID generation and exact output collision policy | Open / M01 contracts |

No additional numerical workload limits are approved here. PostgreSQL is selected
by ADR-0003/ADR-0005; region remains unselected. ADR-0004/ADR-0005 record the accepted
successful-case retention default.
