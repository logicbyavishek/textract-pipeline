# ADR-0004 — Retention strategy
Status: accepted for successful-case retention and versioning; failed/output retention open.
Decision: persistent cleanup deadlines per asset, initially one hour after verified case publication; separate failed-ingestion retention to be approved. Cleanup worker claims due records, deletes exact versions, verifies, retries and records outcomes. No deletion of active inputs or final outputs.
Alternatives: sleep in worker (not durable); S3 lifecycle alone (cannot express verified-publication prerequisite reliably).
Consequences: state store and reconciliation required; versioned objects need explicit version deletion and permissions. Lifecycle rules may be a separately approved safety net, never an active-input timer. Output retention and failed retention remain open.
