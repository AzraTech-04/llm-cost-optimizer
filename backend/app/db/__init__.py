"""Shared database connection configuration."""

import ssl

from app.core.config import settings


def database_ssl_context() -> str | ssl.SSLContext:
    """Use verify-full with an optional provider CA bundle."""
    if settings.database_ssl_root_cert is None:
        return "verify-full"
    return ssl.create_default_context(cafile=settings.database_ssl_root_cert)
