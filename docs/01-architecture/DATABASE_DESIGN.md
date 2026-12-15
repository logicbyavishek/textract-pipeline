# Database design and access patterns
Status: recommendation pending owner approval (O-01).

## Logical records
- Ingestion: ingestion ID, bucket/key/version, case string, ZIP hash, state, reason, timestamps, lease/version. Unique source object identity; conflicting ingestion ID rejected.
- Case: case number primary key, accepted ingestion ID, ZIP hash, inventory sealed, state, outcome, expected document count, manifest key, version.
- Document: case + document ID primary key, source name, hash, validation metadata, state, reason, output keys, retry/lease metadata. Separate hash claim unique on (case, PDF hash), referencing canonical document; duplicate records remain reportable.
- Textract job: submission token unique, document reference, job ID unique when known, request fingerprint, state, timestamps.
- Cleanup asset: exact bucket/key/version, deadline, state, attempts, lease; unique asset identity per owning ingestion.

## Access patterns and comparison
| Operation | PostgreSQL | DynamoDB |
|---|---|---|
| Claim source event/case/hash | Unique constraints + transaction | Conditional Put/transaction with sentinel items |
| List case documents | Indexed case FK | Query partition by case |
| Lookup job/token | Unique indexes | Dedicated lookup items or GSI (eventual consistency) |
| Finalize sealed case | Lock case row, consistent terminal check | Transactional counter updates and conditional finalizer claim |
| Claim due cleanup/retries | Indexed deadline, FOR UPDATE SKIP LOCKED | Sharded due-time GSI, conditional claims; eventual index visibility |
| Audit and investigate | Flexible SQL joins | Preplanned queries or scans |

Recommend PostgreSQL initially: relational integrity, atomic multi-record transitions, straightforward due-work queries and local debugging suit the current access patterns. DynamoDB is viable with carefully designed conditional writes, lookup items and counters; less database server maintenance but more application modeling complexity. PostgreSQL requires running a local service, migrations, backups and production hosting; DynamoDB requires AWS access or an emulator and capacity/index planning. Cost winner cannot be determined without workload, hosting and region; no free-tier promise.

Proposed PostgreSQL indexes: unique source identity, case PK, document case FK, hash claim composite PK, unique token/job ID, partial due-work indexes on state/deadline. Serialize document terminal updates and case finalization on the case row or use atomic counters; do not hold locks across network calls. Use psycopg 3 and explicit SQL/migrations if approved; avoid ORM unless justified. M01 connectivity probe only, schema implementation in relevant milestones. No database credentials in repository.

Duplicate policy proposal (O-03): same case and ZIP hash after completion = no-op attempt; same case changed hash = conflict; same case active = do not start parallel work; failed same-content attempt = resume existing owner under lease, not new output ownership. Across different cases no deduplication/reuse initially; within case identical eligible PDFs use canonical hash claim, report duplicate explicitly. Failed canonical document remains visible and retryable; no silent substitution. Exact failed-attempt operator policy pending.
