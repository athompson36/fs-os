"""FS-OS Studio Service — session ops adapted from Service Department."""

from studio_service import (
    SCHEMA_VERSION,
    SESSION_STATUSES,
    SESSION_TYPES,
    INVENTORY_CATEGORIES,
    StudioServiceStore,
    StudioServiceManager,
)

__version__ = "1.0.0"

__all__ = [
    "SCHEMA_VERSION",
    "SESSION_STATUSES",
    "SESSION_TYPES",
    "INVENTORY_CATEGORIES",
    "StudioServiceStore",
    "StudioServiceManager",
]
