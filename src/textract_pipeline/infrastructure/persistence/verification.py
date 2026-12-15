"""Read-only database identity, TLS and effective privilege evidence."""

from typing import Any


def inspect_database(
    connection: Any, expected_user: str = "textract_app"
) -> dict[str, bool | str]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1, current_database(), current_user")
        one, database, user = cursor.fetchone()
        result: dict[str, bool | str] = {
            "select_one": one == 1,
            "identity": database == "textract_dev" and user == expected_user,
        }
        cursor.execute(
            "SELECT ssl, version FROM pg_stat_ssl WHERE pid = pg_backend_pid()"
        )
        tls = cursor.fetchone()
        result["tls_encrypted"] = bool(tls and tls[0])
        result["tls_modern"] = bool(tls and tls[1] in {"TLSv1.2", "TLSv1.3"})
        cursor.execute("""
            SELECT rolcanlogin, rolsuper, rolcreatedb, rolcreaterole,
                   rolreplication, rolbypassrls
            FROM pg_roles WHERE rolname = current_user
        """)
        flags = cursor.fetchone()
        result["role_flags_minimal"] = bool(flags and flags[0] and not any(flags[1:]))
        cursor.execute("""
            WITH RECURSIVE memberships(roleid) AS (
                SELECT roleid FROM pg_auth_members
                WHERE member = (SELECT oid FROM pg_roles WHERE rolname = current_user)
                UNION
                SELECT m.roleid FROM pg_auth_members m
                JOIN memberships p ON m.member = p.roleid
            ) SELECT count(*) FROM memberships
        """)
        result["no_role_memberships"] = cursor.fetchone()[0] == 0
        cursor.execute("""
            SELECT has_database_privilege(current_database(), 'CONNECT'),
                   has_database_privilege(current_database(), 'CREATE'),
                   has_database_privilege(current_database(), 'TEMPORARY'),
                   datdba = (SELECT oid FROM pg_roles WHERE rolname = current_user)
            FROM pg_database WHERE datname = current_database()
        """)
        connect, create, temporary, owns = cursor.fetchone()
        result.update(
            database_connect=bool(connect),
            no_database_create=not create,
            no_temporary_create=not temporary,
            no_database_ownership=not owns,
        )
        cursor.execute("""
            SELECT count(*) FILTER (WHERE has_schema_privilege(oid, 'CREATE')),
                   count(*) FILTER (WHERE nspowner =
                       (SELECT oid FROM pg_roles WHERE rolname = current_user))
            FROM pg_namespace
        """)
        create_count, own_count = cursor.fetchone()
        result["no_schema_create"] = create_count == 0
        result["no_schema_ownership"] = own_count == 0
        cursor.execute("""
            SELECT count(*) FROM pg_database d,
                LATERAL aclexplode(coalesce(d.datacl, acldefault('d', d.datdba))) a
            WHERE d.datname = current_database() AND a.grantee = 0
                AND a.privilege_type IN ('CREATE', 'TEMPORARY')
        """)
        result["public_database_ddl_absent"] = cursor.fetchone()[0] == 0
        cursor.execute("""
            SELECT count(*) FROM pg_namespace n,
                LATERAL aclexplode(coalesce(n.nspacl, acldefault('n', n.nspowner))) a
            WHERE a.grantee = 0 AND a.privilege_type = 'CREATE'
        """)
        result["public_schema_create_absent"] = cursor.fetchone()[0] == 0
        cursor.execute("SELECT current_setting('rds.force_ssl', true)")
        force_ssl = cursor.fetchone()[0]
        result["server_force_ssl"] = (
            "verified_on"
            if force_ssl in {"1", "on", "true"}
            else "verified_off"
            if force_ssl in {"0", "off", "false"}
            else "unverified_parameter_unavailable"
        )
    return result
