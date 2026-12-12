# Retention policy
Status: approved successful-case default and versioning; failed/output retention unresolved.

Default retention: 3600 seconds after verified publication, configurable. Schedule exact incoming ZIP version and all temporary PDF/raw-result versions after case output verification. Persist asset key, version ID, due_at UTC, status, attempt count and lease information. Active input must never be deleted based solely on age. Local scratch cleanup on normal exit; crash leftovers require safe ownership/age checks and active lease protection.

Cleanup worker claims due assets atomically, checks publication prerequisite, deletes exact S3 version and verifies absence. A delete marker alone is not deletion of underlying version. Handle retries, expired leases and already absent versions idempotently; access denied is not proof of absence. Never delete final outputs. Track unexpected versions and delete markers separately; do not blindly purge versions. Lifecycle rules only after separate approval and never as an active-input timer.

Failed, rejected, duplicate and conflicting attempts need a separately approved retention rule before cleanup is enabled for them; record assets and alert on backlog meanwhile. Output retention remains business-policy dependent. No indefinite-retention claim or automatic deletion of failed inputs. Test deadline boundary, active case, versioned deletion, retry, restart and output protection in M05. M01 documents policy only.
