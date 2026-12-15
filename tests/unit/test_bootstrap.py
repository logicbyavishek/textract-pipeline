from unittest.mock import MagicMock, Mock

import pytest

from textract_pipeline.infrastructure.persistence.bootstrap import (
    ensure_runtime_role,
    read_password,
)


@pytest.mark.parametrize("existing", [True, False])
def test_bootstrap_existing_role_unchanged_and_new_role_minimal(existing):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [
        ("textract_dev", "textract_admin"),
        (True,),
        (1,) if existing else None,
    ]
    connection.pgconn.encrypt_password.return_value = (
        b"SCRAM-SHA-256$synthetic-verifier"
    )
    assert ensure_runtime_role(connection, "synthetic-password") == (not existing)
    calls = cursor.execute.call_args_list
    if existing:
        assert len(calls) == 4
        connection.pgconn.encrypt_password.assert_not_called()
    else:
        statement = calls[-2].args[0].as_string()
        assert "NOSUPERUSER NOCREATEDB NOCREATEROLE" in statement
        assert "NOREPLICATION NOBYPASSRLS NOINHERIT" in statement
        assert "synthetic-password" not in statement
        assert (
            calls[-1].args[0]
            == "GRANT CONNECT ON DATABASE textract_dev TO textract_app"
        )


def test_bootstrap_wrong_target_does_not_mutate():
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = ("wrong", "textract_admin")
    with pytest.raises(ValueError):
        ensure_runtime_role(connection, "synthetic-password")
    cursor.execute.assert_called_once()


def test_no_password_prompt_without_interactive_terminal(monkeypatch):
    prompt = Mock()
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)
    monkeypatch.setattr("getpass.getpass", prompt)
    with pytest.raises(ValueError):
        read_password("password")
    prompt.assert_not_called()


def test_existing_runtime_configuration_never_prompts_or_changes_role(monkeypatch):
    from textract_pipeline.core.config import Settings
    from textract_pipeline.infrastructure.persistence import bootstrap

    settings = Settings(database_url="dbname=synthetic")
    monkeypatch.setattr(bootstrap, "load_settings", lambda: settings)
    monkeypatch.setattr(bootstrap, "verify_database", Mock(return_value=True))
    prompt = Mock(side_effect=AssertionError("No administrative credential needed"))
    monkeypatch.setattr(bootstrap, "read_password", prompt)
    save = Mock()
    monkeypatch.setattr(bootstrap, "set_key", save)
    assert bootstrap.main() == 0
    prompt.assert_not_called()
    save.assert_not_called()


def test_bootstrap_saves_only_runtime_and_preserves_aws_credentials(
    monkeypatch, tmp_path
):
    from textract_pipeline.core.config import Settings, load_settings
    from textract_pipeline.infrastructure.persistence import bootstrap

    environment = tmp_path / ".env"
    environment.write_text(
        "AWS_ACCESS_KEY_ID=synthetic-key\nAWS_SECRET_ACCESS_KEY=synthetic-secret\n"
        "RDS_ENDPOINT=synthetic.ap-south-1.rds.amazonaws.com\nDATABASE_URL=\n",
        encoding="utf-8",
    )
    settings = Settings()
    monkeypatch.setattr(bootstrap, "load_settings", lambda: settings)
    monkeypatch.setattr(
        bootstrap, "verified_connection_parameters", Mock(return_value={})
    )
    monkeypatch.setattr(bootstrap.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(
        bootstrap, "read_password", Mock(return_value="synthetic-admin-password")
    )
    monkeypatch.setattr(
        bootstrap.secrets, "token_urlsafe", lambda _: "synthetic-runtime-password"
    )
    admin = MagicMock()
    monkeypatch.setattr(bootstrap.psycopg, "connect", Mock(return_value=admin))
    monkeypatch.setattr(bootstrap, "ensure_runtime_role", Mock(return_value=True))
    runtime = MagicMock()
    runtime_cursor = (
        runtime.__enter__.return_value.cursor.return_value.__enter__.return_value
    )
    runtime_cursor.fetchone.return_value = (
        "textract_dev",
        "textract_app",
    )
    monkeypatch.setattr(bootstrap, "create_connection", Mock(return_value=runtime))
    monkeypatch.setattr(bootstrap, "verify_database", Mock(return_value=True))
    assert bootstrap.main() == 0
    stored = environment.read_text(encoding="utf-8")
    assert "AWS_ACCESS_KEY_ID=synthetic-key\n" in stored
    assert "AWS_SECRET_ACCESS_KEY=synthetic-secret\n" in stored
    assert "synthetic-admin-password" not in stored
    assert "RDS_ENDPOINT" not in stored
    assert load_settings().database_url is not None
    admin.__exit__.assert_called_once()
    runtime.__exit__.assert_called_once()
