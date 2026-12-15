"""Owner-authorized foundation checks; never print service payloads or identifiers."""

import argparse
from collections.abc import Callable, Sequence
from contextlib import closing
from typing import Any
from urllib.parse import urlsplit

from textract_pipeline.core.config import Settings, load_settings
from textract_pipeline.core.diagnostics import error_category
from textract_pipeline.infrastructure.aws.session import create_client, create_session
from textract_pipeline.infrastructure.persistence.connection import create_connection
from textract_pipeline.infrastructure.persistence.verification import inspect_database


def notification_consistency(settings: Settings, account: str) -> bool:
    topic = (settings.textract_sns_topic_arn or "").split(":", 5)
    role = (settings.textract_notification_role_arn or "").split(":", 5)
    if len(topic) != 6 or len(role) != 6:
        return False
    if topic[3] != settings.aws_region or topic[4] != account or role[4] != account:
        return False
    for queue in (settings.sqs_ingestion_queue_url, settings.sqs_result_queue_url):
        parsed = urlsplit(queue or "")
        if parsed.hostname != f"sqs.{settings.aws_region}.amazonaws.com":
            return False
        parts = parsed.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != account:
            return False
    return True


def verify_aws(settings: Settings, emit: Callable[[str], None] = print) -> bool:
    session = create_session(settings)
    success = True

    def check(name: str, operation: Callable[[], bool]) -> None:
        nonlocal success
        try:
            passed = operation()
        except Exception as error:
            success = False
            emit(f"{name}: FAIL {error_category(error)}")
        else:
            success = success and passed
            emit(f"{name}: {'PASS' if passed else 'FAIL unexpected_configuration'}")

    def identity() -> bool:
        with closing(create_client("sts", settings, session=session)) as client:
            response = client.get_caller_identity()
        arn = response.get("Arn", "").split(":", 5)
        match = (
            len(arn) == 6
            and arn[2] == "iam"
            and arn[5].startswith("user/")
            and arn[5].rsplit("/", 1)[-1] == "textract-pipeline-dev"
        )
        check(
            "aws.notification_configuration",
            lambda: notification_consistency(settings, response.get("Account", "")),
        )
        return match

    check("aws.sts_identity", identity)
    if settings.s3_bucket:

        def s3(method: str, **kwargs: Any) -> Any:
            with closing(create_client("s3", settings, session=session)) as client:
                return getattr(client, method)(Bucket=settings.s3_bucket, **kwargs)

        check(
            "aws.s3.location",
            lambda: (
                (s3("get_bucket_location").get("LocationConstraint") or "us-east-1")
                == settings.aws_region
            ),
        )
        check(
            "aws.s3.incoming_prefix",
            lambda: s3("list_objects_v2", Prefix="incoming/", MaxKeys=1) is not None,
        )
    else:
        success = False
        emit("aws.s3: FAIL missing_configuration")
    for label, url in (
        ("ingestion", settings.sqs_ingestion_queue_url),
        ("result", settings.sqs_result_queue_url),
    ):
        if not url:
            success = False
            emit(f"aws.sqs.{label}: FAIL missing_configuration")
            continue

        def queue_check(url: str = url) -> bool:
            with closing(create_client("sqs", settings, session=session)) as client:
                attributes = client.get_queue_attributes(
                    QueueUrl=url,
                    AttributeNames=["QueueArn", "ReceiveMessageWaitTimeSeconds"],
                )["Attributes"]
            parsed = urlsplit(url)
            account, name = parsed.path.strip("/").split("/")
            return (
                attributes.get("QueueArn")
                == f"arn:aws:sqs:{settings.aws_region}:{account}:{name}"
                and int(attributes.get("ReceiveMessageWaitTimeSeconds", "-1")) == 20
                and settings.sqs_read_timeout_seconds > 20
            )

        check(f"aws.sqs.{label}", queue_check)
    return success


def verify_database(settings: Settings, emit: Callable[[str], None] = print) -> bool:
    with create_connection(settings) as connection:
        evidence = inspect_database(connection)
        # libpq succeeded with explicit verify-full and a readable root certificate.
        evidence["certificate_hostname_verification"] = True
    success = True
    for name, passed in evidence.items():
        if name == "server_force_ssl":
            status = "PASS" if passed == "verified_on" else "BLOCKED"
            emit(f"database.{name}: {status} {passed}")
            success = success and status == "PASS"
        else:
            status = "PASS" if passed else "FAIL privilege_or_identity_mismatch"
            emit(f"database.{name}: {status}")
            success = success and bool(passed)
    emit("database.connection_closed: PASS")
    return success


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only approved development checks"
    )
    parser.add_argument("--aws", action="store_true")
    parser.add_argument("--db", action="store_true")
    args = parser.parse_args(argv)
    try:
        settings = load_settings()
    except Exception:
        print("configuration: FAIL invalid_configuration")
        return 1
    passed = True
    for requested, name, verify in (
        (args.aws, "aws", verify_aws),
        (args.db, "database", verify_database),
    ):
        if requested:
            try:
                passed = verify(settings) and passed
            except Exception as error:
                print(f"{name}: FAIL {error_category(error)}")
                passed = False
    if not args.aws and not args.db:
        print("configuration: PASS offline_only")
    return 0 if passed else 1
