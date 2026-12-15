from unittest.mock import Mock

import pytest
from botocore.exceptions import ClientError, NoCredentialsError, ReadTimeoutError

from textract_pipeline.core.config import Settings
from textract_pipeline.core.diagnostics import main


def run(args, settings=None, **kwargs):
    output = []
    code = main(
        args,
        settings_loader=lambda: settings or Settings(),
        emit=output.append,
        **kwargs,
    )
    return code, "\n".join(output)


def test_default_is_offline():
    session, client, database = Mock(), Mock(), Mock()
    code, output = run(
        [], session_factory=session, client_factory=client, database_probe=database
    )
    assert (code, output) == (0, "configuration: PASS")
    session.assert_not_called()
    client.assert_not_called()
    database.assert_not_called()


@pytest.mark.parametrize("args", [["--aws"], ["--db"], ["--aws", "--db"]])
def test_missing_service_settings(args):
    code, output = run(args)
    assert code == 1
    assert "FAIL missing_" in output


def test_invalid_settings_are_sanitized():
    output = []
    loader = Mock(side_effect=ValueError("synthetic-secret"))
    assert main([], settings_loader=loader, emit=output.append) == 1
    assert output == ["configuration: FAIL invalid_configuration"]


def test_all_requested_checks_and_client_closure():
    settings = Settings(
        aws_region="us-east-1",
        s3_bucket="synthetic-bucket",
        sqs_ingestion_queue_url="https://queue.invalid/ingestion",
        sqs_result_queue_url="https://queue.invalid/result",
        database_url="dbname=synthetic",
    )
    clients = [Mock(), Mock(), Mock(), Mock(), Mock()]
    clients[1].get_bucket_location.return_value = {"LocationConstraint": "us-east-1"}
    factory = Mock(side_effect=clients)
    database = Mock()
    code, output = run(
        ["--aws", "--db"],
        settings,
        session_factory=Mock(),
        client_factory=factory,
        database_probe=database,
    )
    assert code == 0
    assert output.count("PASS") == 7
    assert [call.args[0] for call in factory.call_args_list] == [
        "sts",
        "s3",
        "s3",
        "sqs",
        "sqs",
    ]
    clients[0].get_caller_identity.assert_called_once_with()
    clients[1].get_bucket_location.assert_called_once_with(Bucket="synthetic-bucket")
    clients[2].list_objects_v2.assert_called_once_with(
        Bucket="synthetic-bucket", Prefix="incoming/", MaxKeys=1
    )
    for client, name in zip(clients[3:], ["ingestion", "result"], strict=True):
        client.get_queue_attributes.assert_called_once_with(
            QueueUrl=f"https://queue.invalid/{name}", AttributeNames=["QueueArn"]
        )
    for client in clients:
        client.close.assert_called_once_with()
    database.assert_called_once_with(settings)
    assert "synthetic-bucket" not in output
    assert "queue.invalid" not in output


def test_unconfigured_resources_are_skipped():
    code, output = run(
        ["--aws"],
        Settings(aws_region="us-east-1"),
        session_factory=Mock(),
        client_factory=Mock(),
    )
    assert code == 0
    assert output.count("SKIPPED") == 3


@pytest.mark.parametrize(
    "error,category",
    [
        (NoCredentialsError(), "credentials_unavailable"),
        (ReadTimeoutError(endpoint_url="https://synthetic.invalid"), "timeout"),
        (
            ClientError(
                {"Error": {"Code": "AccessDenied", "Message": "synthetic-secret"}},
                "Probe",
            ),
            "access_denied",
        ),
        (
            ClientError(
                {"Error": {"Code": "ExpiredToken", "Message": "synthetic-secret"}},
                "Probe",
            ),
            "credentials_expired",
        ),
        (RuntimeError("synthetic-secret"), "service_error"),
    ],
)
def test_aws_errors_are_safe_and_client_closed(error, category):
    client = Mock()
    client.get_caller_identity.side_effect = error
    code, output = run(
        ["--aws"],
        Settings(aws_region="us-east-1"),
        session_factory=Mock(),
        client_factory=Mock(return_value=client),
    )
    assert code == 1
    assert f"FAIL {category}" in output
    assert "synthetic-secret" not in output
    client.close.assert_called_once()


def test_session_failure_does_not_prevent_database_check():
    database = Mock()
    code, output = run(
        ["--aws", "--db"],
        Settings(aws_region="us-east-1", database_url="dbname=synthetic"),
        session_factory=Mock(side_effect=RuntimeError("synthetic-secret")),
        database_probe=database,
    )
    assert code == 1
    assert "database: PASS" in output
    assert "synthetic-secret" not in output
    database.assert_called_once()


def test_database_errors_are_sanitized():
    code, output = run(
        ["--db"],
        Settings(database_url="dbname=synthetic"),
        database_probe=Mock(side_effect=RuntimeError("synthetic-secret")),
    )
    assert code == 1
    assert "database: FAIL service_error" in output
    assert "synthetic-secret" not in output


@pytest.mark.parametrize("service", ["s3", "sqs"])
def test_resource_denial_is_failure_and_other_checks_continue(service):
    settings = Settings(
        aws_region="us-east-1",
        s3_bucket="synthetic-bucket",
        sqs_ingestion_queue_url="https://queue.invalid/ingestion",
        database_url="dbname=synthetic",
    )
    clients = {name: Mock() for name in ("sts", "s3", "sqs")}
    method = "get_bucket_location" if service == "s3" else "get_queue_attributes"
    getattr(clients[service], method).side_effect = ClientError(
        {"Error": {"Code": "AccessDenied", "Message": "synthetic-secret"}},
        "Probe",
    )
    code, output = run(
        ["--aws", "--db"],
        settings,
        session_factory=Mock(),
        client_factory=lambda name, *args, **kwargs: clients[name],
        database_probe=Mock(),
    )
    assert code == 1
    assert "FAIL access_denied" in output
    assert "database: PASS" in output
    assert "synthetic-secret" not in output
    clients["sts"].close.assert_called_once()
    assert clients["s3"].close.call_count == 2
    clients["sqs"].close.assert_called_once()


def test_real_sdk_calls_with_stubber():
    import boto3
    from botocore.stub import Stubber

    from textract_pipeline.infrastructure.aws.session import create_client

    settings = Settings(
        aws_region="us-east-1",
        s3_bucket="synthetic-bucket",
        sqs_ingestion_queue_url="https://queue.invalid/ingestion",
    )
    session = boto3.Session(
        aws_access_key_id="synthetic-key",
        aws_secret_access_key="synthetic-secret",
        region_name="us-east-1",
    )
    clients = {
        name: create_client(name, settings, session=session)
        for name in ("sts", "s3", "sqs")
    }
    with (
        Stubber(clients["sts"]) as sts,
        Stubber(clients["s3"]) as s3,
        Stubber(clients["sqs"]) as sqs,
    ):
        sts.add_response("get_caller_identity", {}, {})
        s3.add_response(
            "get_bucket_location",
            {"LocationConstraint": "us-east-1"},
            {"Bucket": "synthetic-bucket"},
        )
        s3.add_response(
            "list_objects_v2",
            {"IsTruncated": False, "Name": "synthetic-bucket", "Prefix": "incoming/"},
            {"Bucket": "synthetic-bucket", "Prefix": "incoming/", "MaxKeys": 1},
        )
        sqs.add_response(
            "get_queue_attributes",
            {"Attributes": {}},
            {
                "QueueUrl": "https://queue.invalid/ingestion",
                "AttributeNames": ["QueueArn"],
            },
        )
        code, output = run(
            ["--aws"],
            settings,
            session_factory=lambda _: session,
            client_factory=lambda name, *args, **kwargs: clients[name],
        )
        assert code == 0
        assert output.count("PASS") == 5
        for stubber in (sts, s3, sqs):
            stubber.assert_no_pending_responses()
