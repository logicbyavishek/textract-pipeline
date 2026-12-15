from unittest.mock import MagicMock, Mock

import pytest

from textract_pipeline.infrastructure.persistence import security_review as review


def evidence(**overrides):
    values = dict(
        public_create_grants=0,
        direct_temp_grants=0,
        membership_temp_grants=0,
        memberships=0,
        runtime_create=False,
        runtime_owner=False,
        public_temp_grants=1,
        runtime_temp=True,
    )
    values.update(overrides)
    return values


def test_revoke_only_approved_statement(monkeypatch):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [("textract_dev", "textract_admin"), (True,)]
    monkeypatch.setattr(
        review,
        "inspect_sources",
        Mock(
            side_effect=[evidence(), evidence(public_temp_grants=0, runtime_temp=False)]
        ),
    )
    review.revoke_public_temp(connection)
    assert cursor.execute.call_args_list[-1].args == (review.REVOKE_SQL,)
    assert len(cursor.execute.call_args_list) == 3


@pytest.mark.parametrize(
    "source",
    [
        "public_create_grants",
        "direct_temp_grants",
        "membership_temp_grants",
        "memberships",
        "runtime_create",
        "runtime_owner",
    ],
)
def test_unexpected_sources_never_revoke(monkeypatch, source):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [("textract_dev", "textract_admin"), (True,)]
    monkeypatch.setattr(
        review, "inspect_sources", Mock(return_value=evidence(**{source: 1}))
    )
    with pytest.raises(ValueError):
        review.revoke_public_temp(connection)
    assert all(
        call.args != (review.REVOKE_SQL,) for call in cursor.execute.call_args_list
    )


def test_failed_postcondition_raises_for_transaction_rollback(monkeypatch):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [("textract_dev", "textract_admin"), (True,)]
    monkeypatch.setattr(review, "inspect_sources", Mock(return_value=evidence()))
    with pytest.raises(ValueError, match="postcondition"):
        review.revoke_public_temp(connection)


def test_unconfirmed_public_temp_never_revokes(monkeypatch):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [("textract_dev", "textract_admin"), (True,)]
    monkeypatch.setattr(
        review,
        "inspect_sources",
        Mock(return_value=evidence(public_temp_grants=0, runtime_temp=False)),
    )
    with pytest.raises(ValueError, match="public_temp_not_confirmed"):
        review.revoke_public_temp(connection)
    assert all(
        call.args != (review.REVOKE_SQL,) for call in cursor.execute.call_args_list
    )


def test_default_review_never_uses_admin(monkeypatch):
    from textract_pipeline.core.config import Settings

    monkeypatch.setattr(review, "load_settings", lambda: Settings())
    connection = MagicMock()
    monkeypatch.setattr(review, "create_connection", Mock(return_value=connection))
    monkeypatch.setattr(review, "inspect_sources", Mock(return_value={}))
    monkeypatch.setattr(review, "verify_database", Mock(return_value=True))
    prompt = Mock(side_effect=AssertionError("Unexpected password prompt"))
    monkeypatch.setattr(review, "read_password", prompt)
    assert review.main([]) == 0
    prompt.assert_not_called()


def test_source_metadata_is_readonly_and_sanitized():
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [
        (1, 0, 0, 0, 0),
        (False, True, False, False),
        (True, False, False),
    ]
    result = review.inspect_sources(connection)
    assert result["public_temp_grants"] == 1
    assert result["direct_temp_grants"] == 0
    assert result["force_parameter_available"] is False
    assert all(isinstance(value, (bool, int)) for value in result.values())
    assert all(
        call.args[0].lstrip().startswith(("SELECT", "WITH RECURSIVE"))
        for call in cursor.execute.call_args_list
    )
