# Storage design
Status: proposed; O-06/O-09 require owner approval.

Preserve original S3 layout:
```
incoming/<case>/<ingestion-id>/<case>.zip
temporary/<case>/<ingestion-id>/pdfs/<document-id>.pdf
temporary/<case>/<ingestion-id>/textract-raw/<document-id>.json
outputs/<case>/documents/<document-id>.txt
outputs/<case>/structured/<document-id>.json
outputs/<case>/not_analyzed.txt
outputs/<case>/manifest.json
```
Case is exactly five ASCII digits. Proposed uploader-generated UUID ingestion ID; never reuse a key. Document IDs allocated once from sealed inventory, e.g. DOC-001, not original filenames. Original names are metadata only. Proposed one accepted content version per case; changed content conflicts until explicit revision policy. This preserves case-level output paths without silent overwrites.

Enable private storage, encryption and proposed bucket versioning; persist object version IDs. Filter ObjectCreated events to incoming/ and .zip; validate again in worker. Local temporary directories isolated per attempt, bounded and removed on exit; crash leftovers handled separately. No hardcoded paths.

Publish document objects and exclusion report before manifest; verify expected sizes/checksums and use conditional creation or compare existing identical content on retry. Manifest is publication marker; consumers must not treat prefix listing as completion. State store reconciliation handles crash after manifest write. Failed or conflicting attempts must not write into another case's output prefix. Exact rejection reporting contract pending Batch 3.
