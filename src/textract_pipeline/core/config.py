"""Settings are loaded only when requested; never print validation inputs."""

import re
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from psycopg.conninfo import conninfo_to_dict
from pydantic import (
    PositiveInt,
    PrivateAttr,
    SecretStr,
    field_validator,
    model_validator,
)
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    _configuration_directory: Path = PrivateAttr(default_factory=Path.cwd)
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_env: Literal["local", "dev", "test", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    aws_region: str | None = None
    aws_profile: str | None = None
    aws_access_key_id: SecretStr | None = None
    aws_secret_access_key: SecretStr | None = None
    aws_session_token: SecretStr | None = None
    textract_sns_topic_arn: str | None = None
    textract_notification_role_arn: str | None = None
    s3_bucket: str | None = None
    sqs_ingestion_queue_url: str | None = None
    sqs_result_queue_url: str | None = None
    database_url: SecretStr | None = None
    pdf_max_pages: PositiveInt = 50
    retention_seconds: PositiveInt = 3600
    aws_connect_timeout_seconds: PositiveInt = 5
    aws_read_timeout_seconds: PositiveInt = 10
    sqs_read_timeout_seconds: PositiveInt = 30
    db_connect_timeout_seconds: PositiveInt = 5

    @property
    def configuration_directory(self) -> Path:
        return self._configuration_directory

    @field_validator("database_url", mode="before")
    @classmethod
    def blank_database_is_unconfigured(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("sqs_read_timeout_seconds")
    @classmethod
    def sqs_timeout_exceeds_long_poll(cls, value: int) -> int:
        if value <= 20:
            raise ValueError("SQS read timeout must exceed the 20-second long poll")
        return value

    @field_validator("textract_sns_topic_arn", "textract_notification_role_arn")
    @classmethod
    def valid_notification_arn(cls, value: str | None, info) -> str | None:
        if value is None:
            return None
        pattern = (
            r"arn:aws:sns:[a-z0-9-]+:[0-9]{12}:AmazonTextract[A-Za-z0-9_-]*"
            if info.field_name == "textract_sns_topic_arn"
            else r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]+"
        )
        if not re.fullmatch(pattern, value):
            raise ValueError("invalid notification ARN")
        return value

    @model_validator(mode="after")
    def complete_credentials(self) -> "Settings":
        key = self.aws_access_key_id is not None
        secret = self.aws_secret_access_key is not None
        if key != secret or (self.aws_session_token is not None and not key):
            raise ValueError(
                "explicit AWS credentials must include a complete key pair"
            )
        return self

    @field_validator("aws_region", "aws_profile", "s3_bucket")
    @classmethod
    def nonempty_identifier(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError("configured identifier must not be empty")
        return value

    @field_validator("sqs_ingestion_queue_url", "sqs_result_queue_url")
    @classmethod
    def https_queue(cls, value: str | None) -> str | None:
        if value is None:
            return None
        try:
            parsed = urlsplit(value)
            valid = (
                parsed.scheme == "https"
                and parsed.hostname
                and not parsed.username
                and not parsed.password
                and not parsed.query
                and not parsed.fragment
                and not any(char.isspace() for char in value)
            )
            _ = parsed.port
        except ValueError:
            valid = False
        if not valid:
            raise ValueError("queue URL must be a valid HTTPS URL")
        return value

    @field_validator("database_url")
    @classmethod
    def postgres_dsn(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None:
            try:
                raw = value.get_secret_value()
                if not raw.strip() or not conninfo_to_dict(raw):
                    raise ValueError
            except Exception:
                raise ValueError(
                    "invalid PostgreSQL connection configuration"
                ) from None
        return value

    @field_validator("aws_access_key_id", "aws_secret_access_key", "aws_session_token")
    @classmethod
    def nonempty_secret(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None and not value.get_secret_value().strip():
            raise ValueError("configured AWS credential must not be empty")
        return value


def load_settings(env_file: str | Path | None = ".env") -> Settings:
    """Environment variables override the optional local dotenv file."""
    settings = Settings(_env_file=env_file)
    if env_file is not None:
        settings._configuration_directory = Path(env_file).resolve().parent
    return settings
