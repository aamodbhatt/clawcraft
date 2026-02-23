import logging
import sys

import structlog


LOG_LEVEL = logging.INFO


def configure_logging() -> None:
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=LOG_LEVEL)
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(LOG_LEVEL),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "clawcraft"):
    return structlog.get_logger(name)
