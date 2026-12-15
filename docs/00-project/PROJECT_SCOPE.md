# Project Scope

Status: Draft for owner approval.

## In scope
Manual S3 ZIP upload, S3/SQS event ingestion, case identification, safe ZIP extraction, SHA-256 hashing, PDF validation, duplicate detection, asynchronous Textract text detection, TXT/JSON and case manifest publication, excluded/failed document reporting, persistent state, configurable cleanup, testing, documentation and final Docker deployment.

## Out of scope
RAG, Bedrock Knowledge Bases, embeddings, OpenSearch, LLMs, agentic workflows, SOP management, Word/report generation and human-in-the-loop. Lambda is not required. No upload API, Kubernetes, ECS or extra extraction APIs are required for the initial prototype.

## M01 boundary
Requirements, architecture, state model, database evaluation and decision, initial integration contracts, AWS/IAM design, repository setup, local Python configuration, AWS/state-store connectivity, logging and test foundation. Do not implement queue consumers, ZIP/PDF processing, Textract jobs, publication or cleanup yet. Docker implementation is deferred to M06.

## Change control
Any expansion requires owner approval and updates to requirements, milestone plan and affected ADRs. Future compatibility is achieved through clean interfaces and versioned contracts, not speculative infrastructure.
