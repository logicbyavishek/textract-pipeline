# Output contract v1
Status: proposed detailed schema; approved case-level layout. Implementation M05.

```
outputs/<case>/documents/<document-id>.txt
outputs/<case>/structured/<document-id>.json
outputs/<case>/not_analyzed.txt
outputs/<case>/manifest.json
```
Document IDs are stable within a sealed inventory (e.g. DOC-001). TXT is UTF-8, LF, with explicit `--- Page N ---` boundaries in page order. JSON is UTF-8; schema_version is "1.0". Document JSON contains case_number, ingestion_id, document_id, original_filename, sha256, page_count, textract_job_id, pages (array of {page_number, text}), and processed_at (UTC ISO 8601). No raw Textract response is required in final outputs. Preserve blank pages and distinguish missing results from blank text.

Manifest fields: schema_version, case_number, ingestion_id, lifecycle (PUBLISHED), outcome (COMPLETE/PARTIAL/NO_SUCCESS), processing_complete (true when all documents terminal and package verified), extraction_complete (true only for COMPLETE), counts (total, succeeded, excluded, duplicate, failed), documents (array of document_id, original_filename, status, reason_code, txt_key, json_key), created_at, published_at. Counts must sum to total. Output keys null for non-success; reason_code null for success. Duplicate documents count as non-success. A published case with no successful documents is NO_SUCCESS. Case-level failure before publication is tracked in state store, not a misleading published manifest.

Example manifest (illustrative):
```json
{"schema_version":"1.0","case_number":"01234","ingestion_id":"550e8400-e29b-41d4-a716-446655440000","lifecycle":"PUBLISHED","outcome":"NO_SUCCESS","processing_complete":true,"extraction_complete":false,"counts":{"total":1,"succeeded":0,"excluded":1,"duplicate":0,"failed":0},"documents":[{"document_id":"DOC-001","original_filename":"sample.pdf","status":"EXCLUDED","reason_code":"PAGE_LIMIT_EXCEEDED","txt_key":null,"json_key":null}],"created_at":"2026-01-01T00:00:00Z","published_at":"2026-01-01T00:01:00Z"}
```
`not_analyzed.txt` lists every excluded, duplicate or failed document with ID, safely escaped filename and reason; if none, explicitly say none. Never include extracted text in error reporting. Publish and verify document outputs and report before conditionally creating manifest; compare identical existing content on retry, otherwise conflict. Persist publication and cleanup schedule transactionally after verification; reconcile crash gaps. Consumers use manifest as commit marker, not prefix listing. Rejected/conflicting attempts remain in state store; separate S3 rejection reports are not approved. Test schema, count invariants, page boundaries, retries, collision and partial publication.
