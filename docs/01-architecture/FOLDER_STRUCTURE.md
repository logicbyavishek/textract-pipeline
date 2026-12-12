# Folder structure
Status: proposed baseline matching scaffold.

`src/textract_pipeline/core`: settings, logging, common errors. `domain`: state enums and business records without AWS SDK imports. `infrastructure/aws`: session and service adapters. `infrastructure/persistence`: selected store adapter. `services/{ingestion,validation,deduplication,extraction,publication,retention}`: use cases, added only as milestones require. `workers`: process entry points and composition. `tests/{unit,integration,e2e,fixtures}`: isolated tests and synthetic fixtures. `scripts`: explicit developer probes. `docs`: specifications, ADRs, milestone evidence. Root AGENTS.md governs Codex scope.

M01: initialize uv src-layout package with Python 3.12 (proposed), settings, logging, SDK factory, selected store probe and tests. Use standard library logging, Pydantic Settings, Boto3, pytest; add store driver only after decision approval. No empty Python modules solely to fill the tree; preserve existing scaffold placeholders. No Docker files before M06. Keep imports free of network calls and configuration side effects. No credentials or real documents in Git.
