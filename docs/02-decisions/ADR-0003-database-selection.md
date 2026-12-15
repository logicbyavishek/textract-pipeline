# ADR-0003 — State store selection
Status: accepted by project owner.
Decision: PostgreSQL with psycopg 3, explicit transactions and migrations. See DATABASE_DESIGN.md for access patterns and comparison.
Alternative: DynamoDB conditional writes/transactions and indexed access patterns.
Rationale: relational constraints and due-work queries reduce initial modeling complexity; no workload evidence justifies a cost or scale claim.
Consequences: PostgreSQL operations are required. The owner-approved M01 development target is the existing RDS PostgreSQL database `textract_dev`; a local PostgreSQL installation is not an M01 prerequisite. Runtime connections use `textract_app` and `sslmode=verify-full`. Schema implementation follows milestone scope. Revisit if operational constraints or measured workload favor DynamoDB.
