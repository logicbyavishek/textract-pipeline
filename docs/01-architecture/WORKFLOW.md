# Workflow
Status: proposed refinement of supplied high/low-level diagrams.
1. Receive S3 event; decode key, validate event and case string, identify exact object version. Claim ingestion atomically.
2. Download bounded ZIP, hash, validate archive, reserve case ownership under approved duplicate policy. Safely extract PDFs and hash streaming; reject unsafe archive before any Textract submission.
3. Register all document records and seal inventory; validate PDF structure, size, encryption and page count (50 inclusive by default). Record excluded documents individually.
4. Deduplicate within case using hash and atomic claim. Upload eligible PDFs to temporary S3. Persist submission intent; start asynchronous text detection; persist job ID. Release ingestion message only after all work is terminal or durably recoverable.
5. Result worker consumes SNS/SQS completion; verify job identity, collect all NextToken pages, normalize page-wise text, record failure or retry as appropriate. Treat partial success as incomplete, not full success.
6. Publish document outputs idempotently; finalize document status. When inventory sealed and all documents terminal, claim case finalization, generate exclusion report and manifest, verify outputs, commit final outcome and cleanup deadline.
7. Cleanup worker claims due assets, deletes exact originals/temporary versions, verifies and records completion; never deletes final outputs.

Rejected archives and conflicting uploads retain separate attempt records; they must not mutate the existing case. Failed-ingestion retention and rejection reporting location remain open. Recovery scans reclaim expired leases, reconcile pending jobs and incomplete publication; no worker waits synchronously for Textract completion.
