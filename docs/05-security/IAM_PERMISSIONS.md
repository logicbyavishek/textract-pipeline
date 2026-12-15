# AWS resources and IAM design
Status: proposed least-privilege matrix; no policies deployed. Region, account, names, encryption policy and credential profile must be confirmed before live verification.

Resources: private versioned S3 bucket with incoming/, temporary/, outputs/ prefixes; standard ingestion and result SQS queues plus separate DLQs; SNS Textract completion topic; Textract service notification role; PostgreSQL state store (not an AWS requirement). Keep bucket/queues/topic/Textract in compatible same-region configuration. Provisioning identity separate from runtime identities. M01 requires only approved dev resources for connectivity; do not create paid resources or submit Textract jobs without approval.

| Principal | Actions | Resource scope |
|---|---|---|
| Manual uploader | s3:PutObject | incoming/* |
| Ingestion worker | sqs:ReceiveMessage, DeleteMessage, ChangeMessageVisibility, GetQueueAttributes | ingestion queue |
| Ingestion worker | s3:GetObjectVersion, GetObject | incoming/*; temporary PDF reads as required |
| Ingestion worker | s3:PutObject | temporary/*/pdfs/* |
| Ingestion worker | textract:StartDocumentTextDetection | * where API requires |
| Ingestion worker | iam:PassRole | exact Textract notification role, restrict passed-to service |
| Result worker | sqs:ReceiveMessage, DeleteMessage, ChangeMessageVisibility, GetQueueAttributes | result queue |
| Result worker | textract:GetDocumentTextDetection | * where API requires |
| Result worker | s3:PutObject, GetObject, GetObjectVersion | outputs/* and temporary raw result prefix as needed |
| Cleanup worker | s3:DeleteObjectVersion, GetObjectVersion | incoming/* and temporary/* only |
| Cleanup worker | s3:ListBucketVersions | bucket, restricted to cleanup prefixes as supported |
| Textract notification role | sns:Publish | exact completion topic |

S3 queue resource policy permits s3.amazonaws.com SendMessage restricted by source bucket ARN and account. Result queue policy permits sns.amazonaws.com SendMessage restricted to exact topic ARN. Textract notification role trusts textract.amazonaws.com with supported confused-deputy conditions. Verify Textract S3 access and topic naming requirements before M04. If SSE-KMS is selected, add only required key grants and service policies. Never grant cleanup deletion on outputs. No broad admin runtime role.

M01 read-only checks: STS GetCallerIdentity (do not log account/ARN unnecessarily), GetBucketLocation, ListObjectsV2 restricted to the approved `incoming/` prefix, GetQueueAttributes on configured queues, PostgreSQL SELECT 1. HeadBucket is intentionally not used: it has no Prefix parameter and would require bucket-wide ListBucket authorization, which the approved policy does not grant. No IAM permission is broadened. No queue consumption, upload, deletion or Textract job submission for smoke tests. Textract connectivity/permissions cannot be fully proven by STS; verify in M04. Check actual API authorization requirements and resource policies against official AWS docs before provisioning; matrix is not deployable IAM JSON.
