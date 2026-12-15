import io
import json
import logging
from datetime import datetime

import pytest

from textract_pipeline.core.logging import configure_logging


def test_json_allowlist_and_reconfiguration():
    logger = logging.getLogger("textract_pipeline")
    previous = (logger.handlers[:], logger.level, logger.propagate)
    stream = io.StringIO()
    try:
        configure_logging(stream=stream)
        configure_logging(stream=stream)
        try:
            raise RuntimeError("synthetic-secret")
        except RuntimeError:
            logger.exception(
                "probe_failed",
                extra={
                    "correlation_id": "synthetic-correlation",
                    "password": "synthetic-secret",
                },
            )
        lines = stream.getvalue().splitlines()
        assert len(lines) == 1
        payload = json.loads(lines[0])
        assert set(payload) == {
            "timestamp",
            "level",
            "logger",
            "event",
            "correlation_id",
        }
        assert payload["event"] == "probe_failed"
        assert payload["level"] == "ERROR"
        assert payload["correlation_id"] == "synthetic-correlation"
        assert (
            datetime.fromisoformat(payload["timestamp"]).utcoffset().total_seconds()
            == 0
        )
        assert "synthetic-secret" not in lines[0]
    finally:
        for handler in logger.handlers:
            if handler not in previous[0]:
                handler.close()
        logger.handlers, logger.level, logger.propagate = previous


def test_invalid_level():
    with pytest.raises(ValueError):
        configure_logging("invalid")
