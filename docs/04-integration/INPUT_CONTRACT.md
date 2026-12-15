# Input contract v1
Status: approved architecture baseline; detailed validation policies below are proposed for M02/M03.

Manual uploader creates a fresh UUID (canonical lowercase hyphenated representation) and uploads one ZIP to `incoming/<case>/<ingestion-id>/<case>.zip` in the configured private versioned bucket. Example: `incoming/01234/550e8400-e29b-41d4-a716-446655440000/01234.zip`. Case is exactly five ASCII digits, stored as a string. Filename case must match directory case. Never reuse a key. Upload completion triggers ingestion; no API required.

Worker validates bucket, decoded key, version ID and event type before downloading the exact object version. Do not trust MIME type, ETag as SHA-256, filenames or ZIP metadata. Stream SHA-256; bound compressed bytes, expanded bytes, entry count and compression ratio. Reject unsafe paths, symlinks, duplicate normalized names, encrypted entries, nested archives and corrupt archives. Unsupported entries and empty archives require explicit policy approval before M02; never silently ignore them. Use isolated temporary directories and generated document identifiers. Individual invalid PDFs are excluded without rejecting other eligible PDFs. Default maximum pages: 50 inclusive. Other numeric limits remain open.

Same case and same ZIP hash: idempotent skip or controlled recovery of original work. Same case and changed hash: conflict, no overwrite. Same PDF hash within case: duplicate; across cases: independent processing. Persist attempt identity and exact S3 version; event replay is not a new attempt. Never register a business case from an invalid case number.

M02 tests: leading zero, invalid case, malformed UUID, wrong filename, encoded key, wrong bucket, missing version, duplicate event, unsafe ZIP, changed content, empty archive policy and resource boundaries. M01 only documents this contract.
