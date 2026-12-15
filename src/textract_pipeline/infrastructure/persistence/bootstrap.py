"""Explicit owner-run development bootstrap; never used by application imports."""

import getpass
import secrets
import sys
import warnings

import psycopg
from dotenv import set_key, unset_key
from psycopg import sql
from psycopg.conninfo import make_conninfo
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from textract_pipeline.core.config import load_settings
from textract_pipeline.core.diagnostics import error_category
from textract_pipeline.core.infrastructure_checks import verify_database
from textract_pipeline.infrastructure.persistence.connection import (
    create_connection,
    verified_connection_parameters,
)


class BootstrapLocation(BaseSettings):
    """Temporary owner-provided endpoint, never an alternate runtime DSN."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8-sig", extra="ignore"
    )
    rds_endpoint: str | None = None


def read_password(prompt: str) -> str:
    if not sys.stdin.isatty():
        raise ValueError("interactive_terminal_required")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        password = getpass.getpass(prompt)
    if not password:
        raise ValueError("password_required")
    return password


def ensure_runtime_role(connection, new_password: str) -> bool:
    """Returns True only for a newly created role; existing grants stay untouched."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user")
        if cursor.fetchone() != ("textract_dev", "textract_admin"):
            raise ValueError("bootstrap_target_mismatch")
        cursor.execute("SELECT ssl FROM pg_stat_ssl WHERE pid = pg_backend_pid()")
        if cursor.fetchone() != (True,):
            raise ValueError("bootstrap_tls_required")
        # Transaction-scoped lock makes concurrent reruns deterministic.
        cursor.execute("SELECT pg_advisory_xact_lock(17801, 1)")
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", ("textract_app",))
        if cursor.fetchone() is not None:
            return False
        verifier = connection.pgconn.encrypt_password(
            new_password.encode(), b"textract_app", b"scram-sha-256"
        ).decode()
        cursor.execute(
            sql.SQL(
                "CREATE ROLE textract_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
                "NOREPLICATION NOBYPASSRLS NOINHERIT PASSWORD {}"
            ).format(sql.Literal(verifier))
        )
        cursor.execute("GRANT CONNECT ON DATABASE textract_dev TO textract_app")
    return True


def main() -> int:
    admin_password = None
    app_password = None
    try:
        settings = load_settings()
        if settings.database_url is not None:
            # Preserve any existing runtime URL; never rotate an existing credential.
            return 0 if verify_database(settings) else 1
        if not sys.stdin.isatty():
            print("bootstrap: BLOCKED owner_interactive_terminal_required")
            return 2
        host = BootstrapLocation().rds_endpoint
        if not host:
            print("bootstrap: BLOCKED missing_rds_endpoint")
            return 2
        portable = dict(
            host=host,
            dbname="textract_dev",
            user="textract_admin",
            sslmode="verify-full",
            sslrootcert="certificates/global-bundle.pem",
        )
        parameters = verified_connection_parameters(
            make_conninfo(**portable),
            settings.configuration_directory,
            expected_user="textract_admin",
        )
        admin_password = read_password("Administrative database password (hidden): ")
        app_password = secrets.token_urlsafe(48)
        with psycopg.connect(
            **parameters,
            password=admin_password,
            connect_timeout=settings.db_connect_timeout_seconds,
            options="-c statement_timeout=5000 -c lock_timeout=5000",
        ) as connection:
            created = ensure_runtime_role(connection, app_password)
        admin_password = None
        if not created:
            print("bootstrap.role: PASS existing_role_preserved")
            app_password = read_password(
                "Existing runtime database password (hidden): "
            )
        else:
            print("bootstrap.role: PASS created_minimal_login")
        portable.update(user="textract_app", password=app_password)
        runtime_dsn = make_conninfo(**portable)
        runtime = settings.model_copy(update={"database_url": SecretStr(runtime_dsn)})
        # Verify login before saving; privilege issues are reported separately below.
        with create_connection(runtime) as connection, connection.cursor() as cursor:
            cursor.execute("SELECT current_database(), current_user")
            if cursor.fetchone() != ("textract_dev", "textract_app"):
                raise ValueError("runtime_identity_mismatch")
        environment_file = settings.configuration_directory / ".env"
        saved, _, _ = set_key(environment_file, "DATABASE_URL", runtime_dsn)
        if not saved:
            raise ValueError("runtime_configuration_write_failed")
        unset_key(environment_file, "RDS_ENDPOINT")
        print("bootstrap.configuration: PASS runtime_only_saved")
        return 0 if verify_database(runtime) else 1
    except Exception as error:
        print(f"bootstrap: FAIL {error_category(error)}")
        return 1
    finally:
        admin_password = None
        app_password = None


if __name__ == "__main__":
    raise SystemExit(main())
