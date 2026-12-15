# Status and reason codes
Status: proposed external vocabulary aligned with PROCESSING_STATE_MODEL.md.

Ingestion: RECEIVED, VALIDATING, REGISTERED, DISPATCHED, REJECTED, DUPLICATE, CONFLICT, FAILED.
Case: REGISTERED, PROCESSING, FINALIZING, PUBLISHED, FAILED. Outcome: COMPLETE, PARTIAL, NO_SUCCESS (only for published cases).
Document: DISCOVERED, VALIDATING, READY, SUBMITTING, SUBMITTED, COLLECTING, PUBLISHING, SUCCEEDED, EXCLUDED, DUPLICATE, FAILED.
Cleanup: PENDING, CLAIMED, DELETED, FAILED.

| Reason | Scope | Meaning |
|---|---|---|
| INVALID_CASE_NUMBER | ingestion | Not five ASCII digits |
| INVALID_INPUT_KEY | ingestion | Contract mismatch |
| INVALID_ZIP | ingestion | Invalid/corrupt archive |
| UNSAFE_ARCHIVE | ingestion | Unsafe entry or path |
| ARCHIVE_LIMIT_EXCEEDED | ingestion | Resource limit breached |
| DUPLICATE_ZIP | ingestion | Same accepted case/content |
| CASE_CONTENT_CONFLICT | ingestion | Changed content for existing case |
| INVALID_PDF | document | Unreadable/invalid PDF |
| ENCRYPTED_PDF | document | Encrypted PDF |
| FILE_SIZE_EXCEEDED | document | PDF size limit |
| PAGE_LIMIT_EXCEEDED | document | Page count above limit |
| UNSUPPORTED_FORMAT | document | Unsupported document |
| DUPLICATE_PDF | document | Same hash within case |
| TEXTRACT_FAILED | document | Terminal extraction failure |
| PROCESSING_TIMEOUT | processing | Retry/timeout budget exhausted |
| OUTPUT_CONFLICT | publication | Existing incompatible output |
| OUTPUT_PUBLICATION_FAILED | publication | Exhausted publication retries |
| CLEANUP_FAILED | cleanup | Exhausted deletion retries |

Reason codes are stable machine-readable strings, separate from lifecycle. Retryable errors do not immediately mark terminal failure. Store safe diagnostic details, stage and attempt count internally. Never expose credentials or extracted content. Add codes through documented contract changes; test terminal transitions and unknown-code handling.
