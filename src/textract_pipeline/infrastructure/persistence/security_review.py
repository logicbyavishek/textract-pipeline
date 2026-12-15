"""Focused metadata review and explicitly approved PUBLIC TEMP revocation."""

import argparse
from collections.abc import Sequence
from typing import Any

import psycopg

from textract_pipeline.core.config import load_settings
from textract_pipeline.core.diagnostics import error_category
from textract_pipeline.core.infrastructure_checks import verify_database
from textract_pipeline.infrastructure.persistence.bootstrap import read_password
from textract_pipeline.infrastructure.persistence.connection import (
    create_connection,
    verified_connection_parameters,
)

REVOKE_SQL = "REVOKE TEMPORARY ON DATABASE textract_dev FROM PUBLIC"


def inspect_sources(connection: Any) -> dict[str, bool | int]:
    """Only controlled labels, counts and booleans leave this function."""
    with connection.cursor() as cursor:
        cursor.execute("""
            WITH RECURSIVE memberships(roleid) AS (
                SELECT roleid FROM pg_auth_members
                WHERE member = (SELECT oid FROM pg_roles
                                WHERE rolname = 'textract_app')
                UNION
                SELECT m.roleid FROM pg_auth_members m
                JOIN memberships p ON m.member = p.roleid
            ), acl AS (
                SELECT a.* FROM pg_database d,
                LATERAL aclexplode(
                    coalesce(d.datacl, acldefault('d', d.datdba))) a
                WHERE d.datname = 'textract_dev'
            )
            SELECT
                count(*) FILTER (WHERE grantee=0 AND privilege_type='TEMPORARY'),
                count(*) FILTER (WHERE grantee=0 AND privilege_type='CREATE'),
                count(*) FILTER (WHERE grantee=(SELECT oid FROM pg_roles
                    WHERE rolname='textract_app') AND privilege_type='TEMPORARY'),
                count(*) FILTER (WHERE grantee IN (SELECT roleid FROM memberships)
                    AND privilege_type='TEMPORARY'),
                (SELECT count(*) FROM memberships)
            FROM acl
        """)
        public_temp, public_create, direct_temp, member_temp, members = (
            cursor.fetchone()
        )
        result: dict[str, bool | int] = dict(
            public_temp_grants=public_temp,
            public_create_grants=public_create,
            direct_temp_grants=direct_temp,
            membership_temp_grants=member_temp,
            memberships=members,
        )
        cursor.execute("""
            SELECT datacl IS NULL,
                has_database_privilege('textract_app', oid, 'TEMPORARY'),
                has_database_privilege('textract_app', oid, 'CREATE'),
                datdba=(SELECT oid FROM pg_roles WHERE rolname='textract_app')
            FROM pg_database WHERE datname='textract_dev'
        """)
        default_acl, temporary, create, owner = cursor.fetchone()
        result.update(
            default_acl_fallback=default_acl,
            runtime_temp=temporary,
            runtime_create=create,
            runtime_owner=owner,
        )
        cursor.execute("""
            SELECT current_setting('ssl')='on',
                   current_setting('rds.force_ssl', true) IS NOT NULL,
                   EXISTS(SELECT 1 FROM pg_settings WHERE name='rds.force_ssl')
        """)
        ssl, available, visible = cursor.fetchone()
        result.update(
            ssl_enabled=ssl,
            force_parameter_available=available,
            force_parameter_visible=visible,
        )
    return result


def revoke_public_temp(connection: Any) -> None:
    """Caller supplies a transaction; failed postconditions cause rollback."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user")
        if cursor.fetchone() != ("textract_dev", "textract_admin"):
            raise ValueError("administrative_target_mismatch")
        cursor.execute("SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()")
        if cursor.fetchone() != (True,):
            raise ValueError("administrative_tls_required")
    before = inspect_sources(connection)
    if not before["public_temp_grants"] or not before["runtime_temp"]:
        raise ValueError("public_temp_not_confirmed")
    for name in (
        "public_create_grants",
        "direct_temp_grants",
        "membership_temp_grants",
        "memberships",
        "runtime_create",
        "runtime_owner",
    ):
        if before[name]:
            raise ValueError("unexpected_privilege_source_requires_review")
    with connection.cursor() as cursor:
        cursor.execute(REVOKE_SQL)
    after = inspect_sources(connection)
    if after["public_temp_grants"] or after["runtime_temp"]:
        raise ValueError("privilege_postcondition_failed")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--approve-public-temp-revoke",
        action="store_true",
        help="Owner approval: revoke only PUBLIC TEMPORARY on textract_dev.",
    )
    args = parser.parse_args(argv)
    parameters: dict[str, Any] = {}
    try:
        settings = load_settings()
        if args.approve_public_temp_revoke:
            if settings.database_url is None:
                raise ValueError("runtime_configuration_required")
            runtime = verified_connection_parameters(
                settings.database_url.get_secret_value(),
                settings.configuration_directory,
            )
            # Do not carry over runtime password, service or arbitrary libpq options.
            parameters = {
                key: runtime[key]
                for key in ("host", "port", "dbname", "sslmode", "sslrootcert")
                if key in runtime
            }
            parameters.update(
                user="textract_admin",
                password=read_password("Administrative password (hidden): "),
                connect_timeout=settings.db_connect_timeout_seconds,
                options="-c statement_timeout=5000 -c lock_timeout=5000",
            )
            with psycopg.connect(**parameters) as connection:
                revoke_public_temp(connection)
            parameters.clear()
            print("security.public_temp_revoke: PASS committed")
        with create_connection(settings) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION READ ONLY")
            for name, value in inspect_sources(connection).items():
                print(f"security.{name}: {value}")
        return 0 if verify_database(settings) else 1
    except Exception as error:
        print(f"security.review: FAIL {error_category(error)}")
        return 1
    finally:
        parameters.clear()
