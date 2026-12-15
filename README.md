# Amazon Textract — Automated Document Extraction Pipeline

Current status (2026-12-16): READY FOR OWNER CHECKPOINT.
Previously recorded offline checks pass (111 tests); prefix-scoped AWS checks
pass. The owner reports restored RDS connectivity, 16 runtime database checks
passed and PUBLIC TEMPORARY revoked. The owner also confirmed rotation of the
previously exposed password. Console configuration separately confirms
`rds.force_ssl=1`; the SQL `server_force_ssl` check remains unavailable, not an
automated PASS. `sslmode=verify-full` is preserved. AC10 remains pending. See the
[latest verification](docs/03-milestones/M01-foundation/VERIFICATION_2026-12-16.md).

Status: M01 implemented and offline-verified; closure pending the owner checkpoint.

A local-first Python foundation for an event-driven extraction service: manual S3 ZIP upload → SQS → validation and deduplication → asynchronous Textract → TXT/JSON and manifest → retention cleanup. Docker deployment is planned for M06. No downstream AI functionality is in scope.

## Prerequisites
Windows PowerShell (current development environment), Git, Python 3.12 and uv. Approved AWS development resources and a local PostgreSQL database are needed for live acceptance, not offline tests.

## Local setup
In PowerShell, set a workspace cache if the default uv cache is inaccessible:
`$env:UV_CACHE_DIR = Join-Path (Get-Location) '.uv-cache'`.
Python must be >=3.12,<3.13. `.python-version` selects 3.12; uv.lock pins dependencies.

From repository root, run `uv sync --locked`. Copy `.env.example` to `.env` locally if needed; use owner-approved settings only. Use the standard AWS credential chain or approved profile; never commit credentials or DSNs. Do not create resources merely to make a test pass.

```powershell
uv run python scripts/check_environment.py
uv run ruff check .
uv run ruff format --check .
uv run pytest -m "not integration"
```

After explicit approval of targets only:
```powershell
uv run python scripts/check_environment.py --aws
uv run python scripts/check_environment.py --db
```

Default diagnostics validate configuration only, with no network. Environment variables
override the optional .env. The example runs offline without edits; optional service
settings are commented placeholders. Do not overwrite an existing .env.

AWS checks require region, approved bucket and configured queues for full acceptance.
Checks use STS GetCallerIdentity, GetBucketLocation, ListObjectsV2 limited to the
approved `incoming/` prefix, and SQS GetQueueAttributes. HeadBucket is intentionally
omitted because it cannot scope ListBucket authorization to the approved prefix;
no IAM permissions are broadened. Missing bucket/queue checks report SKIPPED,
not PASS. An exit 0 with skipped resources is not full acceptance. Missing region
or DATABASE_URL fails its requested service check; any failure returns exit 1.
Flags may be combined. Database probe uses SELECT 1 with a 5-second statement timeout.
AWS connection/read defaults are 5/10 seconds with 3 total standard retry attempts;
database connection timeout defaults to 5 seconds. Resources close through context
managers. Local PostgreSQL setup is owner-controlled; remote production access
requires an approved TLS policy.

Factories and configuration/logging setup are explicit, with no import-time setup.
`configure_logging()` owns a handler on the textract_pipeline logger. Use controlled
event messages and opaque correlation IDs. JSON excludes arbitrary extras, exception
text, stack traces and formatting arguments; it is not a general-purpose text redactor.
Never put secrets in messages, logger names or correlation IDs, or print settings
dumps or raw validation/SDK/driver errors. Diagnostics emit controlled categories.

Verification on 2026-12-12: locked sync, package/module imports, Ruff lint/format,
63 offline tests and default diagnostics passed. Live AWS/PostgreSQL checks were
not run. No workers, processing, Docker, provisioning, commit or push was performed.
See TEST_RESULTS.md and the M01 completion report for evidence and remaining gates.

## Documentation
Start with docs/00-project/PROJECT_CONTEXT.md and PROJECT_STATUS.md. Architecture and decisions are in docs/01-architecture and docs/02-decisions. M01 implementation and acceptance specifications are in docs/03-milestones/M01-foundation. See AGENTS.md for repository instructions. Codex must update this README to reflect actual implementation and setup.
> Earlier 2026-12-16 status (superseded): HeadBucket was denied before the accepted
> prefix-scoped AC04 amendment. See latest verification at the link above.
## Approved development operation (2026-12-16)

The authoritative contract uses the existing RDS development database rather than
a local PostgreSQL installation. Preserve the existing .env; do not copy the
example over it. It remains ignored and must never be committed. AWS credentials
are optional explicit settings; without them the standard Boto3 provider chain
supports profiles and deployment roles. AWS CLI is not required.

From repository-root PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts\bootstrap_database.py
uv run python scripts/verify_infrastructure.py --aws
uv run python scripts/verify_infrastructure.py --db
```

Only the first command prompts for the administrative password, and only when
runtime configuration is absent. Enter it locally at the hidden prompt, never
in chat, command arguments or logs. Existing runtime role passwords are preserved.
Keep the CA at certificates/global-bundle.pem; verify-full validates both the
certificate chain and the RDS DNS hostname. The CA is ignored by Git. Obtain and
maintain it using the [official RDS certificate guidance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html).
Never downgrade TLS to resolve a connection error.

Before a development session, the owner starts RDS if stopped, waits for Available,
and reviews the narrowly approved current client-IP access. Then run the runtime
check. Do not broaden access to all IPs. At session end, stop application processes,
confirm no work is in progress, and have the owner stop the development instance
when appropriate. RDS automatically restarts after seven days stopped; storage,
provisioned IOPS and backup charges can remain while stopped.
See [RDS stop/start behavior](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html).

A future development reset needs separate owner authorization: stop producers and
workers, agree which database state, versioned S3 data and queue messages are
disposable, take any required backups, perform only the approved cleanup, and
reverify consistency before resuming. No reset or destructive command is included
or executed in M01. Production deployment/network topology remains a later decision.

Mumbai supports Textract endpoints according to
[the AWS endpoint reference](https://docs.aws.amazon.com/general/latest/gr/textract.html);
no Textract job or permission verification was performed. SQS read timeout is 30
seconds for a 20-second long poll, as required by
[AWS long-poll guidance](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/best-practices-setting-up-long-polling.html).


---

## Milestone 01 — Local Python Foundation and Architecture

**Status:** Technical implementation and verification completed  
**Acceptance:** AC01–AC09 passed; AC10 pending Git checkpoint  
**Verification Date:** 2026-12-16  
**Development Strategy:** Local-first, documentation-driven development

### 1. Objective

Establish a secure, reproducible, modular, and testable engineering
foundation for the automated Amazon Textract document extraction pipeline
before implementing document-processing workflows.

### 2. Implemented Components

| Component | Implementation |
|---|---|
| Runtime | Python 3.12 |
| Dependency Management | uv and reproducible lockfile |
| Package Architecture | Modular `src`-based Python package |
| Configuration | Pydantic Settings and environment-based configuration |
| AWS Integration | Boto3 session and service client factories |
| Authentication | Local credentials with AWS SDK provider-chain support |
| Database | Amazon RDS PostgreSQL with Psycopg 3 |
| Database Security | Dedicated least-privilege application role |
| Transport Security | TLS with certificate and hostname verification |
| Logging | Structured JSON logging |
| Diagnostics | Offline and opt-in live infrastructure verification |
| Database Bootstrap | Interactive, secure runtime-role configuration |
| Security Review | Effective database privilege inspection |
| Testing | 111 passing offline automated tests |
| Code Quality | Ruff linting and formatting |
| Documentation | Architecture, contracts, ADRs and milestone evidence |
| Version Control | Git-based milestone checkpoints |

### 3. High-Level Architecture

The following diagram represents the foundation established during M01.
It does not represent an operational document-processing pipeline.

```mermaid
flowchart TB

    DEV["Developer / Project Owner"]

    subgraph LOCAL["Local Development Environment"]
        direction TB

        ENV["Environment Configuration"]
        APP["Python 3.12 Application Foundation"]
        AWS["AWS Integration Layer"]
        DB["PostgreSQL Integration Layer"]
        LOG["Structured JSON Logging"]
        DIAG["Infrastructure Diagnostics"]
        TEST["Automated Tests and Quality Checks"]

        ENV --> APP
        APP --> AWS
        APP --> DB
        APP --> LOG
        DIAG --> AWS
        DIAG --> DB
        TEST -.-> APP
    end

    subgraph CLOUD["AWS Development Environment - ap-south-1"]
        direction TB

        STS["AWS STS"]
        S3["Amazon S3"]
        SQS["Amazon SQS"]
        RDS["Amazon RDS PostgreSQL"]
        SNS["Amazon SNS"]
        TEXTRACT["Amazon Textract"]
        IAM["IAM Policies and Notification Role"]
    end

    DEV --> DIAG
    DEV --> ENV

    AWS -->|"Identity verification"| STS
    AWS -->|"Bucket location and scoped listing"| S3
    AWS -->|"Queue attribute verification"| SQS

    DB -->|"TLS verify-full"| RDS

    IAM -.-> AWS
    AWS -.->|"Client foundation"| TEXTRACT
    SNS -.->|"Configured completion infrastructure"| SQS

    DOCS["Architecture Documentation and ADRs"]
    DOCS -.-> APP

    classDef verified fill:#14532d,stroke:#22c55e,color:#ffffff
    classDef foundation fill:#1e3a5f,stroke:#60a5fa,color:#ffffff
    classDef future fill:#78350f,stroke:#f59e0b,color:#ffffff
    classDef neutral fill:#374151,stroke:#9ca3af,color:#ffffff

    class STS,S3,SQS,RDS,TEST verified
    class APP,ENV,AWS,DB,LOG,DIAG foundation
    class SNS,TEXTRACT future
    class DEV,IAM,DOCS neutral
```

**Diagram legend**

- Green: Components covered by recorded verification.
- Blue: Implemented application foundation.
- Amber: Configured infrastructure or client foundation awaiting
  workflow-level verification.
- Gray: Development, security and architectural supporting components.

### 4. Low-Level Architecture

This diagram describes the internal foundation modules, configuration
boundaries, security controls and diagnostic execution paths.

```mermaid
flowchart TB

    OWNER["Developer / Project Owner"]

    subgraph ENTRY["Script Entry Points"]
        direction LR

        CHECK["check_environment.py"]
        VERIFY["verify_infrastructure.py"]
        BOOT["bootstrap_database.py"]
        REVIEW["review_database_security.py"]
    end

    OWNER --> CHECK
    OWNER --> VERIFY
    OWNER --> BOOT
    OWNER --> REVIEW

    subgraph CONFIG["Configuration Layer"]
        direction TB

        ENV["Local .env - Git Ignored"]
        OS["Process Environment Variables"]
        SETTINGS["core/config.py"]
        VALIDATE["Pydantic Settings Validation"]
        SECRET["SecretStr Protected Fields"]

        ENV --> SETTINGS
        OS --> SETTINGS
        SETTINGS --> VALIDATE
        VALIDATE --> SECRET
    end

    CHECK --> SETTINGS
    VERIFY --> SETTINGS
    BOOT --> SETTINGS
    REVIEW --> SETTINGS

    subgraph CORE["Core Foundation"]
        direction LR

        DIAG["core/diagnostics.py"]
        LOG["core/logging.py"]
        ERROR["Sanitized Diagnostic Results"]
    end

    CHECK --> DIAG
    VERIFY --> DIAG
    DIAG --> ERROR
    DIAG --> LOG

    subgraph AWS_LAYER["AWS Infrastructure Layer"]
        direction TB

        SESSION["infrastructure/aws/session.py"]
        CREDS{"Complete Explicit Credential Pair?"}

        EXPLICIT["Configured Local Credentials"]
        CHAIN["Standard AWS Credential Provider Chain"]

        CLIENT["Boto3 Service Client Factories"]
        TIMEOUT["Bounded Timeouts and Retries"]

        SESSION --> CREDS
        CREDS -->|"Yes"| EXPLICIT
        CREDS -->|"Not configured"| CHAIN

        EXPLICIT --> CLIENT
        CHAIN --> CLIENT
        TIMEOUT --> CLIENT
    end

    SECRET --> SESSION
    DIAG --> SESSION

    subgraph AWS_SERVICES["AWS Service Boundaries"]
        direction LR

        STS["STS"]
        S3["S3"]
        IQ["IngestionQueue"]
        RQ["ResultQueue"]
        TX["Textract"]
    end

    CLIENT -->|"GetCallerIdentity"| STS
    CLIENT -->|"GetBucketLocation"| S3
    CLIENT -->|"ListObjectsV2 - incoming/"| S3
    CLIENT -->|"GetQueueAttributes"| IQ
    CLIENT -->|"GetQueueAttributes"| RQ
    CLIENT -.->|"Client foundation only"| TX

    subgraph PERSISTENCE["Persistence Infrastructure Layer"]
        direction TB

        CONN["infrastructure/persistence/connection.py"]
        DRIVER["Psycopg 3"]
        TLS["TLS - sslmode=verify-full"]
        CA["Trusted RDS CA Bundle"]
        ROLE["Runtime Role - textract_app"]

        CONN --> DRIVER
        DRIVER --> TLS
        CA --> TLS
        TLS --> ROLE
    end

    SECRET --> CONN
    DIAG --> CONN

    subgraph DATABASE["Amazon RDS PostgreSQL"]
        direction TB

        ADMIN["Administrative Role"]
        PG["textract_dev Database"]
        PRIV["Least-Privilege Controls"]
        META["Connectivity and Security Metadata"]

        ADMIN --> PG
        PG --> PRIV
        PG --> META
    end

    ROLE --> PG

    BOOT -->|"Hidden password prompt"| ADMIN
    REVIEW -->|"Authorized privilege inspection"| ADMIN

    REVIEW -->|"Conditional PUBLIC TEMP revocation"| PRIV

    DIAG -->|"SELECT 1 and metadata checks"| META

    subgraph QUALITY["Offline Quality Assurance"]
        direction TB

        PYTEST["Pytest - 111 Passed"]
        MOCK["Synthetic Fixtures and Mocked Services"]
        RUFF["Ruff Lint and Format"]
        LOCK["uv.lock"]

        PYTEST --> MOCK
    end

    MOCK -.-> SETTINGS
    MOCK -.-> SESSION
    MOCK -.-> CONN
    MOCK -.-> DIAG
    MOCK -.-> LOG

    subgraph DOCS["Engineering Documentation"]
        direction LR

        ARCH["Architecture and Contracts"]
        ADR["Architecture Decision Records"]
        ACCEPT["Acceptance Criteria"]
        EVIDENCE["Verification Evidence"]
    end

    ARCH -.-> ADR
    ADR -.-> ACCEPT
    ACCEPT -.-> EVIDENCE
    ERROR -.-> EVIDENCE

    classDef config fill:#312e81,stroke:#818cf8,color:#ffffff
    classDef core fill:#1e3a5f,stroke:#60a5fa,color:#ffffff
    classDef verified fill:#14532d,stroke:#22c55e,color:#ffffff
    classDef security fill:#581c87,stroke:#c084fc,color:#ffffff
    classDef future fill:#78350f,stroke:#f59e0b,color:#ffffff
    classDef neutral fill:#374151,stroke:#9ca3af,color:#ffffff

    class ENV,OS,SETTINGS,VALIDATE,SECRET config
    class CHECK,VERIFY,BOOT,REVIEW,DIAG,LOG,ERROR,SESSION,CLIENT,CONN,DRIVER,TIMEOUT core
    class STS,S3,IQ,RQ,PG,META,PYTEST,RUFF,LOCK verified
    class CREDS,EXPLICIT,CHAIN,TLS,CA,ROLE,ADMIN,PRIV security
    class TX future
    class OWNER,MOCK,ARCH,ADR,ACCEPT,EVIDENCE neutral
```

### 5. Infrastructure Verification

| Verification | Result |
|---|---|
| AWS STS authentication | PASS |
| S3 bucket region verification | PASS |
| Prefix-scoped S3 listing | PASS |
| Ingestion queue attributes | PASS |
| Result queue attributes | PASS |
| RDS TCP connectivity | PASS |
| PostgreSQL runtime authentication | PASS |
| Database connectivity and security checks | 16 PASS |
| Runtime role privilege restrictions | PASS |
| PUBLIC TEMPORARY privilege revocation | Successfully committed |
| TLS encryption | PASS |
| Certificate and hostname verification | PASS |
| RDS force-SSL parameter-group value | Owner verified: `1` |
| Server-side force-SSL SQL diagnostic | UNAVAILABLE |
| Dependency reproducibility | PASS |
| Offline automated tests | 111 PASS |
| Ruff linting | PASS |
| Ruff formatting | PASS |
| Git diff validation | PASS |

> The RDS parameter-group value was verified through the AWS Console.
> This is separate from automated SQL verification. Parameter apply
> status and server rejection of plaintext connections were not
> independently verified. Runtime connections retain `sslmode=verify-full`.

### 6. Security Controls Established

- Environment-based secret management.
- Git exclusion of local credential files.
- Secret-safe configuration representations.
- AWS least-privilege IAM permissions.
- Prefix-scoped S3 access verification.
- Separate administrative and runtime database identities.
- Restricted PostgreSQL runtime privileges.
- Removal of implicit PUBLIC TEMPORARY privileges.
- TLS certificate and hostname verification.
- Interactive hidden password input for administrative operations.
- Sanitized diagnostic errors.
- Synthetic test fixtures without live service dependencies.
- Explicit approval for live infrastructure diagnostics.

### 7. Architecture Decisions

| Decision | Selected Approach |
|---|---|
| Development strategy | Local-first |
| Application architecture | Modular monolith |
| State store | PostgreSQL |
| Database driver | Psycopg 3 |
| Development database | Amazon RDS PostgreSQL |
| Configuration | Environment-driven |
| AWS authentication | SDK credential provider chain with optional local credentials |
| S3 verification | Prefix-scoped listing instead of HeadBucket |
| Containerization | Deferred to M06 |
| Engineering methodology | Documentation-driven development |

### 8. Milestone Boundary

M01 establishes the engineering foundation. The following functionality
is intentionally outside its implementation scope:

- SQS event consumption and ingestion workers.
- ZIP validation and secure archive extraction.
- SHA-256 document hashing.
- PDF validation and duplicate detection.
- Business-state persistence and processing transitions.
- Asynchronous Amazon Textract job execution.
- Textract completion-event processing.
- TXT and JSON output generation.
- Case manifests and exclusion reports.
- Final S3 output publication.
- Persistent temporary-file retention and cleanup.
- Docker containerization and deployment.

These capabilities will be implemented in their designated milestones.

### 9. Acceptance Criteria

| ID | Acceptance Criterion | Status |
|---|---|---|
| AC01 | Architecture, contracts and decisions | PASS |
| AC02 | Reproducible Python environment | PASS |
| AC03 | Validated configuration and secret protection | PASS |
| AC04 | AWS infrastructure diagnostics | PASS |
| AC05 | PostgreSQL connectivity and security | PASS |
| AC06 | Structured logging | PASS |
| AC07 | Automated tests and quality checks | PASS |
| AC08 | Milestone scope compliance | PASS |
| AC09 | Documentation and engineering evidence | PASS |
| AC10 | Owner review and Git checkpoint | PENDING |

### 10. Engineering References

- [Project Status](docs/00-project/PROJECT_STATUS.md)
- [M01 Acceptance Criteria](docs/03-milestones/M01-foundation/ACCEPTANCE_CRITERIA.md)
- [M01 Completion Report](docs/03-milestones/M01-foundation/COMPLETION_REPORT.md)
- [M01 Verification Evidence](docs/03-milestones/M01-foundation/VERIFICATION_2026-12-16.md)
- [ADR-0003 — Database Selection](docs/02-decisions/ADR-0003-database-selection.md)
- [ADR-0006 — Prefix-Scoped Verification](docs/02-decisions/ADR-0006-prefix-scoped-foundation-verification.md)
- [Automated Test Results](docs/06-testing/TEST_RESULTS.md)

---

### AWS Cloud Infrastructure Architecture

The following diagram illustrates the AWS development
infrastructure established during Milestone 01.

![M01 AWS Cloud Infrastructure](docs/assets/diagrams/m01-aws-infrastructure.png)

> Solid connections represent configured infrastructure or
> verified foundation access. Dashed connections represent
> planned processing paths that will be implemented and
> verified in subsequent milestones.