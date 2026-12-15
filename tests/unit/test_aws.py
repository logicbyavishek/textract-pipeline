from unittest.mock import Mock

import pytest

from textract_pipeline.core.config import Settings
from textract_pipeline.infrastructure.aws.session import create_client, create_session


@pytest.mark.parametrize("profile", [None, "synthetic-profile"])
def test_session_forwards_region_and_profile(monkeypatch, profile):
    factory = Mock()
    monkeypatch.setattr(
        "textract_pipeline.infrastructure.aws.session.boto3.Session", factory
    )
    settings = Settings(aws_region="us-east-1", aws_profile=profile)
    assert create_session(settings) is factory.return_value
    factory.assert_called_once_with(region_name="us-east-1", profile_name=profile)


def test_client_configuration():
    session = Mock()
    settings = Settings(aws_region="us-east-1")
    assert create_client("s3", settings, session=session) is session.client.return_value
    args, kwargs = session.client.call_args
    assert args == ("s3",)
    assert kwargs["region_name"] == "us-east-1"
    config = kwargs["config"]
    assert (config.connect_timeout, config.read_timeout) == (5, 10)
    assert config.retries == {"mode": "standard", "total_max_attempts": 3}


def test_client_creates_session_explicitly(monkeypatch):
    factory = Mock()
    monkeypatch.setattr(
        "textract_pipeline.infrastructure.aws.session.create_session", factory
    )
    settings = Settings(aws_region="us-east-1")
    create_client("sts", settings)
    factory.assert_called_once_with(settings)


def test_missing_region():
    with pytest.raises(ValueError, match="region"):
        create_session(Settings())
    with pytest.raises(ValueError, match="region"):
        create_client("sts", Settings(), session=Mock())


@pytest.mark.parametrize("service,timeout", [("sqs", 30), ("s3", 10), ("sts", 10)])
def test_service_specific_read_timeout(service, timeout):
    session = Mock()
    create_client(service, Settings(aws_region="ap-south-1"), session=session)
    assert session.client.call_args.kwargs["config"].read_timeout == timeout


@pytest.mark.parametrize("token", [None, "synthetic-token"])
def test_explicit_credentials_and_optional_token(monkeypatch, token):
    factory = Mock()
    monkeypatch.setattr(
        "textract_pipeline.infrastructure.aws.session.boto3.Session", factory
    )
    settings = Settings(
        aws_region="ap-south-1",
        aws_access_key_id="synthetic-key",
        aws_secret_access_key="synthetic-secret",
        aws_session_token=token,
    )
    create_session(settings)
    kwargs = factory.call_args.kwargs
    assert kwargs["aws_access_key_id"] == "synthetic-key"
    assert kwargs["aws_secret_access_key"] == "synthetic-secret"
    assert kwargs.get("aws_session_token") == token
    assert ("aws_session_token" in kwargs) == (token is not None)
