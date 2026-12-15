"""Explicit factories using the SDK credential provider chain."""

from typing import Any

import boto3
from botocore.config import Config

from textract_pipeline.core.config import Settings


def create_session(settings: Settings) -> boto3.Session:
    if not settings.aws_region:
        raise ValueError("AWS region is required")
    session_kwargs: dict[str, Any] = {
        "region_name": settings.aws_region,
        "profile_name": settings.aws_profile,
    }
    if (
        settings.aws_access_key_id is not None
        and settings.aws_secret_access_key is not None
    ):
        session_kwargs.update(
            aws_access_key_id=settings.aws_access_key_id.get_secret_value(),
            aws_secret_access_key=settings.aws_secret_access_key.get_secret_value(),
        )
        if settings.aws_session_token is not None:
            session_kwargs["aws_session_token"] = (
                settings.aws_session_token.get_secret_value()
            )
    return boto3.Session(**session_kwargs)


def create_client(
    service_name: str, settings: Settings, *, session: Any | None = None
) -> Any:
    if not settings.aws_region:
        raise ValueError("AWS region is required")
    if session is None:
        session = create_session(settings)
    return session.client(
        service_name,
        region_name=settings.aws_region,
        config=Config(
            connect_timeout=settings.aws_connect_timeout_seconds,
            read_timeout=(
                settings.sqs_read_timeout_seconds
                if service_name == "sqs"
                else settings.aws_read_timeout_seconds
            ),
            retries={"mode": "standard", "total_max_attempts": 3},
        ),
    )
