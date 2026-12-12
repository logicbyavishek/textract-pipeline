# ADR-0001 — Local-first development
Status: accepted by existing development strategy override.
Context: Docker mandatory for final deployment, but initial development must be local.
Decision: Python/uv locally through M05; Dockerization and deployment in M06. Same application code and environment-driven configuration across environments.
Alternatives: Docker-first (superseded); separate local/production code (rejected due to drift).
Consequences: local setup simpler; container compatibility must be verified later. No claim of Docker verification before M06.
