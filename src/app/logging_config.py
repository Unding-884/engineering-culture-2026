"""Структуроване JSON-логування на базі стандартної бібліотеки."""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any


class JsonFormatter(logging.Formatter):
    """Форматує кожен запис логу в один рядок JSON із UTC ISO часом."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
        }
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            payload.update(fields)
        return json.dumps(payload, ensure_ascii=False)


def configure_logger(level_name: str = "INFO") -> logging.Logger:
    """Налаштовує логер сервісу для виводу JSON у stdout."""
    logger = logging.getLogger("app")
    level = getattr(logging, level_name.upper(), logging.INFO)
    logger.setLevel(level)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)

    return logger


def log_event(logger: logging.Logger, level: int, event: str, **fields: Any) -> None:
    """Записує структуровану подію з довільними полями."""
    logger.log(level, event, extra={"event": event, "fields": fields})
