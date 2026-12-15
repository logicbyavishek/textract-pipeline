# Processing state model
Status: proposed; names are internal, external reason codes finalized in Batch 3.

| Entity | States / transitions |
|---|---|
| Ingestion attempt | RECEIVED → VALIDATING → REGISTERED → DISPATCHED; VALIDATING → REJECTED / DUPLICATE / CONFLICT; nonterminal → FAILED on exhausted retries |
| Case | REGISTERED → PROCESSING → FINALIZING → PUBLISHED; unrecoverable failure → FAILED |
| Document | DISCOVERED → VALIDATING → READY → SUBMITTING → SUBMITTED → COLLECTING → PUBLISHING → SUCCEEDED; VALIDATING → EXCLUDED; VALIDATING → DUPLICATE; nonterminal → FAILED on exhausted retries |
| Cleanup asset | PENDING → CLAIMED → DELETED; CLAIMED → PENDING on retry; exhausted → FAILED |

Case publication outcome is separate from lifecycle: COMPLETE (all documents succeeded), PARTIAL (some succeeded and some did not), NO_SUCCESS (none succeeded); proposed duplicate policy counts duplicates as non-success and reports them explicitly. Empty archive policy pending. FAILED case means publication or case-level processing failed, not simply a document exclusion. Cleanup status never changes extraction outcome.

Terminal documents: SUCCEEDED, EXCLUDED, DUPLICATE, FAILED. Terminal attempts: DISPATCHED (durable handoff, not case completion), REJECTED, DUPLICATE, CONFLICT, FAILED. A sealed inventory and all terminal documents are prerequisites for finalization; terminal document status is recorded only after required output verification for success. Conditional claim ensures one finalizer. Persist outcome, publication marker and cleanup schedule atomically in state store after S3 verification; reconciliation repairs crash gaps.

Every transition checks expected state and version/lease token; terminal states immutable except explicit operator-controlled recovery policy. Retries retain stage, attempt count, next_retry_at, error code and lease expiry rather than resetting entire workflow. Store timestamps in UTC. No confidential text in errors. Test invalid transitions, duplicate delivery, expired claims, concurrent finalization, early notification and crash after external write.
