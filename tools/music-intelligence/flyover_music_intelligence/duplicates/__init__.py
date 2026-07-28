"""Duplicate detection and management."""
from .quarantine import (
    QuarantineEntry,
    QuarantineManifest,
    QuarantineManager,
    format_manifest
)

__all__ = [
    'QuarantineEntry',
    'QuarantineManifest',
    'QuarantineManager',
    'format_manifest',
]
