# Documentation Policy

Status: Proposed baseline.

Write formal technical documentation and code in English. Keep documentation proportional and version controlled.

## Before implementation
Review requirements and relevant architecture; identify affected components, alternatives, risks and acceptance criteria. Record significant decisions in ADRs with context, alternatives, decision, consequences and status (proposed, accepted, superseded). Do not silently resolve open business requirements.

## After implementation
Record changed files, actual tests and outcomes, deviations, limitations and status. Update affected architecture, contracts, milestone logs and changelog. Never claim an unexecuted test or unmodified document was completed.

## Repository ownership
`00-project` defines scope and requirements; `01-architecture` describes design; `02-decisions` records decisions; `03-milestones` defines task specifications and evidence; `04-integration` defines contracts; `05-security` defines controls; `06-testing` records strategy and results; `07-deployment` covers deployment. Root AGENTS.md will guide Codex after review.

## Evidence and precedence
The Local-First override supersedes older Docker scheduling. Accepted ADRs govern architectural choices but cannot silently change requirements. Conflicts must be escalated to the owner. Keep proposed, implemented and verified statuses distinct. Never store credentials or confidential document contents in documentation.
