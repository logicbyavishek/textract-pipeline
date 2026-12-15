from unittest.mock import MagicMock, Mock

import pytest

from textract_pipeline.core.config import Settings
from textract_pipeline.core.infrastructure_checks import (
    notification_consistency,
    verify_aws,
    verify_database,
)
from textract_pipeline.infrastructure.persistence.verification import inspect_database


def configured():
    return Settings(
        aws_region="ap-south-1",
        s3_bucket="synthetic-bucket",
        sqs_ingestion_queue_url="https://sqs.ap-south-1.amazonaws.com/000000000000/IngestionQueue",
        sqs_result_queue_url="https://sqs.ap-south-1.amazonaws.com/000000000000/ResultQueue",
        textract_sns_topic_arn="arn:aws:sns:ap-south-1:000000000000:AmazonTextractCompletion",
        textract_notification_role_arn="arn:aws:iam::000000000000:role/synthetic",
    )


def test_notification_account_and_region_consistency():
    settings = configured()
    assert notification_consistency(settings, "000000000000")
    assert not notification_consistency(settings, "111111111111")
    assert not notification_consistency(
        settings.model_copy(update={"aws_region": "us-east-1"}), "000000000000"
    )


@pytest.mark.parametrize("identity_kind", ["user", "role"])
def test_live_verifier_is_nonmutating_and_sanitized(monkeypatch, identity_kind):
    settings = configured()
    clients = {name: Mock() for name in ("sts", "s3", "sqs")}
    clients["sts"].get_caller_identity.return_value = {
        "Arn": f"arn:aws:iam::000000000000:{identity_kind}/textract-pipeline-dev",
        "Account": "000000000000",
    }
    clients["s3"].get_bucket_location.return_value = {
        "LocationConstraint": "ap-south-1"
    }
    clients["s3"].list_objects_v2.return_value = {
        "Contents": [{"Key": "confidential-name"}]
    }
    clients["sqs"].get_queue_attributes.side_effect = [
        {
            "Attributes": {
                "QueueArn": f"arn:aws:sqs:ap-south-1:000000000000:{name}",
                "ReceiveMessageWaitTimeSeconds": "20",
            }
        }
        for name in ("IngestionQueue", "ResultQueue")
    ]
    monkeypatch.setattr(
        "textract_pipeline.core.infrastructure_checks.create_session", Mock()
    )
    monkeypatch.setattr(
        "textract_pipeline.core.infrastructure_checks.create_client",
        lambda name, *a, **k: clients[name],
    )
    output = []
    assert verify_aws(settings, output.append) == (identity_kind == "user")
    clients["s3"].list_objects_v2.assert_called_once_with(
        Bucket="synthetic-bucket", Prefix="incoming/", MaxKeys=1
    )
    allowed = {
        "get_caller_identity",
        "get_bucket_location",
        "list_objects_v2",
        "get_queue_attributes",
        "close",
    }
    for client in clients.values():
        assert all(call[0] in allowed for call in client.mock_calls)
    assert not any(
        secret in "\n".join(output)
        for secret in ("000000000000", "synthetic-secret", "confidential-name")
    )


@pytest.mark.parametrize("temporary,force_ssl", [(False, "1"), (True, None)])
def test_database_evidence_identifies_public_temp_and_missing_parameter(
    temporary, force_ssl
):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = [
        (1, "textract_dev", "textract_app"),
        (True, "TLSv1.3"),
        (True, False, False, False, False, False),
        (0,),
        (True, False, temporary, False),
        (0, 0),
        (int(temporary),),
        (0,),
        (force_ssl,),
    ]
    evidence = inspect_database(connection)
    assert evidence["no_temporary_create"] == (not temporary)
    assert evidence["public_database_ddl_absent"] == (not temporary)
    assert evidence["server_force_ssl"] == (
        "verified_on" if force_ssl else "unverified_parameter_unavailable"
    )
    assert all(
        call.args[0].lstrip().startswith(("SELECT", "WITH RECURSIVE"))
        for call in cursor.execute.call_args_list
    )


def test_database_verifier_closes_and_reports_unverified(monkeypatch):
    connection = MagicMock()
    monkeypatch.setattr(
        "textract_pipeline.core.infrastructure_checks.create_connection",
        Mock(return_value=connection),
    )
    monkeypatch.setattr(
        "textract_pipeline.core.infrastructure_checks.inspect_database",
        Mock(
            return_value={
                "identity": True,
                "no_schema_create": False,
                "server_force_ssl": "unverified_parameter_unavailable",
            }
        ),
    )
    output = []
    assert not verify_database(Settings(), output.append)
    connection.__exit__.assert_called_once()
    assert any("BLOCKED" in line for line in output)
