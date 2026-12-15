"""Local connection factory and bounded, read-only probe."""

from collections.abc import Callable
from ipaddress import ip_address
from pathlib import Path
from typing import Any

import psycopg
from psycopg.conninfo import conninfo_to_dict

from textract_pipeline.core.config import Settings


def verified_connection_parameters(
    dsn: str, configuration_directory: Path, *, expected_user: str = "textract_app"
) -> dict[str, str]:
    """Parse in memory; never return these parameters to logs or reports."""
    try:
        parameters = conninfo_to_dict(dsn)
    except Exception:
        raise ValueError("invalid_database_configuration") from None
    host = parameters.get("host", "")
    try:
        ip_address(host)
        is_ip = True
    except ValueError:
        is_ip = False
    if (
        not host
        or is_ip
        or "," in host
        or "/" in host
        or not host.endswith(".rds.amazonaws.com")
        or "hostaddr" in parameters
        or "service" in parameters
        or parameters.get("sslmode") != "verify-full"
        or parameters.get("user") != expected_user
        or parameters.get("dbname") != "textract_dev"
    ):
        raise ValueError("database_target_or_tls_configuration_invalid")
    certificate = parameters.get("sslrootcert")
    if not certificate:
        raise ValueError("database_ca_certificate_required")
    path = Path(certificate).expanduser()
    if not path.is_absolute():
        path = configuration_directory / path
    path = path.resolve()
    if not path.is_file():
        raise ValueError("database_ca_certificate_missing")
    parameters["sslrootcert"] = str(path)
    return parameters


def create_connection(
    settings: Settings, *, connect: Callable[..., Any] | None = None
) -> Any:
    if settings.database_url is None:
        raise ValueError("Database configuration is required")
    if connect is None:
        connect = psycopg.connect
    parameters = verified_connection_parameters(
        settings.database_url.get_secret_value(), settings.configuration_directory
    )
    parameters.update(
        connect_timeout=settings.db_connect_timeout_seconds,
        options="-c statement_timeout=5000 -c lock_timeout=5000",
        autocommit=False,
    )
    return connect(**parameters)


def probe_database(
    settings: Settings, *, connection_factory: Callable[..., Any] = create_connection
) -> None:
    with connection_factory(settings) as connection, connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        if cursor.fetchone() != (1,):
            raise RuntimeError("Unexpected database probe result")
