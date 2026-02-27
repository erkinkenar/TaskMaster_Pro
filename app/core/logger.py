import logging
import sys

import structlog

from app.core.config import settings


def setup_logging() -> None:
    """
    Tüm projenin loglama (kayıt tutma) altyapısını kurar.
    Geliştirme (development) ortamında renklendirilmiş okunabilir metinler,
    Canlı (production) ortamında ise makinelerin (Örn: Datadog, Kibana) 
    kolayca okuyabileceği JSON formatında log üretir.
    """
    # Standart Python logger'ını kapatıp kontrolü Structlog'a veriyoruz
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,
    )

    # Ortama göre (Development vs Production) log formatını belirliyoruz
    if settings.ENVIRONMENT == "development":
        processor = structlog.dev.ConsoleRenderer(colors=True)
    else:
        processor = structlog.processors.JSONRenderer()

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            processor,
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )