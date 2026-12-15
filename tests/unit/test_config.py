import pytest
from pydantic import ValidationError

from textract_pipeline.core.config import Settings, load_settings


def test_defaults():
    settings = load_settings()
    assert (settings.app_env, settings.log_level) == ("local", "INFO")
    assert (settings.pdf_max_pages, settings.retention_seconds) == (50, 3600)
    assert settings.aws_region is None
    assert settings.database_url is None
    assert settings.aws_connect_timeout_seconds == 5
    assert settings.aws_read_timeout_seconds == 10
    assert settings.db_connect_timeout_seconds == 5


def test_environment_overrides_dotenv(monkeypatch, tmp_path):
    dotenv = tmp_path / ".env"
    dotenv.write_text("PDF_MAX_PAGES=20\nLOG_LEVEL=DEBUG\n", encoding="utf-8")
    monkeypatch.setenv("PDF_MAX_PAGES", "51")
    settings = load_settings(dotenv)
    assert settings.pdf_max_pages == 51
    assert settings.log_level == "DEBUG"
    assert load_settings(None).log_level == "INFO"


@pytest.mark.parametrize(
    "field",
    [
        "pdf_max_pages",
        "retention_seconds",
        "aws_connect_timeout_seconds",
        "aws_read_timeout_seconds",
        "db_connect_timeout_seconds",
    ],
)
@pytest.mark.parametrize("value", [0, -1, "invalid"])
def test_positive_limits(field, value):
    with pytest.raises(ValidationError):
        Settings(**{field: value})


@pytest.mark.parametrize(
    "values",
    [
        {"app_env": "unknown"},
        {"log_level": "TRACE"},
        {"aws_region": " "},
        {"aws_profile": ""},
        {"s3_bucket": " "},
        {"sqs_ingestion_queue_url": "http://queue.invalid/q"},
        {"sqs_result_queue_url": "https://"},
        {"sqs_result_queue_url": "https://user:password@queue.invalid/q"},
        {"sqs_result_queue_url": "https://queue.invalid:bad/q"},
        {"sqs_result_queue_url": ""},
        {"database_url": "https://database.invalid"},
    ],
)
def test_invalid_configuration(values):
    with pytest.raises(ValidationError):
        Settings(**values)


@pytest.mark.parametrize(
    "dsn",
    [
        "postgresql://synthetic:synthetic-password@localhost/example",
        "host=localhost dbname=example password=synthetic-password",
    ],
)
def test_dsn_is_secret(dsn):
    settings = Settings(database_url=dsn)
    assert "synthetic-password" not in repr(settings)
    assert "synthetic-password" not in settings.model_dump_json()


def test_validation_text_hides_input():
    with pytest.raises(ValidationError) as caught:
        Settings(database_url="synthetic-sensitive-invalid-input")
    assert "synthetic-sensitive-invalid-input" not in str(caught.value)


def test_blank_database_matches_canonical_template():
    assert Settings(database_url="").database_url is None


@pytest.mark.parametrize("value", [0, 10, 20])
def test_sqs_read_timeout_must_exceed_twenty(value):
    with pytest.raises(ValidationError):
        Settings(sqs_read_timeout_seconds=value)


def test_dotenv_credentials_token_and_environment_precedence(monkeypatch, tmp_path):
    dotenv = tmp_path / ".env"
    dotenv.write_text(
        "AWS_ACCESS_KEY_ID=synthetic-key\nAWS_SECRET_ACCESS_KEY=synthetic-secret\n"
        "AWS_SESSION_TOKEN=synthetic-token\nSQS_READ_TIMEOUT_SECONDS=31\nDATABASE_URL=\n",
        encoding="utf-8-sig",
    )
    monkeypatch.setenv("SQS_READ_TIMEOUT_SECONDS", "35")
    settings = load_settings(dotenv)
    assert settings.aws_session_token.get_secret_value() == "synthetic-token"
    assert settings.sqs_read_timeout_seconds == 35
    assert settings.configuration_directory == tmp_path
    for value in ("synthetic-key", "synthetic-secret", "synthetic-token"):
        assert value not in repr(settings)
        assert value not in settings.model_dump_json()


@pytest.mark.parametrize(
    "fields",
    [
        {"aws_access_key_id": "synthetic-key"},
        {"aws_secret_access_key": "synthetic-secret"},
        {"aws_session_token": "synthetic-token"},
        {"aws_access_key_id": "", "aws_secret_access_key": "synthetic-secret"},
    ],
)
def test_partial_credentials_fail_closed(fields):
    with pytest.raises(ValidationError) as caught:
        Settings(**fields)
    assert "synthetic-secret" not in str(caught.value)


@pytest.mark.parametrize(
    "field,value",
    [
        ("textract_sns_topic_arn", "arn:aws:iam::000000000000:role/test"),
        ("textract_notification_role_arn", "invalid"),
        ("textract_sns_topic_arn", "arn:aws:sns:ap-south-1:000000000000:WrongPrefix"),
    ],
)
def test_invalid_notification_configuration(field, value):
    with pytest.raises(ValidationError):
        Settings(**{field: value})
