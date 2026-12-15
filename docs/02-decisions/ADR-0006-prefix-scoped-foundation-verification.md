# ADR-0006: Prefix-scoped S3 foundation diagnostics

Status: ACCEPTED - owner authorized the AC04 amendment and the narrowly scoped
PUBLIC TEMPORARY correction if confirmed by effective-privilege inspection.
Date: 2026-12-16. Scope: M01 acceptance and diagnostics only.

## Context and technical justification

The owner confirms s3:ListBucket is intentionally restricted by approved prefixes.
HeadBucket requires s3:ListBucket but has no Prefix request parameter. Therefore
the request cannot satisfy a prefix-conditioned Allow, while ListObjectsV2 with
Prefix=incoming/ can. The recorded live checks succeeded for bucket location and
the approved prefix listing while HeadBucket returned access_denied. This
confirms HeadBucket is an unsuitable extra gate for the intended permission
scope; it does not establish that every possible policy layer was inspected.
No IAM policy was fetched or modified.
Sources: [HeadBucket](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadBucket.html)
and [S3 prefix conditions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/amazon-s3-policy-keys.html).

## Proposed exact AC04 replacement

"AWS factory and diagnostics safe: mocked tests; approved live STS identity,
GetBucketLocation matching the configured region, ListObjectsV2 on the approved
incoming/ prefix with MaxKeys=1, and GetQueueAttributes for both configured
application queues succeed. Empty prefix listings count as successful authorized
connectivity. Do not print object keys, modify objects or consume messages.
HeadBucket is not a required gate under the prefix-restricted IAM policy."

The owner authorized this replacement. Both diagnostic entry points now verify
matching bucket location and prefix-scoped listing, with regression tests. No IAM
broadening, resource changes or Textract authorization inference.

## PUBLIC TEMPORARY revocation — owner-reported completion

The owner reports that the authorized PUBLIC TEMPORARY revocation on
`textract_dev` was successfully committed. This completion evidence is
owner-provided; it was not independently rerun in this documentation update.
The narrowly scoped SQL was:

```sql
BEGIN;
REVOKE TEMPORARY ON DATABASE textract_dev FROM PUBLIC;
COMMIT;
```

This removes implicit temporary-object creation from roles relying solely on
PUBLIC in this database. CONNECT, explicit grants, ownership, passwords and other
databases are unchanged. Roles with independent privileges can retain TEMP.
PostgreSQL grants PUBLIC CONNECT and TEMPORARY by default; revoking TEMP from
textract_app alone cannot negate PUBLIC.
See [PostgreSQL privileges](https://www.postgresql.org/docs/18/ddl-priv.html).

No credentials were changed or stored by the repository correction; no unrelated
grants were authorized for modification. The owner separately confirmed rotation
of the previously exposed password; its value is not recorded here.

## TLS limitation and acceptance

An unavailable SQL setting is not proof that RDS permits plaintext, and a
verify-full client session is not proof that the server rejects plaintext.
AWS documents rds.force_ssl in the parameter group (default on for PostgreSQL
15+), but a default is not evidence of this instance's applied configuration.
An earlier read-only DescribeDBInstances call was denied. The owner subsequently
verified `rds.force_ssl=1` in the associated parameter group using the AWS RDS
console. This is console-based configuration evidence, separate from the SQL
runtime check. The SQL `server_force_ssl` check remains unavailable, so no
automated PASS is recorded; no parameter-group apply/in-sync status was supplied.
No IAM or parameter-group change is requested.

Sources: [RDS TLS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html)
and [view parameter values](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithParamGroups.Viewing.html).

AC05 requires runtime SELECT 1 and its approved addendum requires verify-full
TLS and role/privilege/TLS metadata checks. The owner reports all 16 runtime
database checks passed, with the separate `server_force_ssl` check unavailable
through SQL. Keep that check UNAVAILABLE rather than converting console evidence
into an automated PASS. Console configuration shows `rds.force_ssl=1`; this is
recorded as separate control-plane evidence and not proof of SQL visibility or
reported apply status. Preserve `sslmode=verify-full`; no plaintext probe was
made.
