"""Application-owned JSON handler; callers supply controlled event messages."""

import json
import logging
from datetime import UTC, datetime
from typing import TextIO


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": str(record.msg),
        }
        correlation_id = getattr(record, "correlation_id", None)
        if isinstance(correlation_id, str):
            payload["correlation_id"] = correlation_id
        # Deliberately omit args, arbitrary extras, exc_info and stack_info.
        return json.dumps(payload)


def configure_logging(
    level: str = "INFO", *, stream: TextIO | None = None
) -> logging.Logger:
    if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ValueError("Invalid log level")
    logger = logging.getLogger("textract_pipeline")
    for handler in list(logger.handlers):
        if getattr(handler, "_pipeline_owned", False):
            logger.removeHandler(handler)
            handler.close()
    handler = logging.StreamHandler(stream)
    handler._pipeline_owned = True
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
    return logger
