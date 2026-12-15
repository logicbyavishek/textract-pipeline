"""Opt-in read-only diagnostics with controlled, secret-safe output."""

import argparse
from collections.abc import Callable, Sequence
from contextlib import closing
from typing import Any

import psycopg
from botocore.exceptions import (
    ClientError,
    ConnectTimeoutError,
    EndpointConnectionError,
    NoCredentialsError,
    PartialCredentialsError,
    ReadTimeoutError,
)

from textract_pipeline.core.config import Settings, load_settings
from textract_pipeline.infrastructure.aws.session import create_client, create_session
from textract_pipeline.infrastructure.persistence.connection import probe_database


def error_category(error: Exception) -> str:
    if isinstance(error, psycopg.Error):
        if error.sqlstate == "28P01":
            return "database_authentication_failed"
        if error.sqlstate == "42501":
            return "database_permission_denied"
        if error.sqlstate == "57014":
            return "database_statement_timeout"
        return "database_connection_or_query_failed"
    if isinstance(error, ValueError):
        return "invalid_configuration"
    if isinstance(error, EndpointConnectionError):
        return "endpoint_unreachable"
    if isinstance(error, (NoCredentialsError, PartialCredentialsError)):
        return "credentials_unavailable"
    if isinstance(error, (ConnectTimeoutError, ReadTimeoutError, TimeoutError)):
        return "timeout"
    if isinstance(error, ClientError):
        code = error.response.get("Error", {}).get("Code")
        if code in {"AccessDenied", "AccessDeniedException", "403"}:
            return "access_denied"
        if code in {"ExpiredToken", "ExpiredTokenException"}:
            return "credentials_expired"
    return "service_error"


def main(
    argv: Sequence[str] | None = None,
    *,
    settings_loader: Callable[[], Settings] = load_settings,
    session_factory: Callable[..., Any] = create_session,
    client_factory: Callable[..., Any] = create_client,
    database_probe: Callable[..., None] = probe_database,
    emit: Callable[[str], None] = print,
) -> int:
    parser = argparse.ArgumentParser(
        description="Validate local settings; opt into probes"
    )
    parser.add_argument("--aws", action="store_true", help="Probe approved AWS targets")
    parser.add_argument("--db", action="store_true", help="Probe approved database")
    args = parser.parse_args(argv)
    try:
        settings = settings_loader()
    except Exception:
        emit("configuration: FAIL invalid_configuration")
        return 1
    emit("configuration: PASS")
    failed = False

    def check(name: str, operation: Callable[[], Any]) -> None:
        nonlocal failed
        try:
            operation()
        except Exception as error:
            failed = True
            emit(f"{name}: FAIL {error_category(error)}")
        else:
            emit(f"{name}: PASS")

    if args.aws:
        if not settings.aws_region:
            failed = True
            emit("aws: FAIL missing_region")
        else:
            try:
                session = session_factory(settings)
            except Exception as error:
                failed = True
                emit(f"aws: FAIL {error_category(error)}")
            else:

                def call(service: str, method: str, **kwargs: Any) -> Any:
                    with closing(
                        client_factory(service, settings, session=session)
                    ) as client:
                        return getattr(client, method)(**kwargs)

                check("aws.sts", lambda: call("sts", "get_caller_identity"))
                if settings.s3_bucket:
                    check(
                        "aws.s3.location",
                        lambda: (
                            (
                                call(
                                    "s3",
                                    "get_bucket_location",
                                    Bucket=settings.s3_bucket,
                                ).get("LocationConstraint")
                                or "us-east-1"
                            )
                            == settings.aws_region
                        ),
                    )
                    check(
                        "aws.s3.incoming_prefix",
                        lambda: call(
                            "s3",
                            "list_objects_v2",
                            Bucket=settings.s3_bucket,
                            Prefix="incoming/",
                            MaxKeys=1,
                        ),
                    )
                else:
                    emit("aws.s3: SKIPPED not_configured")
                for name, url in (
                    ("ingestion", settings.sqs_ingestion_queue_url),
                    ("result", settings.sqs_result_queue_url),
                ):
                    if url:
                        check(
                            f"aws.sqs.{name}",
                            lambda url=url: call(
                                "sqs",
                                "get_queue_attributes",
                                QueueUrl=url,
                                AttributeNames=["QueueArn"],
                            ),
                        )
                    else:
                        emit(f"aws.sqs.{name}: SKIPPED not_configured")
    if args.db:
        if settings.database_url is None:
            failed = True
            emit("database: FAIL missing_configuration")
        else:
            check("database", lambda: database_probe(settings))
    return int(failed)
