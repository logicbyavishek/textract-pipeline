from unittest.mock import MagicMock, Mock

import pytest

from textract_pipeline.core.config import Settings
from textract_pipeline.infrastructure.persistence.connection import (
    create_connection,
    probe_database,
)


def test_connection_has_bounded_timeouts(tmp_path):
    connect = Mock()
    (tmp_path / "ca.pem").write_text("synthetic-ca", encoding="utf-8")
    settings = Settings(
        database_url=(
            "host=synthetic.ap-south-1.rds.amazonaws.com dbname=textract_dev "
            "user=textract_app password='synthetic password' "
            "sslmode=verify-full sslrootcert=ca.pem"
        ),
        db_connect_timeout_seconds=7,
    )
    assert create_connection(settings, connect=connect) is connect.return_value
    parameters = connect.call_args.kwargs
    assert parameters["connect_timeout"] == 7
    assert parameters["sslrootcert"] == str(tmp_path / "ca.pem")
    assert parameters["sslmode"] == "verify-full"
    assert parameters["password"] == "synthetic password"
    assert "statement_timeout=5000" in parameters["options"]
    assert parameters["autocommit"] is False


@pytest.mark.parametrize(
    "change",
    [
        {"sslmode": "require"},
        {"sslmode": "disable"},
        {"host": "127.0.0.1"},
        {"user": "textract_admin"},
        {"hostaddr": "127.0.0.1"},
        {"sslrootcert": "absent.pem"},
        {"dbname": "postgres"},
        {"service": "hidden-service"},
    ],
)
def test_invalid_tls_or_target_never_connects(tmp_path, change):
    from psycopg.conninfo import make_conninfo

    (tmp_path / "ca.pem").write_text("synthetic-ca", encoding="utf-8")
    parameters = dict(
        host="synthetic.ap-south-1.rds.amazonaws.com",
        dbname="textract_dev",
        user="textract_app",
        sslmode="verify-full",
        sslrootcert="ca.pem",
    )
    parameters.update(change)
    connect = Mock()
    with pytest.raises(ValueError):
        create_connection(
            Settings(database_url=make_conninfo(**parameters)), connect=connect
        )
    connect.assert_not_called()


def test_missing_dsn_does_not_connect():
    connect = Mock()
    with pytest.raises(ValueError):
        create_connection(Settings(), connect=connect)
    connect.assert_not_called()


def test_certificate_path_remains_relative_to_env_when_cwd_changes(
    tmp_path, monkeypatch
):
    from textract_pipeline.core.config import load_settings

    root = tmp_path / "configuration"
    root.mkdir()
    (root / "ca.pem").write_text("synthetic-ca", encoding="utf-8")
    (root / ".env").write_text(
        "DATABASE_URL=host=synthetic.ap-south-1.rds.amazonaws.com "
        "user=textract_app dbname=textract_dev "
        "sslmode=verify-full sslrootcert=ca.pem\n",
        encoding="utf-8",
    )
    settings = load_settings(root / ".env")
    monkeypatch.chdir(tmp_path)
    connect = Mock()
    create_connection(settings, connect=connect)
    assert connect.call_args.kwargs["sslrootcert"] == str(root / "ca.pem")


@pytest.mark.parametrize("failure", [None, "query", "result", "connect"])
def test_probe_closes_resources(failure):
    connection = MagicMock()
    connection.__enter__.return_value = connection
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = (1,) if failure != "result" else (0,)
    factory = Mock(return_value=connection)
    if failure == "query":
        cursor.execute.side_effect = RuntimeError("synthetic query failure")
    if failure == "connect":
        factory.side_effect = RuntimeError("synthetic connect failure")
    if failure:
        with pytest.raises(RuntimeError):
            probe_database(Settings(), connection_factory=factory)
    else:
        probe_database(Settings(), connection_factory=factory)
    if failure != "connect":
        cursor.execute.assert_called_once_with("SELECT 1")
        connection.__exit__.assert_called_once()
        connection.cursor.return_value.__exit__.assert_called_once()
