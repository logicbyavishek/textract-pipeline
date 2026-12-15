# System architecture
Status: proposed baseline; implementation not verified. References: FR-01–FR-12, NFR-01–08 in Batch 1.

One Python distribution, three independent process entry points (ingestion, result, cleanup). Run locally through M05; reuse one Docker image in M06. No API, Lambda, broker beyond SQS, or AI downstream dependency.

```mermaid
flowchart LR
 S3[incoming S3] --> Q[Ingestion SQS] --> I[Ingestion worker]
 I --> T[Temporary S3] --> X[Async Textract]
 X --> N[SNS] --> RQ[Result SQS] --> R[Result worker]
 R --> O[Output S3]
 I <--> DB[(State store)]
 R <--> DB
 C[Cleanup worker] <--> DB
 C --> S3
 C --> T
```
Workers orchestrate services; services use domain models and narrowly scoped infrastructure adapters. Composition occurs at worker entry points. No generic repository framework. Ingestion and result workers also run bounded reconciliation passes for their own outstanding work; cleanup polls due deadlines. No fourth service required initially.

## Reliability boundaries
SQS standard delivery is at least once; ordering is not guaranteed. Persist claims and recoverable progress before acknowledging. Extend visibility during active work; use bounded retries and DLQs. Never hold a database transaction during AWS calls. Use leases with expiry and fencing/version checks; external writes must also be idempotent. Acknowledge only after durable completion or durable handoff to a recovery path. A duplicate event with an active claim is not proof of completion.

## Risks and mitigations
- S3 key replacement: propose versioned input and immutable ingestion keys; fetch exact version. Never use ETag as SHA-256.
- Crash between Textract submission and job persistence: persist submission intent and stable ClientRequestToken before calling; retry identical parameters within supported token lifetime; reconcile ambiguous older jobs manually rather than blindly resubmit.
- Early completion notification: retry lookup or persist unmatched notification for reconciliation; do not discard.
- Partial publication: immutable output ownership, manifest last, verify expected keys and checksums; recover publication without re-extraction.
- ZIP bombs/path traversal: enforce actual streamed limits, reject unsafe entries, isolate temporary workspace.
- Cleanup races: only eligible terminal records, exact object versions, persistent deadlines, retry and verify.
- Cost and throttling: bounded concurrency, backoff, explicit live test opt-in; quotas and prices require verification before M04.

## M01 boundary
Configuration, SDK session/client creation, selected store connectivity, logging, test harness and documentation only. No queue consumption, extraction, publication or deletion implementation yet. AWS resources: private S3, ingestion/result queues and DLQs, SNS topic and Textract notification role, selected state store; detailed IAM and contracts in Batch 3. Region and account not confirmed.
