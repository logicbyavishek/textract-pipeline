# Security baseline
Status: requirements and proposed controls; not verified.

Private S3 with Block Public Access, versioning, encryption at rest and TLS. Proposed SSE-S3 baseline; KMS requirements remain open. Encrypt SQS/SNS and PostgreSQL connections where remote; restrict database network access. Separate development resources from production; synthetic fixtures only. Use Boto3 default credential chain, preferably short-lived named AWS profile/SSO locally and workload identity in deployment. No embedded keys, committed .env, secrets in CLI output or raw event logs. Never expose document contents, filenames or raw object keys in logs; use opaque correlation IDs and safe reason codes. Database passwords supplied securely; restrict DB role to application schema; separate migration role when practical.

Treat archives and PDFs as hostile: bounded streaming, path containment, reject links and unsafe names, isolated temp storage, no execution, cleanup on exit and controlled crash recovery. Validate PDF parser dependencies and pin dependency lockfile. Restrict filesystem permissions. Avoid storing real documents in repository or test artifacts. Review git diff before commits. No claim of regulatory compliance.

M01: validate config, redaction and credential handling, document resource permissions, verify read-only connectivity with approved dev resources. M02–M05: test archive/PDF security, retries, output isolation and retention. M06: container user, secrets, network, restart and deployment security review.
