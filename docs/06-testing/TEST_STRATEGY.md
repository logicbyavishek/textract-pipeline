# Test strategy

Use synthetic data, deterministic fixtures and isolated configuration. Default tests must be offline: inject sessions/connections or use botocore Stubber, isolate credential environment and disable EC2 metadata in tests. Never consume real queue messages or submit Textract jobs in M01.

M01: follow the milestone TEST_PLAN.md for package imports, settings, AWS factory, PostgreSQL factory, logging and diagnostics. Cover success, invalid inputs, missing configuration, denied access, resource closure and secret-safe failure paths. Run pytest excluding integration, Ruff lint and format checks and locked dependency sync. Live read-only diagnostics require explicit owner approval and separate evidence. No blanket coverage threshold is imposed.

Later milestones: test ZIP integrity and traversal/resource limits (M02), PDF boundaries including 50/51 pages and concurrent duplicate claims (M03), Textract pagination, retries and duplicate notifications (M04), publication recovery, retention and exact-version deletion plus local end-to-end tests (M05), container restart and deployment verification (M06). These are planned, not implemented.

Record command, exit code, counts, date, scope, sanitized failure and relevant acceptance ID. Distinguish PASS, FAIL, SKIPPED and NOT RUN. Mocked success does not establish live permissions or connectivity. See M01 ACCEPTANCE_CRITERIA.md for mandatory gates.
