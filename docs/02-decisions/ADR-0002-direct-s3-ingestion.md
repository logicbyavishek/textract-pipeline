# ADR-0002 — Direct S3 ingestion
Status: accepted for core workflow; implementation refinements proposed.
Decision: manual S3 upload → S3 notification → standard SQS → Python worker. Textract completion via SNS/SQS. No API or Lambda required.
Alternatives: polling S3 (unnecessary polling), API-mediated upload (out of scope).
Consequences: at-least-once delivery requires durable idempotency, visibility management, DLQ and reconciliation. Versioned immutable input keys and uploader-generated UUID approved.
