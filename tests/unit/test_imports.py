import importlib
import logging
from unittest.mock import Mock


def test_imports_do_not_initialize_services(monkeypatch):
    import boto3
    import psycopg
    from pydantic_settings import BaseSettings

    session = Mock(side_effect=AssertionError("Import created session"))
    connection = Mock(side_effect=AssertionError("Import connected database"))
    settings = Mock(side_effect=AssertionError("Import loaded settings"))
    monkeypatch.setattr(boto3, "Session", session)
    monkeypatch.setattr(psycopg, "connect", connection)
    monkeypatch.setattr(BaseSettings, "__init__", settings)
    root = logging.getLogger()
    application = logging.getLogger("textract_pipeline")
    before = (root.handlers[:], application.handlers[:], root.level, application.level)
    for name in [
        "textract_pipeline",
        "textract_pipeline.core.config",
        "textract_pipeline.core.logging",
        "textract_pipeline.infrastructure.aws.session",
        "textract_pipeline.infrastructure.persistence.connection",
        "textract_pipeline.core.diagnostics",
        "textract_pipeline.core.infrastructure_checks",
        "textract_pipeline.infrastructure.persistence.verification",
        "textract_pipeline.infrastructure.persistence.bootstrap",
    ]:
        importlib.reload(importlib.import_module(name))
    assert before == (
        root.handlers,
        application.handlers,
        root.level,
        application.level,
    )
    session.assert_not_called()
    connection.assert_not_called()
    settings.assert_not_called()
