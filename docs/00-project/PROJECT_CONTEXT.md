# Project Context

Status: Draft for owner approval | Milestone: M01

## Identity and objective
Amazon Textract — Automated Document Extraction Pipeline is an independently deployable Python backend that converts manually uploaded S3 ZIP archives containing PDFs into standardized text and JSON outputs for downstream consumption.

## Operating model
S3 object creation → SQS → ingestion worker → safe ZIP extraction and hashing → PDF eligibility and deduplication → asynchronous Textract → SNS/SQS result worker → output publication and verification → scheduled cleanup worker.

## Engineering approach
Develop and verify locally using uv; Docker is mandatory for final deployment in M06, not initial development. Use a modular application with independent worker entry points, environment-driven settings, persistent processing state, automated tests and documentation-driven decisions.

## Success
Every document has an explicit outcome; outputs preserve identity and page boundaries; retries do not silently duplicate work or overwrite completed cases; temporary assets are removed according to policy only when safe.

## Authority
The Final Project Definition and project instructions define requirements; the Development Strategy Override supersedes earlier Docker timing. Unresolved policies require owner approval and ADRs where architectural.
